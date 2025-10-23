"""
LangChain Integration for Smart Grocery Memory Agent
===================================================
This module provides LangChain-based LLM integration with Google Gemini.
It replaces the direct Gemini integration with a more structured LangChain approach.
"""

import os
import json
from typing import Dict, List, Optional, Any, Tuple
from dotenv import load_dotenv

# LangChain imports for LLM integration
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain.output_parsers import PydanticOutputParser
from langchain_core.pydantic_v1 import BaseModel, Field

# Import prompt loader for centralized prompt management
from .prompt_loader import get_prompt_loader

# Load environment variables
load_dotenv()


class IntentClassification(BaseModel):
    """
    Pydantic model for structured intent classification output.
    This ensures the LLM returns properly formatted JSON for intent classification.
    """
    intent: str = Field(description="The classified intent category")
    confidence: float = Field(description="Confidence score between 0 and 1")
    reasoning: str = Field(description="Brief explanation of the classification")
    extracted_info: Dict[str, Any] = Field(description="Any relevant information extracted from the message")


class PurchaseInfo(BaseModel):
    """
    Pydantic model for structured purchase information extraction.
    This ensures the LLM returns properly formatted purchase data.
    """
    item: str = Field(description="Name of the purchased item")
    store: Optional[str] = Field(description="Store where item was purchased", default=None)
    date_purchased: Optional[str] = Field(description="Date of purchase in YYYY-MM-DD format", default=None)
    expiry_date: Optional[str] = Field(description="Expiry date in YYYY-MM-DD format", default=None)
    notes: Optional[str] = Field(description="Additional notes or context", default=None)


class ShoppingInfo(BaseModel):
    """
    Pydantic model for structured shopping list information extraction.
    This ensures the LLM returns properly formatted shopping data.
    """
    action: str = Field(description="Action to perform: 'add' or 'remove'")
    items: List[str] = Field(description="List of items to add or remove")
    notes: Optional[str] = Field(description="Additional notes or context", default=None)


