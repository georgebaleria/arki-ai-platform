from flask import Flask, render_template, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import time
import uuid
import json
import logging
from dotenv import load_dotenv
from ai_service import ArkiAIService

# Import auto-sync components
from database_monitor import init_database_monitor, get_database_monitor
from realtime_updater import init_realtime_updater, get_realtime_updater

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
# Try multiple sources for production compatibility
if os.path.exists('config.local.env'):
    load_dotenv('config.local.env')
elif os.path.exists('config.env'):
    load_dotenv('config.env')
else:
    # For production environments like Railway, load from system environment
    pass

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

# AI service instance will be created after database initialization
arki_ai = None

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/health')
def health():
    """Health check endpoint for debugging"""
    try:
        # Check if database is accessible
        law_count = Law.query.count()
        ai_status = "initialized" if arki_ai is not None else "not initialized"
        
        # Check DeepSeek service status
        from pure_deepseek_service import pure_deepseek_service
        deepseek_status = "available" if pure_deepseek_service.is_available() else "not available"
        api_key_status = "set" if os.getenv('DEEPSEEK_API_KEY') else "not set"
        
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'laws_count': law_count,
            'ai_service': ai_status,
            'deepseek_service': deepseek_status,
            'api_key_status': api_key_status,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

@app.route('/laws')
def laws():
    try:
        laws = Law.query.all()
        return render_template('laws.html', laws=laws)
    except Exception as e:
        print(f"Error in /laws route: {e}")
        return render_template('laws.html', laws=[])

@app.route('/chat')
def chat():
    try:
        conversations = Conversation.query.filter_by(session_id=session.get('session_id', '')).order_by(Conversation.updated_at.desc()).all()
        return render_template('chat.html', conversations=conversations)
    except Exception as e:
        print(f"Error in /chat route: {e}")
        return render_template('chat.html', conversations=[])

@app.route('/quiz')
def quiz():
    return render_template('quiz.html')

@app.route('/api/laws')
def api_laws():
    try:
        laws = Law.query.all()
        return jsonify([{
            'id': law.id,
            'title': law.title,
            'code': law.code,
            'category': law.category,
            'description': law.description
        } for law in laws])
    except Exception as e:
        print(f"Error in /api/laws route: {e}")
        return jsonify([])

@app.route('/api/test-deepseek', methods=['POST'])
def test_deepseek():
    """Test DeepSeek integration directly"""
    try:
        from pure_deepseek_service import pure_deepseek_service
        
        # Get API key info
        api_key = os.getenv('DEEPSEEK_API_KEY')
        api_key_set = bool(api_key)
        api_key_valid = api_key and api_key.startswith('sk-') if api_key else False
        
        print(f"API Key Status - Set: {api_key_set}, Valid: {api_key_valid}")
        print(f"API Key Preview: {api_key[:10]}..." if api_key else "No API key")
        
        if not pure_deepseek_service.is_available():
            return jsonify({
                'success': False,
                'error': 'DeepSeek service not available',
                'api_key_set': api_key_set,
                'api_key_valid': api_key_valid,
                'deepseek_client_status': 'not initialized'
            })
        
        # Test with a simple question
        test_question = "What is PD 1096?"
        test_context = "PD 1096 is the National Building Code of the Philippines"
        test_references = [{'code': 'PD 1096', 'title': 'National Building Code', 'category': 'Building Laws'}]
        
        print(f"Testing DeepSeek with question: {test_question}")
        response = pure_deepseek_service.generate_response(test_question, test_context, test_references)
        print(f"DeepSeek response: {response.get('source', 'unknown')}")
        
        return jsonify({
            'success': True,
            'response': response,
            'api_key_set': api_key_set,
            'api_key_valid': api_key_valid,
            'deepseek_client_status': 'working'
        })
        
    except Exception as e:
        print(f"DeepSeek test error: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'api_key_set': bool(os.getenv('DEEPSEEK_API_KEY')),
            'api_key_valid': os.getenv('DEEPSEEK_API_KEY', '').startswith('sk-') if os.getenv('DEEPSEEK_API_KEY') else False,
            'deepseek_client_status': 'error'
        })

@app.route('/performance')
def performance_dashboard():
    """Performance monitoring dashboard"""
    return render_template('performance.html')

