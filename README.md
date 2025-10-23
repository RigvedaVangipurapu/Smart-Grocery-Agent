# 🧠 Smart Grocery Memory Agent

An AI-powered multi-agent grocery assistant with natural language understanding, persistent memory for purchases, smart shopping list management, and context-aware suggestions.

## 📋 Features

- **Natural Language Understanding**: Talk to the assistant naturally, just like you would with a human
- **Purchase Tracking**: Record your grocery purchases with store, date, and expiry information
- **Shopping List Management**: Add, remove, and view items on your shopping list
- **Context-Aware Suggestions**: Get intelligent recommendations when you're at a specific store
- **Expiry Tracking**: Keep track of items that are expiring soon
- **Purchase History**: View your recent purchase history

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Google Gemini API key (get one at https://makersuite.google.com/app/apikey)

### Installation

1. **Clone or download the repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your Gemini API key**
   
   Create a `.env` file in the project root and add your API key:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   
   Or set it as an environment variable:
   ```bash
   export GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run main.py
   ```
   
   Or simply:
   ```bash
   python main.py
   ```

The application will open in your default web browser at `http://localhost:8501`

## 💬 How to Use

### Recording Purchases

Talk to the assistant naturally about your purchases:

- "I bought milk from Target"
- "I got eggs yesterday that expire in a week"
- "I purchased bread from Whole Foods"

### Managing Your Shopping List

Add, remove, or view items on your shopping list:

- "Add coffee to my list"
- "Remove milk from my list"
- "Show my shopping list"
- "What's on my list?"

### Checking Purchase History

View your recent purchases:

- "What did I buy recently?"
- "Show me my purchase history"
- "What did I get last week?"

### Expiry Tracking

Check what's expiring soon:

- "What expires soon?"
- "Check expiry dates"
- "What's expiring this week?"

### Store Context

Get intelligent suggestions when you're at a store:

- "I'm at Target"
- "I'm in Whole Foods"

## 🏗️ Project Structure

```
Smart Grocery Assistant/
├── agents/                      # Agent modules
│   ├── orchestrator_agent.py   # Main orchestrator
│   ├── memory_agent.py          # Purchase tracking
│   ├── shopping_list_agent.py  # Shopping list management
│   ├── langchain_integration.py # LLM integration
│   ├── prompt_loader.py         # Prompt management
│   └── prompts/                 # YAML prompt templates
├── database/                    # SQLite database
│   ├── schema.py                # Database schema
│   └── grocery_agent.db         # SQLite database file
├── frontend/                    # Streamlit UI
│   └── app.py                   # Main frontend app
├── main.py                      # Application entry point
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🔧 Technical Stack

- **LLM Framework**: LangChain
- **LLM API**: Google Gemini Pro
- **Database**: SQLite
- **Frontend**: Streamlit
- **Language**: Python 3.9+

## 🎯 Development Status

This is the MVP (Minimum Viable Product) version of the Smart Grocery Assistant.

**Completed Features:**
- ✅ Core agent infrastructure
- ✅ Database setup with SQLite
- ✅ LangChain integration with Google Gemini
- ✅ Streamlit frontend with chat interface
- ✅ Shopping list management
- ✅ Purchase tracking and history
- ✅ Intent classification and routing

**Planned Features (Future Phases):**
- Vector database integration for enhanced memory
- WhatsApp integration via Twilio
- Reminder system for expiring items
- Advanced analytics and insights

## 🐛 Troubleshooting

### "GEMINI_API_KEY not found"
Make sure you've set your Gemini API key in a `.env` file or as an environment variable.

### "ModuleNotFoundError"
Install all dependencies with `pip install -r requirements.txt`

### Database errors
The database will be created automatically on first run. If you encounter issues, delete `database/grocery_agent.db` and restart the application.

### Streamlit/Altair compatibility issues
Make sure you have the correct versions installed:
```bash
pip install streamlit==1.12.0 'altair<5'
```

## 📝 Notes

- The assistant uses natural language processing to understand your requests
- All data is stored locally in a SQLite database
- The assistant requires an internet connection to communicate with Google Gemini API
- Your purchase history and shopping list persist across sessions

## 🤝 Contributing

This is a personal project, but suggestions and feedback are welcome!

## 📄 License

This project is for educational and personal use.

## 📞 Support

For issues or questions, please refer to the project documentation in `todo.txt` and `Smart Grocery Agent .txt`.

---

Built with ❤️ using LangChain, Google Gemini, and Streamlit
