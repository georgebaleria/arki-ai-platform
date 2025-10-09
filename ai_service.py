import os
import json
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
from pure_deepseek_service import pure_deepseek_service

class ArkiAIService:
    def __init__(self, db=None, Law=None, Section=None, Conversation=None, Message=None):
        self.db = db
        self.Law = Law
        self.Section = Section
        self.Conversation = Conversation
        self.Message = Message
        self.laws_database = {}
        self.conversation_context = {}
    
    def _load_laws_database(self) -> Dict[str, Any]:
        """Load all laws from database for AI processing"""
        if not self.Law:
            return {}
            
        laws = self.Law.query.all()
        laws_data = {}
        
        for law in laws:
            laws_data[law.id] = {
                'id': law.id,
                'title': law.title,
                'code': law.code,
                'category': law.category,
                'description': law.description,
                'content': law.content,
                'sections': []
            }
            
            # Load sections if they exist
            if self.Section:
                sections = self.Section.query.filter_by(law_id=law.id).all()
                for section in sections:
                    laws_data[law.id]['sections'].append({
                        'id': section.id,
                        'section_number': section.section_number,
                        'title': section.title,
                        'content': section.content
                    })
        
        return laws_data
    
    def _extract_keywords(self, question: str) -> List[str]:
        """Extract relevant keywords from the question"""
        # Common architecture and law-related terms
        architecture_terms = [
            'building', 'construction', 'fire', 'safety', 'accessibility', 'sanitation',
            'code', 'law', 'regulation', 'requirement', 'standard', 'permit', 'license',
            'contractor', 'architect', 'engineer', 'design', 'plan', 'inspection',
            'heritage', 'cultural', 'climate', 'green', 'sustainable', 'energy'
        ]
        
        # Law codes and numbers
        law_codes = re.findall(r'\b(?:PD|RA|BP|EO|IRR)\s*\d+\b', question.upper())
        
        # Extract other relevant terms
        words = re.findall(r'\b\w+\b', question.lower())
        relevant_terms = [word for word in words if word in architecture_terms]
        
        return law_codes + relevant_terms
    
    def _find_relevant_laws(self, keywords: List[str], question: str) -> List[Dict[str, Any]]:
        """Find laws relevant to the question based on keywords"""
        relevant_laws = []
        question_lower = question.lower()
        
        for law_id, law_data in self.laws_database.items():
            relevance_score = 0
            
            # Check title and description
            title_lower = law_data['title'].lower()
            desc_lower = law_data['description'].lower()
            content_lower = law_data['content'].lower() if law_data['content'] else ''
            
            # Score based on keyword matches
            for keyword in keywords:
                if keyword.lower() in title_lower:
                    relevance_score += 3
                if keyword.lower() in desc_lower:
                    relevance_score += 2
                if keyword.lower() in content_lower:
                    relevance_score += 1
            
            # Check for direct law code mentions
            if law_data['code'] in keywords:
                relevance_score += 5
            
            # Check for category relevance
            if any(keyword in law_data['category'].lower() for keyword in keywords):
                relevance_score += 2
            
            # Check for question content relevance
            if any(word in content_lower for word in question_lower.split() if len(word) > 3):
                relevance_score += 1
            
            if relevance_score > 0:
                relevant_laws.append({
                    'law': law_data,
                    'score': relevance_score
                })
        
        # Sort by relevance score
        relevant_laws.sort(key=lambda x: x['score'], reverse=True)
        return relevant_laws[:5]  # Return top 5 most relevant laws
    
    def _extract_relevant_sections(self, law_content: str, question: str) -> List[str]:
        """Extract relevant sections from law content based on the question"""
        if not law_content:
            return []
        
        # Split content into sections (look for common section patterns)
        sections = re.split(r'\n\s*(?:Section|Article|Chapter|Rule)\s*\d+', law_content)
        
        relevant_sections = []
        question_words = set(question.lower().split())
        
        for section in sections:
            if len(section.strip()) < 50:  # Skip very short sections
                continue
            
            section_words = set(section.lower().split())
            # Calculate overlap between question and section
            overlap = len(question_words.intersection(section_words))
            
            if overlap > 2:  # If there's significant overlap
                relevant_sections.append(section.strip())
        
        return relevant_sections[:3]  # Return top 3 most relevant sections
    
    def _generate_response(self, question: str, relevant_laws: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate AI response based on relevant laws"""
        if not relevant_laws:
            return {
                'message': "I couldn't find specific laws related to your question. Please try rephrasing your question or be more specific about the law or topic you're asking about.",
                'law_references': [],
                'confidence': 'low'
            }
        
        # Build response based on most relevant law
        top_law = relevant_laws[0]['law']
        law_references = []
        
        # Create law references
        for law_info in relevant_laws[:3]:  # Top 3 laws
            law = law_info['law']
            law_references.append({
                'code': law['code'],
                'title': law['title'],
                'category': law['category'],
                'relevance_score': law_info['score']
            })
        
        # Generate contextual response
        response_parts = []
        
        # Main answer based on top law
        if top_law['code'] in question.upper():
            response_parts.append(f"Based on {top_law['code']} - {top_law['title']}:")
        else:
            response_parts.append(f"Based on the relevant Philippine architecture laws, particularly {top_law['code']} - {top_law['title']}:")
        
        # Extract relevant content
        if top_law['content']:
            relevant_sections = self._extract_relevant_sections(top_law['content'], question)
            if relevant_sections:
                response_parts.append("\n".join(relevant_sections[:2]))  # Include top 2 sections
            else:
                # If no specific sections, provide general information
                response_parts.append(f"This law covers {top_law['description']}")
        
        # Add additional context from other relevant laws
        if len(relevant_laws) > 1:
            response_parts.append(f"\n\nOther relevant laws include:")
            for law_info in relevant_laws[1:3]:  # Next 2 laws
                law = law_info['law']
                response_parts.append(f"• {law['code']} - {law['title']}")
        
        # Add disclaimer
        response_parts.append(f"\n\n*Note: This information is based on the available legal documents. For official legal advice, please consult with a qualified legal professional.*")
        
        return {
            'message': "\n".join(response_parts),
            'law_references': law_references,
            'confidence': 'high' if relevant_laws[0]['score'] > 3 else 'medium'
        }
    
    def _determine_question_type(self, question: str) -> str:
        """Determine the type of question being asked"""
        question_lower = question.lower()
        
        if any(word in question_lower for word in ['what is', 'define', 'explain', 'describe']):
            return 'definition'
        elif any(word in question_lower for word in ['how to', 'how do', 'procedure', 'process']):
            return 'procedure'
        elif any(word in question_lower for word in ['requirement', 'required', 'must', 'should']):
            return 'requirements'
        elif any(word in question_lower for word in ['penalty', 'fine', 'violation', 'punishment']):
            return 'penalties'
        elif any(word in question_lower for word in ['compare', 'difference', 'versus', 'vs']):
            return 'comparison'
        elif any(word in question_lower for word in ['example', 'sample', 'case']):
            return 'example'
        else:
            return 'general'
    
    def _enhance_response_for_type(self, response: Dict[str, Any], question_type: str, question: str) -> Dict[str, Any]:
        """Enhance response based on question type"""
        if question_type == 'definition':
            response['message'] = f"**Definition:**\n\n{response['message']}"
        elif question_type == 'procedure':
            response['message'] = f"**Procedure:**\n\n{response['message']}"
        elif question_type == 'requirements':
            response['message'] = f"**Requirements:**\n\n{response['message']}"
        elif question_type == 'penalties':
            response['message'] = f"**Penalties and Violations:**\n\n{response['message']}"
        elif question_type == 'comparison':
            response['message'] = f"**Comparison:**\n\n{response['message']}"
        elif question_type == 'example':
            response['message'] = f"**Example:**\n\n{response['message']}"
        
        return response
    
    def process_question(self, question: str, session_id: str = None) -> Dict[str, Any]:
        """Main method to process a question and generate response"""
        try:
            # Determine question type
            question_type = self._determine_question_type(question)
            
            # Extract keywords
            keywords = self._extract_keywords(question)
            
            # Find relevant laws
            relevant_laws = self._find_relevant_laws(keywords, question)
            
            # Try DeepSeek first if available
            print(f"Checking DeepSeek availability: {pure_deepseek_service.is_available()}")
            print(f"Relevant laws found: {len(relevant_laws) if relevant_laws else 0}")
            
            if pure_deepseek_service.is_available() and relevant_laws:
                print("Using DeepSeek for response generation")
                # Prepare context from relevant laws
                context = self._prepare_context_for_deepseek(relevant_laws)
                law_references = [law_info['law'] for law_info in relevant_laws]
                
                # Use DeepSeek for enhanced response
                response = pure_deepseek_service.generate_response(question, context, law_references)
                print(f"DeepSeek response received: {response.get('source', 'unknown')}")
            else:
                print("Using fallback AI service")
                # Fallback to local AI
                response = self._generate_response(question, relevant_laws)
                # Enhance response based on question type
                response = self._enhance_response_for_type(response, question_type, question)
                response['source'] = 'fallback'
            
            # Save conversation if session_id provided
            if session_id:
                self._save_conversation(question, response, session_id)
            
            return response
            
        except Exception as e:
            return {
                'message': f"I apologize, but I encountered an error while processing your question. Please try again or rephrase your question.",
                'law_references': [],
                'confidence': 'low',
                'error': str(e)
            }
    
    def _save_conversation(self, question: str, response: Dict[str, Any], session_id: str):
        """Save conversation to database"""
        if not self.Conversation or not self.Message or not self.db:
            return
            
        try:
            # Get or create conversation
            conversation = self.Conversation.query.filter_by(session_id=session_id).first()
            if not conversation:
                conversation = self.Conversation(
                    session_id=session_id,
                    title=question[:50] + "..." if len(question) > 50 else question
                )
                self.db.session.add(conversation)
                self.db.session.flush()
            
            # Save user message
            user_message = self.Message(
                conversation_id=conversation.id,
                role='user',
                content=question
            )
            self.db.session.add(user_message)
            
            # Save assistant message
            assistant_message = self.Message(
                conversation_id=conversation.id,
                role='assistant',
                content=response['message'],
                law_references=json.dumps(response['law_references'])
            )
            self.db.session.add(assistant_message)
            
            # Update conversation timestamp
            conversation.updated_at = datetime.utcnow()
            
            self.db.session.commit()
            
        except Exception as e:
            print(f"Error saving conversation: {e}")
            self.db.session.rollback()
    
    def generate_quiz_questions(self, topic: str = None, difficulty: str = 'medium', count: int = 10) -> List[Dict[str, Any]]:
        """Generate quiz questions based on laws"""
        try:
            # Prepare laws context
            relevant_laws = []
            if topic:
                for law_id, law_data in self.laws_database.items():
                    if topic.lower() in law_data['category'].lower() or topic.lower() in law_data['title'].lower():
                        relevant_laws.append(law_data)
            else:
                relevant_laws = list(self.laws_database.values())
            
            if not relevant_laws:
                return []
            
            # Prepare context for DeepSeek
            laws_context = ""
            for law in relevant_laws[:5]:  # Top 5 laws
                laws_context += f"{law['code']}: {law['title']} - {law['description']}\n"
            
            # Try DeepSeek first if available
            if pure_deepseek_service.is_available():
                deepseek_questions = pure_deepseek_service.generate_quiz_questions(topic, difficulty, count, laws_context)
                if deepseek_questions:
                    return deepseek_questions
            
            # Fallback to local generation
            questions = []
            
            # Generate different types of questions
            for i in range(min(count, len(relevant_laws) * 2)):
                law = relevant_laws[i % len(relevant_laws)]
                
                # Multiple choice question
                if i % 3 == 0:
                    question = {
                        'id': i + 1,
                        'type': 'multiple_choice',
                        'question': f"What is the main purpose of {law['code']} - {law['title']}?",
                        'options': [
                            law['description'][:100] + "..." if len(law['description']) > 100 else law['description'],
                            "To regulate building construction standards",
                            "To ensure fire safety in buildings",
                            "To promote sustainable architecture"
                        ],
                        'correct': 0,
                        'explanation': f"This law specifically addresses {law['description']}",
                        'law_reference': law['code']
                    }
                
                # True/False question
                elif i % 3 == 1:
                    question = {
                        'id': i + 1,
                        'type': 'true_false',
                        'question': f"{law['code']} is part of the {law['category']} category.",
                        'correct': True,
                        'explanation': f"Yes, {law['code']} is classified under {law['category']}.",
                        'law_reference': law['code']
                    }
                
                # Fill in the blank question
                else:
                    question = {
                        'id': i + 1,
                        'type': 'fill_blank',
                        'question': f"The law code {law['code']} is known as the _____.",
                        'correct_answer': law['title'],
                        'explanation': f"The full title of {law['code']} is '{law['title']}'.",
                        'law_reference': law['code']
                    }
                
                questions.append(question)
            
            return questions[:count]
            
        except Exception as e:
            print(f"Error generating quiz questions: {e}")
            return []
    
    def _prepare_context_for_deepseek(self, relevant_laws: List[Dict[str, Any]]) -> str:
        """Prepare context string for DeepSeek from relevant laws"""
        context_parts = []
        
        for law_info in relevant_laws[:3]:  # Top 3 most relevant laws
            law = law_info['law']
            context_parts.append(f"Law: {law['code']} - {law['title']}")
            context_parts.append(f"Category: {law['category']}")
            context_parts.append(f"Description: {law['description']}")
            
            if law['content']:
                # Include first 500 characters of content
                content_preview = law['content'][:500] + "..." if len(law['content']) > 500 else law['content']
                context_parts.append(f"Content: {content_preview}")
            
            context_parts.append("")  # Empty line between laws
        
        return "\n".join(context_parts)
    
    def get_conversation_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get conversation history for a session"""
        if not self.Conversation or not self.Message:
            return []
            
        try:
            conversation = self.Conversation.query.filter_by(session_id=session_id).first()
            if not conversation:
                return []
            
            messages = self.Message.query.filter_by(conversation_id=conversation.id).order_by(self.Message.created_at.asc()).all()
            
            history = []
            for message in messages:
                history.append({
                    'role': message.role,
                    'content': message.content,
                    'law_references': json.loads(message.law_references) if message.law_references else [],
                    'timestamp': message.created_at.isoformat()
                })
            
            return history
            
        except Exception as e:
            print(f"Error getting conversation history: {e}")
            return []

# Global instance will be created in app.py to avoid circular imports