@app.route('/api/debug')
def api_debug():
    """Debug endpoint to check service status"""
    try:
        debug_info = {
            'deepseek_api_key_set': bool(os.getenv('DEEPSEEK_API_KEY')),
            'deepseek_api_key_valid': bool(os.getenv('DEEPSEEK_API_KEY', '').startswith('sk-')),
            'deepseek_service_available': False,
            'arki_ai_initialized': bool(arki_ai is not None),
            'laws_count': 0,
            'laws_list': []
        }
        
        # Check DeepSeek service
        if hasattr(arki_ai, 'deepseek_service') and arki_ai.deepseek_service:
            debug_info['deepseek_service_available'] = arki_ai.deepseek_service.is_available()
        else:
            # Check pure DeepSeek service directly
            from pure_deepseek_service import pure_deepseek_service
            debug_info['deepseek_service_available'] = pure_deepseek_service.is_available()
        
        # Check laws count and list
        try:
            with app.app_context():
                laws = Law.query.all()
                debug_info['laws_count'] = len(laws)
                debug_info['laws_list'] = [{'code': law.code, 'title': law.title} for law in laws[:10]]  # First 10 laws
        except Exception as db_error:
            debug_info['db_error'] = str(db_error)
        
        return jsonify(debug_info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/performance')
def api_performance():
    """API endpoint for performance metrics"""
    try:
        # Get cache statistics
        cache_stats = {}
        try:
            from response_cache import response_cache
            cache_stats = response_cache.get_stats()
        except ImportError:
            cache_stats = {'total_entries': 0, 'valid_entries': 0, 'expired_entries': 0}
        
        # Check API availability
        api_available = False
        if hasattr(arki_ai, 'deepseek_service') and arki_ai.deepseek_service:
            api_available = arki_ai.deepseek_service.is_available()
        else:
            # Check pure DeepSeek service directly
            from pure_deepseek_service import pure_deepseek_service
            api_available = pure_deepseek_service.is_available()
        
        # Check database availability
        database_available = False
        try:
            with app.app_context():
                Law.query.count()
                database_available = True
        except:
            database_available = False
        
        # Mock recent activity (in a real app, you'd store this in a database)
        recent_activity = [
            {
                'timestamp': '2024-01-20T10:30:00Z',
                'question': 'What are the requirements for building permits?',
                'response_time': 2.5,
                'source': 'deepseek',
                'status': 'success'
            },
            {
                'timestamp': '2024-01-20T10:25:00Z',
                'question': 'Explain PD 1096 building code',
                'response_time': 3.1,
                'source': 'deepseek_cached',
                'status': 'success'
            }
        ]
        
        # Calculate cache hit rate
        cache_hit_rate = 0
        if cache_stats.get('total_entries', 0) > 0:
            cache_hit_rate = (cache_stats.get('valid_entries', 0) / cache_stats.get('total_entries', 1)) * 100
        
        return jsonify({
            'avg_response_time': 2.8,  # Mock data
            'cache_hit_rate': cache_hit_rate,
            'api_available': api_available,
            'database_available': database_available,
            'cache_available': True,
            'total_requests': cache_stats.get('total_entries', 0),
            'cache_stats': cache_stats,
            'response_times': [2.1, 2.8, 3.2, 2.5, 2.9],  # Mock data
            'cache_hits': cache_stats.get('valid_entries', 0),
            'cache_misses': cache_stats.get('expired_entries', 0),
            'recent_activity': recent_activity
        })
        
    except Exception as e:
        logger.error(f"Error in performance API: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json
    user_message = data.get('message', '')
    
    # Generate session ID if not exists
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    # Performance monitoring
    start_time = time.time()
    response_source = 'unknown'
    
    # Process question with AI
    try:
        if arki_ai is None:
            return jsonify({
                'message': "AI service is not initialized. Please try again in a moment.",
                'law_references': [],
                'confidence': 'low',
                'performance': {
                    'response_time': time.time() - start_time,
                    'source': 'error',
                    'timestamp': time.time()
                }
            })
        
        response = arki_ai.process_question(user_message, session['session_id'])
        response_source = response.get('source', 'unknown')
        
        # Calculate response time
        response_time = time.time() - start_time
        
        # Add performance metrics to response
        response['performance'] = {
            'response_time': response_time,
            'source': response_source,
            'timestamp': time.time()
        }
        
        # Log performance metrics
        logger.info(f"Chat API - Response time: {response_time:.2f}s, Source: {response_source}")
        
        return jsonify(response)
        
    except Exception as e:
        response_time = time.time() - start_time
        logger.error(f"Error in /api/chat after {response_time:.2f}s: {e}")
        
        return jsonify({
            'message': f"I apologize, but I encountered an error while processing your question. Please try again.",
            'law_references': [],
            'confidence': 'low',
            'performance': {
                'response_time': response_time,
                'source': 'error',
                'timestamp': time.time()
            }
        })

@app.route('/api/quiz/generate', methods=['POST'])
def api_generate_quiz():
    data = request.json
    topic = data.get('topic', '')
    difficulty = data.get('difficulty', 'medium')
    count = data.get('count', 10)
    
    try:
        if arki_ai is None:
            return jsonify({
                'success': False,
                'error': 'AI service is not initialized',
                'questions': []
            })
        questions = arki_ai.generate_quiz_questions(topic, difficulty, count)
        return jsonify({
            'success': True,
            'questions': questions,
            'count': len(questions)
        })
    except Exception as e:
        print(f"Error in /api/quiz/generate: {e}")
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

# Initialize database and AI service
def initialize_app():
    """Initialize the application with database and AI service"""
    global arki_ai
    try:
        with app.app_context():
            # Create all database tables
            db.create_all()
            
            # Create AI service instance
            arki_ai = ArkiAIService(db, Law, Section, Conversation, Message)
            
            # Initialize auto-sync components
            init_database_monitor(app, db, Law)
            init_realtime_updater(app)
            
            # Set up event listeners after models are defined
            from sqlalchemy import event
            from database_monitor import get_database_monitor
            
            @event.listens_for(Law, 'after_insert')
            def law_inserted(mapper, connection, target):
                logger.info(f"New law inserted: {target.code} - {target.title}")
                db_monitor = get_database_monitor()
                if db_monitor:
                    db_monitor._trigger_update()
            
            @event.listens_for(Law, 'after_update')
            def law_updated(mapper, connection, target):
                logger.info(f"Law updated: {target.code} - {target.title}")
                db_monitor = get_database_monitor()
                if db_monitor:
                    db_monitor._trigger_update()
            
            @event.listens_for(Law, 'after_delete')
            def law_deleted(mapper, connection, target):
                logger.info(f"Law deleted: {target.code} - {target.title}")
                db_monitor = get_database_monitor()
                if db_monitor:
                    db_monitor._trigger_update()
            
            # Start database monitoring
            db_monitor = get_database_monitor()
            if db_monitor:
                db_monitor.start_monitoring()
            
            # Initialize AI service with laws database
            arki_ai.laws_database = arki_ai._load_laws_database()
            
            # Initialize with sample laws if database is empty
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
                
                print("Database and AI service initialized successfully")
            
    except Exception as e:
        print(f"Error initializing app: {e}")
        # Don't fail completely, just log the error

# Auto-sync API endpoints
@app.route('/api/check-updates')
def check_updates():
    """Check for database updates"""
    try:
        updater = get_realtime_updater()
        if updater:
            updates = updater.check_for_updates()
            return jsonify(updates)
        return jsonify({'updated': False})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/law-summary')
def get_law_summary():
    """Get law summary for homepage"""
    try:
        updater = get_realtime_updater()
        if updater:
            summary = updater.get_law_summary()
            return jsonify(summary)
        return jsonify({'total_laws': 0, 'categories': {}})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/law-categories')
def get_law_categories():
    """Get law categories for filters"""
    try:
        updater = get_realtime_updater()
        if updater:
            categories = updater.get_law_categories()
            return jsonify(categories)
        return jsonify([])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/force-update')
def force_update():
    """Force a manual database update"""
    try:
        db_monitor = get_database_monitor()
        if db_monitor:
            db_monitor.force_update()
            return jsonify({'success': True, 'message': 'Database update triggered'})
        return jsonify({'error': 'Database monitor not available'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Initialize the app
initialize_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
