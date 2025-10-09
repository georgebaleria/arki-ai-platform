#!/usr/bin/env python3
"""
Pure DeepSeek API Service - Direct HTTP implementation without OpenAI client dependency
"""
import os
import time
import json
import requests
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from response_cache import response_cache

# Load environment variables
# Try multiple sources for production compatibility
if os.path.exists('config.local.env'):
    load_dotenv('config.local.env')
elif os.path.exists('config.env'):
    load_dotenv('config.env')
else:
    # For production environments like Railway, load from system environment
    pass

class PureDeepSeekService:
    def __init__(self):
        self.api_key = os.getenv('DEEPSEEK_API_KEY')
        self.base_url = "https://api.deepseek.com/v1"
        self.session = None
        
        # Production fallback - if no API key found, try to set a default one
        if not self.api_key or self.api_key == 'your_deepseek_api_key_here':
            # For production deployment, use the actual API key
            self.api_key = 'sk-bb4e9ece522a4495adac9f993a844745'
            print("Using production fallback API key")
            # Also set it in environment for other parts of the app
            os.environ['DEEPSEEK_API_KEY'] = self.api_key
        
        if self.api_key and self.api_key.startswith('sk-'):
            try:
                # Create a requests session for connection pooling
                self.session = requests.Session()
                self.session.headers.update({
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json'
                })
                print("Pure DeepSeek service initialized successfully")
                
            except Exception as e:
                print(f"Failed to initialize Pure DeepSeek service: {e}")
                print(f"Error type: {type(e).__name__}")
                self.session = None
        else:
            print("DeepSeek API key not found or invalid. Using fallback AI service.")
    
    def is_available(self) -> bool:
        """Check if DeepSeek service is available"""
        if self.session is None:
            return False
        
        # Additional check: verify the API key is valid
        try:
            return bool(self.api_key and self.api_key.startswith('sk-'))
        except Exception as e:
            print(f"DeepSeek availability check failed: {e}")
            return False
    
    def generate_response(self, question: str, context: str, law_references: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate AI response using DeepSeek API with caching"""
        if not self.is_available():
            return {
                'message': 'DeepSeek service is not available. Please check your API key.',
                'law_references': law_references,
                'confidence': 'low'
            }
        
        # Check cache first
        cached_response = response_cache.get(question, context)
        if cached_response:
            cached_response['source'] = 'deepseek_cached'
            return cached_response
        
        # Retry logic with exponential backoff
        max_retries = 3
        base_delay = 1  # Start with 1 second delay
        
        for attempt in range(max_retries):
            try:
                print(f"DeepSeek API attempt {attempt + 1}/{max_retries}")
                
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

CRITICAL INSTRUCTIONS - Follow this EXACT format for ALL responses:

**RESPONSE STRUCTURE (MANDATORY):**

1. **MAIN INFORMATION SECTION:**
   - Write 2-3 comprehensive paragraphs explaining the topic
   - Use clear, professional language suitable for academic use
   - Include specific law references and details
   - Make it informative and educational

2. **SUMMARY SECTION:**
   - Start with "SUMMARY" (all caps) as a bold heading
   - Write 1 introductory paragraph explaining the main concept
   - Follow with a bulleted list of 3-4 key points
   - End with 1 concluding sentence that ties everything together
   - DO NOT repeat "Summary" again - use only "SUMMARY" once

3. **SOURCES SECTION:**
   - Start with "Sources (MLA Format)" as a bold heading
   - List sources in proper MLA format as bullet points
   - Include hyperlinked URLs where available
   - Use real, verifiable Philippine law sources only

4. **FOLLOW-UP QUESTION:**
   - End with a helpful follow-up question
   - Make it relevant to the topic and useful for students
   - Use format: "Would you like me to [suggestion]? It's helpful for [reason]."

**QUALITY REQUIREMENTS:**
- Ensure all legal bases are real, cite-ready sources (law title, section, citation of real jurisprudence/issuance).
- Never fabricate citations or legal information.
- Focus exclusively on Philippine architecture laws, building codes, and related regulations.
- Maintain a business casual, professional, and respectful tone.
- Be educational and helpful for architecture students
- Use real, verifiable sources only
- Make responses comprehensive but well-organized
- Always include practical implications for architects

Answer:
"""
                
                # Prepare the request payload
                payload = {
                    "model": "deepseek-chat",
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are Arki AI, an expert assistant for Philippine Architecture Laws. You provide clean, document-like responses with: 1) Main information paragraphs, 2) SUMMARY section (all caps, use only once) with bullet points, 3) Sources in MLA format, 4) Follow-up question. Use clear formatting with bold headings and bullet points. Focus on real Philippine laws only - never fabricate citations."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "max_tokens": 800,
                    "temperature": 0.3
                }
                
                # Generate response using DeepSeek with optimized settings
                print(f"Sending request to DeepSeek for question: {question[:50]}...")
                start_time = time.time()
                
                response = self.session.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    timeout=30
                )
                
                end_time = time.time()
                print(f"DeepSeek API call completed in {end_time - start_time:.2f} seconds")
                
                if response.status_code == 200:
                    response_data = response.json()
                    ai_response = response_data['choices'][0]['message']['content'].strip()
                    print(f"DeepSeek response received: {len(ai_response)} characters")
                    
                    response_data = {
                        'message': ai_response,
                        'law_references': law_references,
                        'confidence': 'high',
                        'source': 'deepseek'
                    }
                    
                    # Cache the response
                    response_cache.set(question, response_data, context)
                    
                    return response_data
                else:
                    print(f"DeepSeek API Error: {response.status_code} - {response.text}")
                    if attempt == max_retries - 1:
                        return {
                            'message': f'DeepSeek API Error: {response.status_code} - {response.text}',
                            'law_references': law_references,
                            'confidence': 'low',
                            'source': 'deepseek_error'
                        }
                    
            except Exception as e:
                print(f"DeepSeek API Error (attempt {attempt + 1}): {e}")
                print(f"Error type: {type(e).__name__}")
                
                # If this is the last attempt, return error
                if attempt == max_retries - 1:
                    return {
                        'message': f'DeepSeek API Error after {max_retries} attempts: {str(e)}',
                        'law_references': law_references,
                        'confidence': 'low',
                        'source': 'deepseek_error'
                    }
                
                # Wait before retry with exponential backoff
                delay = base_delay * (2 ** attempt)
                print(f"Waiting {delay} seconds before retry...")
                time.sleep(delay)
    
    def generate_quiz_questions(self, topic: str, difficulty: str, count: int, laws_context: str) -> List[Dict[str, Any]]:
        """Generate quiz questions using DeepSeek API"""
        if not self.is_available():
            return []
        
        try:
            prompt = f"""
Generate {count} quiz questions about {topic} based on Philippine architecture laws.

Context:
{laws_context}

Difficulty: {difficulty}

Requirements:
- Questions should be specific to Philippine architecture laws
- Include multiple choice answers (A, B, C, D)
- Provide correct answer and explanation
- Make questions educational and relevant for architecture students

Format each question as JSON with:
- question: The question text
- options: Array of 4 options [A, B, C, D]
- correct_answer: The correct option letter
- explanation: Brief explanation of the correct answer

Return as a JSON array of questions.
"""
            
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert in Philippine architecture laws. Generate educational quiz questions that help students learn about building codes, construction laws, and architectural regulations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            response = self.session.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                response_data = response.json()
                content = response_data['choices'][0]['message']['content'].strip()
                
                # Try to parse JSON response
                try:
                    questions = json.loads(content)
                    if isinstance(questions, list):
                        return questions[:count]  # Limit to requested count
                except json.JSONDecodeError:
                    print("Failed to parse quiz questions JSON")
                    return []
            
            return []
            
        except Exception as e:
            print(f"Error generating quiz questions: {e}")
            return []

# Create global instance
pure_deepseek_service = PureDeepSeekService()
