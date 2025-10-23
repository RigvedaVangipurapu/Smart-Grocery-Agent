"""
Orchestrator Agent for Smart Grocery Memory Agent
================================================
This is the main orchestrator that routes user messages to appropriate specialized agents
and manages the overall conversation flow using LangChain framework.

The orchestrator acts as the central hub that:
1. Receives user messages
2. Uses LangChain + Gemini to classify intent
3. Routes messages to appropriate specialized agents
4. Coordinates responses from multiple agents
5. Manages conversation context and state
"""

import os
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime

# Import specialized agents for different grocery tasks
from .memory_agent import MemoryAgent
from .shopping_list_agent import ShoppingListAgent

# Import LangChain integration for LLM operations
from .langchain_integration import LangChainIntegration


class OrchestratorAgent:
    """
    Main orchestrator that routes messages to specialized agents using LangChain.
    
    This class serves as the central coordinator for the multi-agent grocery assistant.
    It uses LangChain's structured approach to handle intent classification and
    route user messages to the appropriate specialized agents.
    """
    
    def __init__(self):
        """
        Initialize the orchestrator with specialized agents and LangChain integration.
        
        This sets up all the necessary components:
        - Memory agent for purchase tracking
        - Shopping list agent for list management
        - LangChain integration for LLM operations
        """
        # Initialize specialized agents for different grocery tasks
        # Each agent handles a specific domain of grocery management
        self.memory_agent = MemoryAgent()
        self.shopping_list_agent = ShoppingListAgent()
        
        # Initialize LangChain integration for LLM operations
        # This provides structured, reliable LLM interactions
        self.langchain = LangChainIntegration()
    
    def classify_intent(self, message: str) -> Tuple[str, float, Dict[str, Any]]:
        """
        Classify user intent using LangChain + Gemini LLM.
        
        This method uses LangChain's structured approach to classify user intents
        into predefined categories, ensuring consistent and reliable intent recognition.
        
        Args:
            message: User input message to classify
            
        Returns:
            Tuple of (intent, confidence_score, extracted_info)
                - intent: The classified intent category
                - confidence: Confidence score between 0 and 1
                - extracted_info: Any relevant information extracted from the message
        """
        return self.langchain.classify_intent(message)
    
    def route_message(self, message: str, context: Optional[Dict] = None) -> Dict:
        """
        Route user message to appropriate agent using LangChain-based intent classification.
        
        This is the main entry point for processing user messages. It:
        1. Classifies the user's intent using LangChain + Gemini
        2. Routes the message to the appropriate specialized agent
        3. Returns a structured response with success status and data
        
        Args:
            message: User input message to process
            context: Optional conversation context (for future use)
            
        Returns:
            Dictionary containing:
                - agent: Which agent handled the request
                - intent: The classified intent
                - response: Human-readable response message
                - success: Boolean indicating if the operation succeeded
                - data: Any structured data returned by the agent
        """
        # Initialize context if not provided
        # Context will be used for maintaining conversation state in future versions
        if context is None:
            context = {}
        
        # Step 1: Classify user intent using LangChain + Gemini
        # This uses structured prompts and output parsing for reliable classification
        intent, confidence, extracted_info = self.classify_intent(message)
        
        # Step 2: Route to appropriate specialized agent based on classified intent
        # Each intent type is handled by a specific agent with domain expertise
        if intent == 'purchase_recording':
            # Route to memory agent for recording purchases
            return self._handle_purchase_recording(message, context, extracted_info)
        elif intent == 'shopping_list_add':
            # Route to shopping list agent for adding items
            return self._handle_shopping_list_add(message, context, extracted_info)
        elif intent == 'shopping_list_remove':
            # Route to shopping list agent for removing items
            return self._handle_shopping_list_remove(message, context, extracted_info)
        elif intent == 'shopping_list_show':
            # Route to shopping list agent for displaying the list
            return self._handle_shopping_list_show(message, context)
        elif intent == 'purchase_history':
            # Route to memory agent for retrieving purchase history
            return self._handle_purchase_history(message, context)
        elif intent == 'expiry_tracking':
            # Route to memory agent for checking expiry dates
            return self._handle_expiry_tracking(message, context)
        elif intent == 'store_context':
            # Route to orchestrator for store-specific suggestions
            return self._handle_store_context(message, context, extracted_info)
        elif intent == 'greeting':
            # Handle greetings directly in orchestrator
            return self._handle_greeting(message, context)
        elif intent == 'help':
            # Handle help requests directly in orchestrator
            return self._handle_help(message, context)
        else:
            # Handle unknown or unclear intents
            return self._handle_unknown(message, context)
    
    def _handle_purchase_recording(self, message: str, context: Dict, extracted_info: Dict) -> Dict:
        """
        Handle purchase recording requests using LangChain-based information extraction.
        
        This method processes user messages about purchases they've made by:
        1. Using LangChain + Gemini to extract structured purchase information
        2. Recording the purchase in the database via the memory agent
        3. Returning a confirmation response to the user
        
        Args:
            message: User message about a purchase
            context: Conversation context (unused in current implementation)
            extracted_info: Pre-extracted information from intent classification
            
        Returns:
            Dictionary with response information and success status
        """
        try:
            # Step 1: Extract structured purchase information using LangChain + Gemini
            # This uses structured prompts and Pydantic models for reliable data extraction
            purchase_info = self.langchain.extract_purchase_info(message)
            
            # Step 2: Record the purchase in the database using the memory agent
            # The memory agent handles all database operations for purchase storage
            result = self.memory_agent.record_purchase(
                item=purchase_info['item'],
                store=purchase_info.get('store'),
                date_purchased=purchase_info.get('date_purchased'),
                expiry_date=purchase_info.get('expiry_date'),
                notes=purchase_info.get('notes')
            )
            
            # Step 3: Return structured response with success status and data
            return {
                'agent': 'memory',
                'intent': 'purchase_recording',
                'response': result['message'],
                'success': result['success'],
                'data': result.get('data')
            }
        except Exception as e:
            # Handle any errors that occur during purchase recording
            return {
                'agent': 'memory',
                'intent': 'purchase_recording',
                'response': f"Sorry, I had trouble recording that purchase: {str(e)}",
                'success': False,
                'error': str(e)
            }
    
    def _handle_shopping_list_add(self, message: str, context: Dict, extracted_info: Dict) -> Dict:
        """
        Handle adding items to shopping list using LangChain-based information extraction.
        
        This method processes user requests to add items to their shopping list by:
        1. Using LangChain + Gemini to extract items from the user's message
        2. Adding each item to the shopping list via the shopping list agent
        3. Returning a summary of successful additions
        
        Args:
            message: User message about adding items to shopping list
            context: Conversation context (unused in current implementation)
            extracted_info: Pre-extracted information from intent classification
            
        Returns:
            Dictionary with response information and success status
        """
        try:
            # Step 1: Extract shopping items using LangChain + Gemini
            # This uses structured prompts to reliably identify items to add
            shopping_info = self.langchain.extract_shopping_items(message)
            items = shopping_info.get('items', [])
            
            # Step 2: Add each item to the shopping list using the shopping list agent
            # The shopping list agent handles all database operations for list management
            results = []
            for item in items:
                result = self.shopping_list_agent.add_item(item)
                results.append(result)
            
            # Step 3: Calculate success rate and generate response message
            success_count = sum(1 for r in results if r['success'])
            response = f"Added {success_count} item(s) to your shopping list!"
            
            # Step 4: Return structured response with success status and data
            return {
                'agent': 'shopping_list',
                'intent': 'shopping_list_add',
                'response': response,
                'success': success_count > 0,
                'data': results
            }
        except Exception as e:
            # Handle any errors that occur during item addition
            return {
                'agent': 'shopping_list',
                'intent': 'shopping_list_add',
                'response': f"Sorry, I had trouble adding items to your list: {str(e)}",
                'success': False,
                'error': str(e)
            }
    
    def _handle_shopping_list_remove(self, message: str, context: Dict, extracted_info: Dict) -> Dict:
        """
        Handle removing items from shopping list using LangChain-based information extraction.
        
        This method processes user requests to remove items from their shopping list by:
        1. Using LangChain + Gemini to extract items from the user's message
        2. Removing each item from the shopping list via the shopping list agent
        3. Returning a summary of successful removals
        
        Args:
            message: User message about removing items from shopping list
            context: Conversation context (unused in current implementation)
            extracted_info: Pre-extracted information from intent classification
            
        Returns:
            Dictionary with response information and success status
        """
        try:
            # Step 1: Extract shopping items using LangChain + Gemini
            # This uses structured prompts to reliably identify items to remove
            shopping_info = self.langchain.extract_shopping_items(message)
            items = shopping_info.get('items', [])
            
            # Step 2: Remove each item from the shopping list using the shopping list agent
            # The shopping list agent handles all database operations for list management
            results = []
            for item in items:
                result = self.shopping_list_agent.remove_item(item)
                results.append(result)
            
            # Step 3: Calculate success rate and generate response message
            success_count = sum(1 for r in results if r['success'])
            response = f"Removed {success_count} item(s) from your shopping list!"
            
            # Step 4: Return structured response with success status and data
            return {
                'agent': 'shopping_list',
                'intent': 'shopping_list_remove',
                'response': response,
                'success': success_count > 0,
                'data': results
            }
        except Exception as e:
            # Handle any errors that occur during item removal
            return {
                'agent': 'shopping_list',
                'intent': 'shopping_list_remove',
                'response': f"Sorry, I had trouble removing items from your list: {str(e)}",
                'success': False,
                'error': str(e)
            }
    
    def _handle_shopping_list_show(self, message: str, context: Dict) -> Dict:
        """
        Handle displaying the shopping list.
        
        This method processes user requests to view their shopping list by:
        1. Retrieving the current shopping list from the database
        2. Formatting the list for display
        3. Returning the formatted list to the user
        
        Args:
            message: User message requesting to see the shopping list
            context: Conversation context (unused in current implementation)
            
        Returns:
            Dictionary with response information and shopping list data
        """
        try:
            # Step 1: Retrieve the shopping list from the database
            # The shopping list agent handles all database operations for list retrieval
            result = self.shopping_list_agent.show_list()
            
            # Step 2: Return structured response with the shopping list data
            return {
                'agent': 'shopping_list',
                'intent': 'shopping_list_show',
                'response': result['message'],
                'success': result['success'],
                'data': result.get('data')
            }
        except Exception as e:
            # Handle any errors that occur during list retrieval
            return {
                'agent': 'shopping_list',
                'intent': 'shopping_list_show',
                'response': f"Sorry, I had trouble showing your list: {str(e)}",
                'success': False,
                'error': str(e)
            }
    
    def _handle_purchase_history(self, message: str, context: Dict) -> Dict:
        """
        Handle purchase history requests.
        
        This method processes user requests to view their purchase history by:
        1. Extracting the time period from the user's message
        2. Retrieving recent purchases from the database via the memory agent
        3. Formatting the history for display
        
        Args:
            message: User message requesting purchase history
            context: Conversation context (unused in current implementation)
            
        Returns:
            Dictionary with response information and purchase history data
        """
        try:
            # Step 1: Extract time period from the user's message
            # This uses simple pattern matching to determine how far back to look
            days = self._extract_time_period(message)
            
            # Step 2: Retrieve recent purchases from the database
            # The memory agent handles all database operations for purchase retrieval
            result = self.memory_agent.get_recent_purchases(days=days)
            
            # Step 3: Return structured response with the purchase history data
            return {
                'agent': 'memory',
                'intent': 'purchase_history',
                'response': result['message'],
                'success': result['success'],
                'data': result.get('data')
            }
        except Exception as e:
            # Handle any errors that occur during history retrieval
            return {
                'agent': 'memory',
                'intent': 'purchase_history',
                'response': f"Sorry, I had trouble getting your purchase history: {str(e)}",
                'success': False,
                'error': str(e)
            }
    
    def _handle_expiry_tracking(self, message: str, context: Dict) -> Dict:
        """
        Handle expiry tracking requests.
        
        This method processes user requests to check for expiring items by:
        1. Retrieving items that are expiring soon from the database
        2. Formatting the expiry information for display
        3. Returning the expiring items to the user
        
        Args:
            message: User message requesting expiry information
            context: Conversation context (unused in current implementation)
            
        Returns:
            Dictionary with response information and expiring items data
        """
        try:
            # Step 1: Retrieve expiring items from the database
            # The memory agent handles all database operations for expiry tracking
            result = self.memory_agent.get_expiring_items()
            
            # Step 2: Return structured response with the expiring items data
            return {
                'agent': 'memory',
                'intent': 'expiry_tracking',
                'response': result['message'],
                'success': result['success'],
                'data': result.get('data')
            }
        except Exception as e:
            # Handle any errors that occur during expiry tracking
            return {
                'agent': 'memory',
                'intent': 'expiry_tracking',
                'response': f"Sorry, I had trouble checking expiry dates: {str(e)}",
                'success': False,
                'error': str(e)
            }
    
    def _handle_store_context(self, message: str, context: Dict, extracted_info: Dict) -> Dict:
        """
        Handle store context requests using LangChain-based information extraction.
        
        This method processes user messages about being at a specific store by:
        1. Extracting the store name from the user's message
        2. Retrieving recent purchases from that store
        3. Getting the current shopping list
        4. Generating intelligent suggestions based on history and current needs
        
        Args:
            message: User message about being at a store
            context: Conversation context (unused in current implementation)
            extracted_info: Pre-extracted information from intent classification
            
        Returns:
            Dictionary with response information and store-specific suggestions
        """
        try:
            # Step 1: Extract store name from the user's message
            # First try to use pre-extracted info from intent classification
            store = extracted_info.get('store')
            if not store:
                # Fallback to simple extraction if not available in extracted_info
                store = self._extract_store_name(message)
            
            # Step 2: Get recent purchases from that specific store
            # This helps provide context about what the user typically buys there
            recent_purchases = self.memory_agent.get_purchases_by_store(store)
            
            # Step 3: Get current shopping list
            # This shows what the user currently needs to buy
            shopping_list = self.shopping_list_agent.show_list()
            
            # Step 4: Generate intelligent suggestions based on history and current needs
            # This combines purchase history with current shopping list for smart recommendations
            suggestions = self._generate_store_suggestions(store, recent_purchases, shopping_list)
            
            # Step 5: Format response message with store context and suggestions
            response = f"You're at {store}! Here are some suggestions based on your history and current list:\n\n"
            response += suggestions
            
            # Step 6: Return structured response with all relevant data
            return {
                'agent': 'orchestrator',
                'intent': 'store_context',
                'response': response,
                'success': True,
                'data': {
                    'store': store,
                    'recent_purchases': recent_purchases.get('data', []),
                    'shopping_list': shopping_list.get('data', []),
                    'suggestions': suggestions
                }
            }
        except Exception as e:
            # Handle any errors that occur during store context processing
            return {
                'agent': 'orchestrator',
                'intent': 'store_context',
                'response': f"Sorry, I had trouble processing your store context: {str(e)}",
                'success': False,
                'error': str(e)
            }
    
    def _handle_greeting(self, message: str, context: Dict) -> Dict:
        """
        Handle greeting messages from users.
        
        This method processes user greetings by:
        1. Selecting a friendly, helpful greeting message
        2. Introducing the assistant's capabilities
        3. Encouraging the user to interact with the system
        
        Args:
            message: User greeting message
            context: Conversation context (unused in current implementation)
            
        Returns:
            Dictionary with greeting response and success status
        """
        # Step 1: Define a variety of friendly greeting messages
        # This provides variety in responses to make the interaction feel more natural
        greetings = [
            "Hello! I'm your Smart Grocery Assistant. I can help you track purchases, manage your shopping list, and remember what you've bought. What would you like to do?",
            "Hi there! I'm here to help with your grocery needs. I can record purchases, manage your shopping list, and track expiry dates. How can I assist you today?",
            "Hey! Welcome to your Smart Grocery Assistant. I can help you keep track of what you've bought and what you need to buy. What's on your mind?"
        ]
        
        # Step 2: Randomly select a greeting to provide variety
        # This makes the interaction feel more natural and less robotic
        import random
        response = random.choice(greetings)
        
        # Step 3: Return structured response with greeting
        return {
            'agent': 'orchestrator',
            'intent': 'greeting',
            'response': response,
            'success': True
        }
    
    def _handle_help(self, message: str, context: Dict) -> Dict:
        """
        Handle help requests from users.
        
        This method processes user requests for help by:
        1. Providing comprehensive information about the assistant's capabilities
        2. Showing example commands for each feature
        3. Encouraging natural language interaction
        
        Args:
            message: User help request message
            context: Conversation context (unused in current implementation)
            
        Returns:
            Dictionary with help information and success status
        """
        # Step 1: Define comprehensive help text with examples
        # This provides users with clear guidance on how to use the assistant
        help_text = """
I'm your Smart Grocery Assistant! Here's what I can help you with:

**Recording Purchases:**
- "I bought milk from Target"
- "I got eggs yesterday that expire in a week"
- "I purchased bread from Whole Foods"

**Managing Shopping List:**
- "Add coffee to my list"
- "Remove milk from my list"
- "Show my shopping list"
- "What's on my list?"

**Checking History:**
- "What did I buy recently?"
- "Show me my purchase history"
- "What did I get last week?"

**Expiry Tracking:**
- "What expires soon?"
- "Check expiry dates"
- "What's expiring this week?"

**Store Context:**
- "I'm at Target"
- "I'm in Whole Foods"
- "I'm at the grocery store"

Just talk to me naturally and I'll understand what you need!
        """.strip()
        
        # Step 2: Return structured response with help information
        return {
            'agent': 'orchestrator',
            'intent': 'help',
            'response': help_text,
            'success': True
        }
    
    def _handle_unknown(self, message: str, context: Dict) -> Dict:
        """
        Handle unknown or unclear messages from users.
        
        This method processes messages where the intent is unclear by:
        1. Acknowledging that the message wasn't understood
        2. Providing examples of what the assistant can do
        3. Encouraging the user to rephrase or ask for help
        
        Args:
            message: User message that couldn't be classified
            context: Conversation context (unused in current implementation)
            
        Returns:
            Dictionary with helpful guidance and success status (False)
        """
        # Step 1: Acknowledge that the message wasn't understood
        # This helps the user know their message was received but not processed
        response = "I'm not sure I understand. You can ask me to:\n"
        
        # Step 2: Provide examples of what the assistant can do
        # This gives users clear guidance on how to interact with the system
        response += "• Record purchases (e.g., 'I bought milk from Target')\n"
        response += "• Manage your shopping list (e.g., 'Add coffee to my list')\n"
        response += "• Check your purchase history (e.g., 'What did I buy recently?')\n"
        response += "• Get help (e.g., 'What can you do?')\n\n"
        
        # Step 3: Encourage the user to try again
        # This maintains engagement and helps users learn how to interact
        response += "Try rephrasing your request or ask for help!"
        
        # Step 4: Return structured response with guidance
        return {
            'agent': 'orchestrator',
            'intent': 'unknown',
            'response': response,
            'success': False
        }
    
    def _extract_time_period(self, message: str) -> int:
        """
        Extract time period from user message using simple pattern matching.
        
        This is a fallback method for extracting time periods when LangChain
        extraction is not available or fails. It uses simple string matching
        to identify common time period expressions.
        
        Args:
            message: User message containing time period information
            
        Returns:
            Number of days to look back for purchase history
        """
        # Step 1: Check for common time period expressions
        # This provides a simple way to extract time periods from natural language
        if 'last week' in message.lower():
            return 7
        elif 'last month' in message.lower():
            return 30
        elif 'yesterday' in message.lower():
            return 1
        else:
            # Default to last week if no specific time period is mentioned
            return 7
    
    def _extract_store_name(self, message: str) -> str:
        """
        Extract store name from user message using simple pattern matching.
        
        This is a fallback method for extracting store names when LangChain
        extraction is not available or fails. It uses simple string matching
        to identify common store names and location indicators.
        
        Args:
            message: User message containing store information
            
        Returns:
            Extracted store name or 'Unknown Store' if not found
        """
        # Step 1: Look for location indicators followed by store names
        # This handles patterns like "at Target", "in Whole Foods", "from Walmart"
        words = message.lower().split()
        for i, word in enumerate(words):
            if word in ['at', 'in', 'from'] and i + 1 < len(words):
                return words[i + 1].title()
        
        # Step 2: Check for common store names directly in the message
        # This handles cases where store names appear without location indicators
        common_stores = ['target', 'walmart', 'whole foods', 'safeway', 'kroger', 'costco', 'trader joe\'s']
        for store in common_stores:
            if store in message.lower():
                return store.title()
        
        # Step 3: Return default if no store is found
        return 'Unknown Store'
    
    def _generate_store_suggestions(self, store: str, recent_purchases: Dict, shopping_list: Dict) -> str:
        """
        Generate intelligent store-specific suggestions based on history and current needs.
        
        This method combines purchase history and current shopping list to provide
        contextual suggestions when the user is at a specific store. It helps users
        remember what they typically buy and what they currently need.
        
        Args:
            store: Name of the store the user is at
            recent_purchases: Recent purchases from this store
            shopping_list: Current shopping list items
            
        Returns:
            Formatted string with store-specific suggestions
        """
        # Step 1: Initialize suggestions list
        # This will contain all the suggestion text to be joined later
        suggestions = []
        
        # Step 2: Add recent purchases from this store
        # This helps users remember what they typically buy at this location
        recent_items = recent_purchases.get('data', [])
        if recent_items:
            suggestions.append("**Recent purchases from this store:**")
            # Show only the last 5 purchases to avoid overwhelming the user
            for purchase in recent_items[:5]:
                item_name = purchase.get('item', 'Unknown')
                purchase_date = purchase.get('date_purchased', 'Unknown date')
                suggestions.append(f"• {item_name} ({purchase_date})")
        
        # Step 3: Add current shopping list items
        # This shows what the user currently needs to buy
        list_items = shopping_list.get('data', [])
        if list_items:
            suggestions.append("\n**Items on your shopping list:**")
            # Only show pending items (not already bought)
            for item in list_items:
                if item.get('status') == 'pending':
                    item_name = item.get('item', 'Unknown')
                    suggestions.append(f"• {item_name}")
        
        # Step 4: Handle case where no suggestions are available
        # This provides a helpful message when there's no data to work with
        if not suggestions:
            suggestions.append("No recent purchases or shopping list items found.")
        
        # Step 5: Join all suggestions into a single formatted string
        # This creates a readable, well-formatted response
        return "\n".join(suggestions)
