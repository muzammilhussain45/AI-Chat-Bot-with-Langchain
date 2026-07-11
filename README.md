# AI Chatbot

## Introduction

This project is a Streamlit-based chatbot built with LangGraph and LangChain. It supports threaded conversations, stores chat history in SQLite, and can use Google Gemini or OpenAI models through the backend configuration.

## How to Run the Project

1. Create and activate a Python virtual environment.
2. Install the dependencies:

```bash
pip install -r requirements.txt
```

3. Add your API keys and any required environment variables to a `.env` file.
4. Start the Streamlit app:

```bash
streamlit run app.py
```

5. Open the local URL shown in the terminal to use the chatbot.

## Notes

- Conversation history is saved in `chatbot.db`.
- You can switch models in `chatbot_backend.py` by changing the LLM configuration.