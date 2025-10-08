from flask import Flask, render_template, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import uuid
import json
from dotenv import load_dotenv
from ai_service import ArkiAIService

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///architecture_laws.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class Law(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Section(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    law_id = db.Column(db.Integer, db.ForeignKey('law.id'), nullable=False)
    section_number = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200))
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Conversation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversation.id'), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'user' or 'assistant'
    content = db.Column(db.Text, nullable=False)
    law_references = db.Column(db.Text)  # JSON string of referenced laws/sections
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Create AI service instance
arki_ai = ArkiAIService(db, Law, Section, Conversation, Message)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/laws')
def laws():
    laws = Law.query.all()
    return render_template('laws.html', laws=laws)

@app.route('/chat')
def chat():
    conversations = Conversation.query.filter_by(session_id=session.get('session_id', '')).order_by(Conversation.updated_at.desc()).all()
    return render_template('chat.html', conversations=conversations)

@app.route('/quiz')
def quiz():
    return render_template('quiz.html')

@app.route('/api/laws')
def api_laws():
    laws = Law.query.all()
    return jsonify([{
        'id': law.id,
        'title': law.title,
        'code': law.code,
        'category': law.category,
        'description': law.description
    } for law in laws])

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json
    user_message = data.get('message', '')
    
    # Generate session ID if not exists
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    # Process question with AI
    try:
        response = arki_ai.process_question(user_message, session['session_id'])
        return jsonify(response)
    except Exception as e:
        return jsonify({
            'message': f"I apologize, but I encountered an error while processing your question. Please try again.",
            'law_references': [],
            'confidence': 'low'
        })

@app.route('/api/quiz/generate', methods=['POST'])
def api_generate_quiz():
    data = request.json
    topic = data.get('topic', '')
    difficulty = data.get('difficulty', 'medium')
    count = data.get('count', 10)
    
    try:
        questions = arki_ai.generate_quiz_questions(topic, difficulty, count)
        return jsonify({
            'success': True,
            'questions': questions,
            'count': len(questions)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'questions': []
        })

@app.route('/api/conversations')
def api_conversations():
    session_id = session.get('session_id')
    if not session_id:
        return jsonify([])
    
    try:
        conversations = Conversation.query.filter_by(session_id=session_id).order_by(Conversation.updated_at.desc()).all()
        return jsonify([{
            'id': conv.id,
            'title': conv.title,
            'created_at': conv.created_at.isoformat(),
            'updated_at': conv.updated_at.isoformat()
        } for conv in conversations])
    except Exception as e:
        return jsonify([])

@app.route('/api/conversation/<int:conversation_id>')
def api_get_conversation(conversation_id):
    try:
        messages = Message.query.filter_by(conversation_id=conversation_id).order_by(Message.created_at.asc()).all()
        return jsonify([{
            'role': message.role,
            'content': message.content,
            'law_references': json.loads(message.law_references) if message.law_references else [],
            'timestamp': message.created_at.isoformat()
        } for message in messages])
    except Exception as e:
        return jsonify([])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Initialize AI service with laws database
        arki_ai.laws_database = arki_ai._load_laws_database()
        
        # Initialize with sample laws from the list
        if Law.query.count() == 0:
            sample_laws = [
                {
                    'title': 'National Building Code of the Philippines',
                    'code': 'PD 1096',
                    'category': 'Building Laws',
                    'description': 'The main building code governing construction standards in the Philippines'
                },
                {
                    'title': 'Accessibility Law',
                    'code': 'BP 344',
                    'category': 'Building Laws',
                    'description': 'Law ensuring accessibility for persons with disabilities'
                },
                {
                    'title': 'Fire Code of the Philippines',
                    'code': 'PD 1185',
                    'category': 'Building Laws',
                    'description': 'Fire safety regulations for buildings and structures'
                },
                {
                    'title': 'Sanitation Code',
                    'code': 'PD 856',
                    'category': 'Building Laws',
                    'description': 'Health and sanitation requirements for buildings'
                },
                {
                    'title': 'Housing and Land Use Regulatory Board',
                    'code': 'PD 957',
                    'category': 'Building Laws',
                    'description': 'Regulations for housing and land use development'
                }
            ]
            
            for law_data in sample_laws:
                law = Law(**law_data)
                db.session.add(law)
            
            db.session.commit()
            
            # Reload laws database after adding sample laws
            arki_ai.laws_database = arki_ai._load_laws_database()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
