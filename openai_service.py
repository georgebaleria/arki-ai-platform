import os
import openai
import json
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class OpenAIService:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.client = None
        
        if self.api_key and self.api_key != 'your_openai_api_key_here' and self.api_key.startswith('sk-'):
            try:
                # Initialize OpenAI client with proper configuration
                self.client = openai.OpenAI(
                    api_key=self.api_key,
                    timeout=30.0
                )
                print("✅ OpenAI client initialized successfully")
            except Exception as e:
                print(f"❌ Failed to initialize OpenAI client: {e}")
                self.client = None
        else:
            print("⚠️ OpenAI API key not found or invalid. Using fallback AI service.")
    
    def is_available(self) -> bool:
        """Check if OpenAI service is available"""
        return self.client is not None and self.api_key is not None
    
    def generate_response(self, question: str, context: str, law_references: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate AI response using OpenAI GPT"""
        if not self.is_available():
            return {
                'message': 'OpenAI service is not available. Please check your API key.',
                'law_references': law_references,
                'confidence': 'low'
            }
        
        try:
            # Prepare the context with law references
            context_with_laws = f"""
Context about Philippine Architecture Laws:
{context}

Relevant Law References:
"""
            for ref in law_references:
                context_with_laws += f"- {ref['code']}: {ref['title']} (Category: {ref['category']})\n"
            
            # Create the prompt
            prompt = f"""
You are Arki AI, an expert assistant for Philippine Architecture Laws. You help architecture students understand and study Philippine building codes, construction laws, and cultural heritage regulations.

Context:
{context_with_laws}

Question: {question}

Instructions:
1. Provide a comprehensive, accurate answer based on the context and law references
2. Always cite specific law codes (e.g., PD 1096, BP 344) in your response
3. Be educational and helpful for architecture students
4. If the question is about procedures, provide step-by-step guidance
5. If asking about requirements, list them clearly
6. If asking about penalties, explain them thoroughly
7. Keep responses informative but concise
8. Always end with a note about consulting legal professionals for official advice

Answer:
"""
            
            # Generate response using OpenAI
            print(f"🤖 Sending request to OpenAI for question: {question[:50]}...")
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are Arki AI, an expert assistant for Philippine Architecture Laws."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content.strip()
            print(f"✅ OpenAI response received: {len(ai_response)} characters")
            
            return {
                'message': ai_response,
                'law_references': law_references,
                'confidence': 'high',
                'source': 'openai'
            }
            
        except Exception as e:
            print(f"❌ OpenAI API Error: {e}")
            print(f"Error type: {type(e).__name__}")
            return {
                'message': f"I apologize, but I encountered an error while processing your question. Please try again. Error: {str(e)[:100]}",
                'law_references': law_references,
                'confidence': 'low',
                'error': str(e),
                'source': 'error'
            }
    
    def generate_quiz_questions(self, topic: str = None, difficulty: str = 'medium', count: int = 10, laws_context: str = "") -> List[Dict[str, Any]]:
        """Generate quiz questions using OpenAI"""
        if not self.is_available():
            return []
        
        try:
            prompt = f"""
Generate {count} quiz questions about Philippine Architecture Laws.

Topic: {topic or 'General Philippine Architecture Laws'}
Difficulty: {difficulty}
Context: {laws_context}

Requirements:
1. Create a mix of multiple choice, true/false, and fill-in-the-blank questions
2. Base questions on actual Philippine laws (PD 1096, BP 344, PD 1185, etc.)
3. Include law references for each question
4. Make questions educational and relevant for architecture students
5. Vary the difficulty appropriately

Format your response as a JSON array with this structure:
[
  {{
    "id": 1,
    "type": "multiple_choice",
    "question": "What is the main purpose of PD 1096?",
    "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
    "correct": 0,
    "explanation": "Explanation here",
    "law_reference": "PD 1096"
  }}
]

Only return the JSON array, no other text.
"""
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert quiz generator for Philippine Architecture Laws."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.8
            )
            
            import json
            questions = json.loads(response.choices[0].message.content.strip())
            return questions
            
        except Exception as e:
            print(f"OpenAI Quiz Generation Error: {e}")
            return []

# Global instance
openai_service = OpenAIService()