class LangChainIntegration:
    """
    LangChain-based integration for LLM operations.
    
    This class provides a structured approach to using Google Gemini through LangChain,
    with proper prompt templates, output parsing, and error handling.
    """
    
    def __init__(self):
        """
        Initialize LangChain integration with Google Gemini.
        
        Sets up the LLM model, output parsers, and prompt templates for different tasks.
        """
        # Get API key from environment
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        # Initialize Google Gemini LLM through LangChain
        # This provides better integration with LangChain's ecosystem
        # Note: convert_system_message_to_human=True is required for Gemini
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            temperature=0.1,  # Low temperature for more consistent outputs
            google_api_key=self.api_key,
            convert_system_message_to_human=True  # Required for Gemini
        )
        
        # Initialize output parsers for structured responses
        # These ensure the LLM returns properly formatted JSON
        self.intent_parser = PydanticOutputParser(pydantic_object=IntentClassification)
        self.purchase_parser = PydanticOutputParser(pydantic_object=PurchaseInfo)
        self.shopping_parser = PydanticOutputParser(pydantic_object=ShoppingInfo)
        
        # Initialize prompt loader for centralized prompt management
        self.prompt_loader = get_prompt_loader()
        
        # Create prompt templates for different tasks
        # These provide consistent, well-structured prompts for the LLM
        self._create_prompt_templates()
    
    def _create_prompt_templates(self):
        """
        Create LangChain prompt templates for different tasks.
        
        Prompt templates provide a structured way to format prompts and include
        instructions for the LLM on how to respond.
        """
        
        # Intent classification prompt template
        # Load system and human templates from YAML files
        intent_system_template = self.prompt_loader.get_system_template('intent_classification')
        intent_human_template = self.prompt_loader.get_human_template('intent_classification')
        
        self.intent_prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(intent_system_template),
            HumanMessagePromptTemplate.from_template(intent_human_template)
        ])
        
        # Purchase information extraction prompt template
        # Load system and human templates from YAML files
        purchase_system_template = self.prompt_loader.get_system_template('purchase_extraction')
        purchase_human_template = self.prompt_loader.get_human_template('purchase_extraction')
        
        self.purchase_prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(purchase_system_template),
            HumanMessagePromptTemplate.from_template(purchase_human_template)
        ])
        
        # Shopping list extraction prompt template
        # Load system and human templates from YAML files
        shopping_system_template = self.prompt_loader.get_system_template('shopping_extraction')
        shopping_human_template = self.prompt_loader.get_human_template('shopping_extraction')
        
        self.shopping_prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(shopping_system_template),
            HumanMessagePromptTemplate.from_template(shopping_human_template)
        ])
    
    def classify_intent(self, message: str) -> Tuple[str, float, Dict[str, Any]]:
        """
        Classify user intent using LangChain and structured output parsing.
        
        This method uses LangChain's prompt templates and output parsers to ensure
        the LLM returns properly structured intent classification data.
        
        Args:
            message: User input message to classify
            
        Returns:
            Tuple of (intent, confidence, extracted_info)
        """
        try:
            # Format the prompt with the user message and output format instructions
            # The format_instructions tell the LLM exactly how to structure its response
            formatted_prompt = self.intent_prompt.format_messages(
                message=message,
                format_instructions=self.intent_parser.get_format_instructions()
            )
            
            # Get response from the LLM
            # LangChain handles the API call and response processing
            response = self.llm.invoke(formatted_prompt)
            
            # Parse the response using the Pydantic output parser
            # This ensures we get a properly structured IntentClassification object
            parsed_result = self.intent_parser.parse(response.content)
            
            return (
                parsed_result.intent,
                parsed_result.confidence,
                parsed_result.extracted_info
            )
            
        except Exception as e:
            print(f"Error in intent classification: {e}")
            # Return fallback values if parsing fails
            return 'unknown', 0.0, {}
    
    def extract_purchase_info(self, message: str) -> Dict[str, Any]:
        """
        Extract purchase information using LangChain and structured output parsing.
        
        This method uses LangChain's prompt templates to extract structured purchase data
        from natural language user input.
        
        Args:
            message: User input message containing purchase information
            
        Returns:
            Dictionary with extracted purchase information
        """
        try:
            # Format the prompt with the user message and output format instructions
            formatted_prompt = self.purchase_prompt.format_messages(
                message=message,
                format_instructions=self.purchase_parser.get_format_instructions()
            )
            
            # Get response from the LLM
            response = self.llm.invoke(formatted_prompt)
            
            # Parse the response using the Pydantic output parser
            parsed_result = self.purchase_parser.parse(response.content)
            
            # Convert the Pydantic model to a dictionary
            # This makes it easier to work with in the rest of the application
            result = parsed_result.dict()
            
            # Convert date strings to datetime objects if present
            # This ensures proper date handling throughout the application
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
            # Return fallback values if extraction fails
            return {
                'item': 'unknown item',
                'store': None,
                'date_purchased': None,
                'expiry_date': None,
                'notes': message
            }
    
    def extract_shopping_items(self, message: str) -> Dict[str, Any]:
        """
        Extract shopping list items using LangChain and structured output parsing.
        
        This method uses LangChain's prompt templates to extract shopping list actions
        and items from natural language user input.
        
        Args:
            message: User input message containing shopping list information
            
        Returns:
            Dictionary with extracted shopping information
        """
        try:
            # Format the prompt with the user message and output format instructions
            formatted_prompt = self.shopping_prompt.format_messages(
                message=message,
                format_instructions=self.shopping_parser.get_format_instructions()
            )
            
            # Get response from the LLM
            response = self.llm.invoke(formatted_prompt)
            
            # Parse the response using the Pydantic output parser
            parsed_result = self.shopping_parser.parse(response.content)
            
            # Convert the Pydantic model to a dictionary
            return parsed_result.dict()
            
        except Exception as e:
            print(f"Error in shopping extraction: {e}")
            # Return fallback values if extraction fails
            return {
                'action': 'add',
                'items': ['unknown item'],
                'notes': message
            }
    
    def generate_response(self, context: str, user_message: str) -> str:
        """
        Generate a natural language response using LangChain.
        
        This method uses LangChain to generate contextual, helpful responses
        based on the current context and user message.
        
        Args:
            context: Context about what the system is doing
            user_message: User's message
            
        Returns:
            Generated response text
        """
        try:
            # Load response generation templates from YAML files
            system_template = self.prompt_loader.get_system_template('response_generation')
            human_template = self.prompt_loader.get_human_template('response_generation')
            
            # Create a simple prompt for response generation
            # This uses LangChain's message format for better context handling
            messages = [
                SystemMessage(content=system_template.format(context=context)),
                HumanMessage(content=human_template.format(user_message=user_message))
            ]
            
            # Get response from the LLM
            response = self.llm.invoke(messages)
            return response.content.strip()
            
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I'm sorry, I had trouble processing your request. Please try again."
    
    def test_connection(self) -> bool:
        """
        Test the LangChain + Gemini API connection.
        
        This method verifies that the LangChain integration is working properly
        and can communicate with the Google Gemini API.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Test with a simple message to verify the connection works
            test_messages = [HumanMessage(content="Hello, test message")]
            response = self.llm.invoke(test_messages)
            return response.content is not None
        except Exception as e:
            print(f"LangChain + Gemini API test failed: {e}")
            return False
