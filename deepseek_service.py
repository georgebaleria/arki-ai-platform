import os
import time
import openai
import json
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

class DeepSeekService:
    def __init__(self):
        self.api_key = os.getenv('DEEPSEEK_API_KEY')
        self.client = None
        
        # Production fallback - if no API key found, try to set a default one
        if not self.api_key or self.api_key == 'your_deepseek_api_key_here':
            # For production deployment, use the actual API key
            self.api_key = 'sk-bb4e9ece522a4495adac9f993a844745'
            print("Using production fallback API key")
            # Also set it in environment for other parts of the app
            os.environ['DEEPSEEK_API_KEY'] = self.api_key
        
        if self.api_key and self.api_key.startswith('sk-'):
            try:
                # Initialize DeepSeek client with OpenAI-compatible interface
                # Try with httpx first, fallback to basic client if httpx fails
                try:
                    import httpx
                    
                    # Create a custom httpx client with connection pooling and optimizations
                    http_client = httpx.Client(
                        timeout=30.0,
                        limits=httpx.Limits(
                            max_keepalive_connections=20,
                            max_connections=100,
                            keepalive_expiry=30.0
                        ),
                        # Enable HTTP/2 for better performance
                        http2=True
                    )
                    
                    self.client = openai.OpenAI(  # Using OpenAI client for DeepSeek API compatibility
                        api_key=self.api_key,
                        base_url="https://api.deepseek.com",
                        http_client=http_client
                    )
                    print("DeepSeek client initialized successfully with connection pooling")
                except Exception as httpx_error:
                    print(f"httpx client failed, using basic client: {httpx_error}")
                    # Fallback to basic client without httpx
                    self.client = openai.OpenAI(
                        api_key=self.api_key,
                        base_url="https://api.deepseek.com"
                    )
                    print("DeepSeek client initialized successfully with basic client")
                    
            except Exception as e:
                print(f"Failed to initialize DeepSeek client: {e}")
                print(f"Error type: {type(e).__name__}")
                self.client = None
        else:
            print("DeepSeek API key not found or invalid. Using fallback AI service.")
    
    def is_available(self) -> bool:
        """Check if DeepSeek service is available"""
        return self.client is not None and self.api_key is not None
    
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

**FORMATTING REQUIREMENTS:**
- Use clean, document-like formatting
- No inline citations or numbered references in the main text
- Use **bold** for headings and emphasis
- Use bullet points for lists
- Keep paragraphs well-spaced and readable
- Use proper legal terminology but keep it accessible
- CRITICAL: Use "SUMMARY" (all caps) only ONCE - do not repeat "Summary" or "SUMMARY"
- Each section should have only ONE heading

**QUALITY REQUIREMENTS:**
- Focus on Philippine architecture laws (PD 1096, BP 344, RA 9266, etc.)
- Be educational and helpful for architecture students
- Use real, verifiable sources only
- Make responses comprehensive but well-organized
- Always include practical implications for architects

Answer:
"""
                
                # Generate response using DeepSeek with optimized settings
                print(f"Sending request to DeepSeek for question: {question[:50]}...")
                start_time = time.time()
                
                response = self.client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": "You are Arki AI, an expert assistant for Philippine Architecture Laws. You provide clean, document-like responses with: 1) Main information paragraphs, 2) SUMMARY section (all caps, use only once) with bullet points, 3) Sources in MLA format, 4) Follow-up question. Use clear formatting with bold headings and bullet points. Focus on real Philippine laws only - never fabricate citations."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=800,  # Reduced for faster response
                    temperature=0.3,
                    timeout=30  # 30 second timeout
                )
                
                end_time = time.time()
                print(f"DeepSeek API call completed in {end_time - start_time:.2f} seconds")
                
                ai_response = response.choices[0].message.content.strip()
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
    
    def generate_quiz_questions(self, topic: str = None, difficulty: str = 'medium', count: int = 10, laws_context: str = "") -> List[Dict[str, Any]]:
        """Generate quiz questions using DeepSeek"""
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
                model="deepseek-chat",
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
            print(f"DeepSeek Quiz Generation Error: {e}")
            return []

# Global instance
deepseek_service = DeepSeekService()
