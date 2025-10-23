"""
Gemini Integration for Smart Grocery Memory Agent
================================================
Handles Google Gemini API integration for intent classification and natural language processing.
"""

import os
import json
from typing import Dict, List, Optional, Any, Tuple
import google.generativeai as genai
from dotenv import load_dotenv

# Import prompt loader for centralized prompt management
from .prompt_loader import get_prompt_loader

# Load environment variables
load_dotenv()


class GeminiIntegration:
    """Handles Google Gemini API integration for LLM operations."""
    
    def __init__(self):
        """Initialize Gemini integration with API key."""
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Initialize prompt loader for centralized prompt management
        self.prompt_loader = get_prompt_loader()

    def classify_intent(self, message: str) -> Tuple[str, float, Dict[str, Any]]:
        """
        Classify user intent using Gemini.
        
        Args:
            message: User input message
            
        Returns:
            Tuple of (intent, confidence, extracted_info)
        """
        try:
            prompt = self.prompt_loader.format_legacy_prompt('intent_classification', message=message)
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            result = json.loads(response_text)
            
            return (
                result.get('intent', 'unknown'),
                result.get('confidence', 0.0),
                result.get('extracted_info', {})
            )
        except Exception as e:
            print(f"Error in intent classification: {e}")
            return 'unknown', 0.0, {}
    
    def extract_purchase_info(self, message: str) -> Dict[str, Any]:
        """
        Extract purchase information from message using Gemini.
        
        Args:
            message: User input message
            
        Returns:
            Dictionary with extracted purchase information
        """
        try:
            prompt = self.prompt_loader.format_legacy_prompt('purchase_extraction', message=message)
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            result = json.loads(response_text)
            
            # Convert date strings to datetime objects if present
            from datetime import datetime
            
            if result.get('date_purchased'):
                try:
                    result['date_purchased'] = datetime.strptime(result['date_purchased'], '%Y-%m-%d')
                except ValueError:
                    result['date_purchased'] = None
            
            if result.get('expiry_date'):
                try:
                    result['expiry_date'] = datetime.strptime(result['expiry_date'], '%Y-%m-%d')
                except ValueError:
                    result['expiry_date'] = None
            
            return result
        except Exception as e:
            print(f"Error in purchase extraction: {e}")
            return {
                'item': 'unknown item',
                'store': None,
                'date_purchased': None,
                'expiry_date': None,
                'notes': message
            }
    
    def extract_shopping_items(self, message: str) -> Dict[str, Any]:
        """
        Extract shopping list items from message using Gemini.
        
        Args:
            message: User input message
            
        Returns:
            Dictionary with extracted shopping information
        """
        try:
            prompt = self.prompt_loader.format_legacy_prompt('shopping_extraction', message=message)
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            result = json.loads(response_text)
            
            return result
        except Exception as e:
            print(f"Error in shopping extraction: {e}")
            return {
                'action': 'add',
                'items': ['unknown item'],
                'notes': message
            }
    
    def generate_response(self, context: str, user_message: str) -> str:
        """
        Generate a natural language response using Gemini.
        
        Args:
            context: Context about what the system is doing
            user_message: User's message
            
        Returns:
            Generated response text
        """
        try:
            prompt = self.prompt_loader.format_legacy_prompt('response_generation', context=context, user_message=user_message)
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I'm sorry, I had trouble processing your request. Please try again."
    
    def test_connection(self) -> bool:
        """
        Test the Gemini API connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            response = self.model.generate_content("Hello, test message")
            return response.text is not None
        except Exception as e:
            print(f"Gemini API test failed: {e}")
            return False
