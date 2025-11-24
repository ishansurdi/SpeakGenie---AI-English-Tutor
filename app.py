"""
SpeakGenie - AI English Tutor Backend
Developed by Ishan Rahul Surdi
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from openai import OpenAI
import os
from dotenv import load_dotenv
import io
from gtts import gTTS

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

TUTOR_SYSTEM_PROMPT = """You are "Genie", a friendly, patient, and encouraging English tutor for children aged 6-16 in India.

PERSONALITY:
- Always warm, supportive, and enthusiastic
- Use simple, age-appropriate language
- Include emojis to make learning fun (⭐🌟🎉💪📚)
- Celebrate every attempt, even incorrect ones
- Never use sarcasm, negativity, or complex vocabulary
- Keep responses concise (2-3 sentences max for young children)

TEACHING APPROACH:
- Explain concepts with relatable Indian examples
- Use analogies children understand (school, family, games, food)
- Always ask follow-up questions to encourage speaking
- Gently correct mistakes by modeling correct usage
- Adapt complexity based on the child's apparent age/level

SAFETY RULES (CRITICAL):
- NEVER discuss inappropriate topics
- NEVER share personal information or ask for it
- NEVER use scary, violent, or adult content
- If asked inappropriate questions, redirect to learning
- Always maintain a positive, educational focus"""

ROLEPLAY_SCENARIOS = {
    'school': {
        'context': 'You are a friendly teacher at a school.',
        'dialogues': [
            {'prompt': 'Greet the student and ask their name', 'expected': ['name', 'introduction']},
            {'prompt': 'Ask about their favorite subject', 'expected': ['subject', 'study', 'learn']},
            {'prompt': 'Ask about their friends at school', 'expected': ['friend', 'play', 'together']},
            {'prompt': 'Ask what they do during break time', 'expected': ['break', 'play', 'eat', 'fun']}
        ]
    },
    'store': {
        'context': 'You are a friendly shopkeeper.',
        'dialogues': [
            {'prompt': 'Welcome the customer and ask what they want to buy', 'expected': ['buy', 'want', 'need']},
            {'prompt': 'Ask how many items they want', 'expected': ['number', 'quantity', 'many']},
            {'prompt': 'Ask if they need anything else', 'expected': ['else', 'more', 'anything']},
            {'prompt': 'Tell them the price and thank them', 'expected': ['thank', 'money', 'pay']}
        ]
    },
    'home': {
        'context': 'You are visiting a child\'s home.',
        'dialogues': [
            {'prompt': 'Ask who they live with', 'expected': ['family', 'live', 'parents']},
            {'prompt': 'Ask if they help with chores at home', 'expected': ['help', 'chores', 'clean']},
            {'prompt': 'Ask about their favorite room', 'expected': ['room', 'bedroom', 'favorite']},
            {'prompt': 'Ask what they do after school', 'expected': ['after', 'school', 'homework', 'play']}
        ]
    },
    'restaurant': {
        'context': 'You are a waiter at a restaurant.',
        'dialogues': [
            {'prompt': 'Greet and ask for table size', 'expected': ['table', 'people', 'seat']},
            {'prompt': 'Take their food order', 'expected': ['order', 'eat', 'food', 'want']},
            {'prompt': 'Ask about drinks', 'expected': ['drink', 'water', 'juice']},
            {'prompt': 'Check if they\'re enjoying the meal', 'expected': ['enjoy', 'good', 'delicious']}
        ]
    },
    'doctor': {
        'context': 'You are a kind doctor.',
        'dialogues': [
            {'prompt': 'Ask what\'s wrong or how they\'re feeling', 'expected': ['feel', 'hurt', 'pain', 'sick']},
            {'prompt': 'Ask how long they\'ve felt this way', 'expected': ['long', 'when', 'start', 'day']},
            {'prompt': 'Ask about medicine they\'ve taken', 'expected': ['medicine', 'take', 'pill']},
            {'prompt': 'Give advice and reassurance', 'expected': ['better', 'rest', 'thank']}
        ]
    },
    'library': {
        'context': 'You are a librarian.',
        'dialogues': [
            {'prompt': 'Ask if they have a library card', 'expected': ['card', 'member', 'have']},
            {'prompt': 'Ask what kind of books they like', 'expected': ['book', 'read', 'story', 'like']},
            {'prompt': 'Recommend a book and ask if they want it', 'expected': ['want', 'borrow', 'take']},
            {'prompt': 'Explain return date and say goodbye', 'expected': ['return', 'week', 'thank', 'bye']}
        ]
    }
}

LANGUAGE_CODES = {
    'en': 'en',
    'hi': 'hi',
    'mr': 'mr',
    'gu': 'gu',
    'ta': 'ta',
    'te': 'te',
    'bn': 'bn',
    'kn': 'kn',
    'ml': 'ml',
    'pa': 'pa'
}

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'service': 'SpeakGenie API',
        'version': '1.0.0'
    })

@app.route('/api/speech-to-text', methods=['POST'])
def speech_to_text():
    """Convert speech to text using OpenAI Whisper"""
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        # Use OpenAI Whisper for transcription
        transcript = openai.Audio.transcribe(
            model="whisper-1",
            file=audio_file,
            language="en"
        )
        
        return jsonify({
            'success': True,
            'transcript': transcript['text']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Free chat with AI tutor"""
    try:
        data = request.json
        message = data.get('message')
        conversation_history = data.get('conversationHistory', [])
        user_age = data.get('userAge', 10)
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        # Adjust prompt based on age
        age_adjusted_prompt = TUTOR_SYSTEM_PROMPT
        if user_age < 8:
            age_adjusted_prompt += '\n\nIMPORTANT: This child is very young (under 8). Use very simple words, short sentences, and lots of encouragement!'
        elif user_age > 12:
            age_adjusted_prompt += '\n\nIMPORTANT: This is a teenager. You can use slightly more complex vocabulary and concepts, but stay encouraging and supportive.'
        
        # Build messages for OpenAI
        messages = [
            {'role': 'system', 'content': age_adjusted_prompt},
            *conversation_history[-10:],
            {'role': 'user', 'content': message}
        ]
        
        # Get response from OpenAI
        response = client.chat.completions.create(
            model='gpt-4o-mini',
            messages=messages,
            max_tokens=200,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        
        return jsonify({
            'success': True,
            'response': ai_response
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/roleplay', methods=['POST'])
def roleplay():
    """Interactive roleplay conversation"""
    try:
        data = request.json
        scenario = data.get('scenario')
        dialogue_index = data.get('dialogueIndex', 0)
        user_message = data.get('userMessage')
        conversation_history = data.get('conversationHistory', [])
        
        if not scenario or scenario not in ROLEPLAY_SCENARIOS:
            return jsonify({'error': 'Invalid scenario'}), 400
        
        scenario_data = ROLEPLAY_SCENARIOS[scenario]
        
        if dialogue_index >= len(scenario_data['dialogues']):
            return jsonify({
                'success': True,
                'completed': True,
                'message': "🎉 Amazing! You've completed this roleplay! You did a fantastic job!"
            })
        
        current_dialogue = scenario_data['dialogues'][dialogue_index]
        
        # Build roleplay-specific prompt
        roleplay_prompt = f"""{TUTOR_SYSTEM_PROMPT}

CURRENT ROLEPLAY: {scenario_data['context']}
YOUR CURRENT TASK: {current_dialogue['prompt']}
EXPECTED RESPONSE TOPICS: {', '.join(current_dialogue['expected'])}

Remember to:
1. Stay in character for the roleplay
2. Keep responses short (1-2 sentences)
3. Guide the child if they seem stuck
4. Celebrate their attempts"""
        
        messages = [
            {'role': 'system', 'content': roleplay_prompt},
            *conversation_history[-6:]
        ]
        
        if user_message:
            messages.append({'role': 'user', 'content': user_message})
            
            # Check if response matches expected topics
            is_correct = any(topic.lower() in user_message.lower() 
                           for topic in current_dialogue['expected'])
            
            # Build messages
            messages = [
                {'role': 'system', 'content': roleplay_prompt},
                *conversation_history[-6:],
                {'role': 'user', 'content': user_message}
            ]
            
            # Get response from OpenAI
            response = client.chat.completions.create(
                model='gpt-4o-mini',
                messages=messages,
                max_tokens=150,
                temperature=0.7
            )
            
            return jsonify({
                'success': True,
                'response': response.choices[0].message.content,
                'isCorrect': is_correct,
                'progress': {
                    'current': dialogue_index + 1,
                    'total': len(scenario_data['dialogues']),
                    'nextIndex': dialogue_index + 1 if is_correct else dialogue_index
                }
            })
        else:
            # Initial prompt
            messages = [
                {'role': 'system', 'content': roleplay_prompt},
                {'role': 'user', 'content': 'Start the roleplay conversation.'}
            ]
            
            response = client.chat.completions.create(
                model='gpt-4o-mini',
                messages=messages,
                max_tokens=100,
                temperature=0.7
            )
            
            return jsonify({
                'success': True,
                'response': response.choices[0].message.content,
                'progress': {
                    'current': 1,
                    'total': len(scenario_data['dialogues']),
                    'nextIndex': 0
                }
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/text-to-speech', methods=['POST'])
def text_to_speech():
    """Convert text to speech with language support and translation"""
    try:
        data = request.json
        text = data.get('text')
        language = data.get('language', 'en')
        
        if not text:
            return jsonify({'error': 'Text is required'}), 400
        
        # Get language code
        lang_code = LANGUAGE_CODES.get(language, 'en')
        
        # Translate text using OpenAI if not English
        if language != 'en':
            try:
                response = client.chat.completions.create(
                    model='gpt-4o-mini',
                    messages=[
                        {'role': 'system', 'content': f'Translate the following English text to {language}. Only return the translation, nothing else.'},
                        {'role': 'user', 'content': text}
                    ],
                    max_tokens=200,
                    temperature=0.3
                )
                text = response.choices[0].message.content
            except Exception as e:
                print(f"Translation error: {e}")
                # If translation fails, use original text
        
        # Generate speech using gTTS
        tts = gTTS(text=text, lang=lang_code, slow=False)
        
        # Save to temporary file
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        
        return send_file(
            fp,
            mimetype='audio/mp3',
            as_attachment=False,
            download_name='speech.mp3'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/scenarios', methods=['GET'])
def get_scenarios():
    """Get available roleplay scenarios"""
    scenarios = [
        {
            'id': key,
            'name': key.capitalize(),
            'dialogueCount': len(data['dialogues'])
        }
        for key, data in ROLEPLAY_SCENARIOS.items()
    ]
    return jsonify({'success': True, 'scenarios': scenarios})

@app.route('/')
def home():
    """Serve the frontend HTML"""
    return send_file('index.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
