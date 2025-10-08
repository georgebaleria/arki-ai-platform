#!/usr/bin/env python3
"""
Test script for DeepSeek response quality and format
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config.env')

print("Testing DeepSeek Response Quality and Format...")
print(f"API Key loaded: {'Yes' if os.getenv('DEEPSEEK_API_KEY') else 'No'}")

try:
    from deepseek_service import deepseek_service
    print(f"DeepSeek Service Available: {deepseek_service.is_available()}")
    
    if deepseek_service.is_available():
        print("\n" + "="*60)
        print("TESTING RESPONSE FORMAT AND QUALITY")
        print("="*60)
        
        # Test with a specific architectural law question
        test_question = "Who can prepare architectural plans in the Philippines?"
        test_context = "Architectural practice in the Philippines is regulated by Republic Act No. 9266 (Architecture Act of 2004)"
        test_references = [
            {'code': 'RA 9266', 'title': 'Architecture Act of 2004', 'category': 'Professional Practice'},
            {'code': 'PD 1096', 'title': 'National Building Code', 'category': 'Building Laws'}
        ]
        
        print(f"\nQuestion: {test_question}")
        print("\nGenerating response...")
        
        response = deepseek_service.generate_response(test_question, test_context, test_references)
        
        if response.get('error'):
            print(f"Error: {response.get('error')}")
        else:
            print("\n" + "="*60)
            print("RESPONSE RECEIVED:")
            print("="*60)
            try:
                print(response.get('message', ''))
            except UnicodeEncodeError:
                print("Response contains Unicode characters that cannot be displayed in this terminal")
                print("Response length:", len(response.get('message', '')))
            print("\n" + "="*60)
            print("RESPONSE ANALYSIS:")
            print("="*60)
            print(f"Source: {response.get('source', 'unknown')}")
            print(f"Confidence: {response.get('confidence', 'unknown')}")
            print(f"Length: {len(response.get('message', ''))} characters")
            
            # Check if response follows the required format
            message = response.get('message', '')
            format_checks = {
                "Has Summary Answer": "Summary Answer" in message or "Direct Response" in message,
                "Has Legal Basis": "Legal Basis" in message or "Real, Cite-Ready Sources" in message,
                "Has Context & Outcome": "Context & Outcome" in message or "Outcome Summary" in message,
                "Has AI Summary": "AI-Generated Summary" in message or "AI Summary" in message,
                "Has References": "Reference List" in message or "Cite-Ready Reference" in message,
                "Has Law Citations": "• Law:" in message or "Republic Act" in message,
                "Professional Tone": "consulting legal professionals" in message.lower()
            }
            
            print("\nFormat Compliance Check:")
            for check, passed in format_checks.items():
                status = "PASS" if passed else "FAIL"
                print(f"  {check}: {status}")
            
            total_passed = sum(format_checks.values())
            print(f"\nOverall Format Score: {total_passed}/{len(format_checks)} ({total_passed/len(format_checks)*100:.1f}%)")
            
    else:
        print("DeepSeek service is not available")
        
except Exception as e:
    print(f"Error testing DeepSeek: {e}")
    import traceback
    traceback.print_exc()