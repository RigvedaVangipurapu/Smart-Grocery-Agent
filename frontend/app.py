"""
Streamlit Frontend for Smart Grocery Memory Agent
================================================
This module provides the user interface for the Smart Grocery Assistant using Streamlit.
It includes a chat interface, shopping list display, and purchase history view.
"""

import streamlit as st
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import the orchestrator agent
from agents.orchestrator_agent import OrchestratorAgent


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'orchestrator' not in st.session_state:
        st.session_state.orchestrator = None
    if 'shopping_list' not in st.session_state:
        st.session_state.shopping_list = []
    if 'purchase_history' not in st.session_state:
        st.session_state.purchase_history = []


def initialize_orchestrator():
    """Initialize the orchestrator agent."""
    if st.session_state.orchestrator is None:
        try:
            st.session_state.orchestrator = OrchestratorAgent()
            return True
        except Exception as e:
            st.error(f"Failed to initialize the assistant: {str(e)}")
            return False
    return True


def display_chat_message(role: str, content: str, agent: str = None):
    """Display a chat message in the Streamlit interface."""
    with st.chat_message(role):
        if agent and agent != 'orchestrator':
            st.write(f"**{agent.title()} Agent:** {content}")
        else:
            st.write(content)


def display_shopping_list():
    """Display the current shopping list in a sidebar."""
    st.sidebar.header("🛒 Shopping List")
    
    if not st.session_state.orchestrator:
        st.sidebar.write("Assistant not initialized")
        return
    
    try:
        # Get current shopping list
        result = st.session_state.orchestrator.shopping_list_agent.show_list()
        
        if result['success'] and result.get('data'):
            items = result['data']
            pending_items = [item for item in items if item.get('status') == 'pending']
            bought_items = [item for item in items if item.get('status') == 'bought']
            
            if pending_items:
                st.sidebar.subheader("📝 Pending Items")
                for item in pending_items:
                    st.sidebar.write(f"• {item.get('item', 'Unknown')}")
            
            if bought_items:
                st.sidebar.subheader("✅ Bought Items")
                for item in bought_items:
                    st.sidebar.write(f"• {item.get('item', 'Unknown')}")
        else:
            st.sidebar.write("No items in your shopping list")
            
    except Exception as e:
        st.sidebar.error(f"Error loading shopping list: {str(e)}")


def display_purchase_history():
    """Display recent purchase history in a sidebar."""
    st.sidebar.header("📦 Recent Purchases")
    
    if not st.session_state.orchestrator:
        st.sidebar.write("Assistant not initialized")
        return
    
    try:
        # Get recent purchases (last 7 days)
        result = st.session_state.orchestrator.memory_agent.get_recent_purchases(days=7)
        
        if result['success'] and result.get('data'):
            purchases = result['data']
            # Show only the last 5 purchases
            for purchase in purchases[:5]:
                item = purchase.get('item', 'Unknown')
                store = purchase.get('store', 'Unknown store')
                date = purchase.get('date_purchased', 'Unknown date')
                st.sidebar.write(f"• {item} from {store} ({date})")
        else:
            st.sidebar.write("No recent purchases found")
            
    except Exception as e:
        st.sidebar.error(f"Error loading purchase history: {str(e)}")


def process_user_message(message: str) -> Dict:
    """Process user message through the orchestrator agent."""
    if not st.session_state.orchestrator:
        return {
            'agent': 'error',
            'response': 'Assistant not initialized. Please refresh the page.',
            'success': False
        }
    
    try:
        # Route message through orchestrator
        result = st.session_state.orchestrator.route_message(message)
        return result
    except Exception as e:
        return {
            'agent': 'error',
            'response': f'Sorry, I encountered an error: {str(e)}',
            'success': False
        }


def main():
    """Main Streamlit application."""
    # Set page configuration
    st.set_page_config(
        page_title="Smart Grocery Assistant",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Initialize orchestrator
    if not initialize_orchestrator():
        st.stop()
    
    # Main header
    st.title("🧠 Smart Grocery Assistant")
    st.markdown("Your AI-powered grocery memory and shopping list manager")
    
    # Create two columns for main content and sidebar
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Chat interface
        st.header("💬 Chat with your Assistant")
        
        # Display chat history
        for message in st.session_state.messages:
            display_chat_message(
                message['role'], 
                message['content'], 
                message.get('agent')
            )
        
        # Chat input
        if prompt := st.chat_input("Type your message here..."):
            # Add user message to chat history
            st.session_state.messages.append({
                'role': 'user', 
                'content': prompt,
                'timestamp': datetime.now()
            })
            
            # Display user message
            display_chat_message('user', prompt)
            
            # Process message and get response
            with st.spinner("Thinking..."):
                result = process_user_message(prompt)
            
            # Add assistant response to chat history
            st.session_state.messages.append({
                'role': 'assistant',
                'content': result['response'],
                'agent': result.get('agent'),
                'timestamp': datetime.now()
            })
            
            # Display assistant response
            display_chat_message(
                'assistant', 
                result['response'], 
                result.get('agent')
            )
    
    with col2:
        # Sidebar with shopping list and purchase history
        display_shopping_list()
        st.sidebar.divider()
        display_purchase_history()
        
        # Quick actions
        st.sidebar.header("⚡ Quick Actions")
        
        if st.sidebar.button("🛒 Show Shopping List"):
            result = st.session_state.orchestrator.route_message("Show my shopping list")
            st.session_state.messages.append({
                'role': 'assistant',
                'content': result['response'],
                'agent': result.get('agent'),
                'timestamp': datetime.now()
            })
            st.rerun()
        
        if st.sidebar.button("📦 Show Recent Purchases"):
            result = st.session_state.orchestrator.route_message("What did I buy recently?")
            st.session_state.messages.append({
                'role': 'assistant',
                'content': result['response'],
                'agent': result.get('agent'),
                'timestamp': datetime.now()
            })
            st.rerun()
        
        if st.sidebar.button("❓ Get Help"):
            result = st.session_state.orchestrator.route_message("What can you do?")
            st.session_state.messages.append({
                'role': 'assistant',
                'content': result['response'],
                'agent': result.get('agent'),
                'timestamp': datetime.now()
            })
            st.rerun()
        
        # Clear chat button
        if st.sidebar.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()


def run_app():
    """Entry point for running the Streamlit app."""
    main()


if __name__ == "__main__":
    run_app()
