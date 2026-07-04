# Gemini AI Chatbot (FastAPI + Streamlit + Python)

This is a production-quality, modular, and highly scalable AI chatbot application. It is powered by the **Google Gemini API** (using the modern `google-genai` Python SDK), handles session state and APIs using **FastAPI**, and provides a responsive, beautifully styled, ChatGPT-like interface using **Streamlit**.

---

## Architecture Overview

The system is structured as a decoupled backend-frontend application:

- **Frontend (`app.py`)**: Built with Streamlit, managing user interaction, rendering message bubbles, displaying thinking animations, and communicating with the backend API via HTTP. Custom HSL gradients and layout styling provide a premium dark-mode compatible UI.
- **Backend (`main.py`)**: Powered by FastAPI and Uvicorn. Exposes REST endpoints to manage active sessions and trigger Gemini completions.
- **Services (`services/`)**:
  - `gemini_service.py`: Interacts with the official `google-genai` client, handles token/SDK configurations, and manages exceptions.
  - `session_service.py`: Manages thread-safe in-memory session mappings (`session_id` -> chat history list).
- **Routes (`routes/chat_routes.py`)**: Maps FastAPI paths (`/api/chat`, `/api/health`, etc.) to service handlers.
- **Configuration (`config.py`)**: Loads environment parameters from a local `.env` file using Pydantic Settings.

---

## Project Structure

```text
gemini_chatbot/
├── .env                  # Configuration keys and secrets (ignored by Git)
├── requirements.txt      # Project dependencies
├── README.md             # Setup and running instructions (this file)
├── config.py             # App-wide settings parsed with Pydantic
├── main.py               # FastAPI server entrypoint
├── app.py                # Streamlit UI app
├── services/
│   ├── __init__.py
│   ├── gemini_service.py # Interacts with Google Gen AI SDK
│   └── session_service.py# Thread-safe chat session state manager
├── routes/
│   ├── __init__.py
│   └── chat_routes.py    # FastAPI router definitions
└── utils/
    ├── __init__.py
    └── logger.py         # Structured system logger
```

---

## Installation & Setup

Follow these steps to configure and run the application locally on macOS/Linux/Windows:

### 1. Clone/Navigate to the Project Directory
Ensure your terminal session is in the root directory:
```bash
cd gemini_chatbot
```

### 2. Create a Virtual Environment
It is highly recommended to isolate dependencies in a virtual environment:
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows, use: venv\Scripts\activate
```

### 3. Install Dependencies
Install all package requirements defined in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Open the `.env` file in the root folder. Update the placeholder key `your_gemini_api_key_here` with your actual Gemini API key obtained from Google AI Studio:

```env
GEMINI_API_KEY=AIzaSy...your_actual_key_here
GEMINI_MODEL=gemini-2.5-flash
API_HOST=127.0.0.1
API_PORT=8000
LOG_LEVEL=INFO
```

---

## Running the Application

For the application to function, you need to run both the FastAPI backend server and the Streamlit frontend UI.

### Step A: Start the FastAPI Backend
In a terminal window (with the virtual environment activated), start the FastAPI server:
```bash
uvicorn main:app --reload
```
- The backend will start on: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- You can view the automated Swagger API documentation at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Step B: Start the Streamlit Frontend
Open a separate terminal window, navigate to the project directory, activate the virtual environment, and start Streamlit:
```bash
streamlit run app.py
```
- The frontend will start and open automatically in your browser (usually at [http://localhost:8501](http://localhost:8501)).

---

## API Documentation

The backend provides the following HTTP endpoints:

### 1. Health & Configuration Check
- **Endpoint**: `GET /api/health`
- **Response**:
  ```json
  {
    "status": "ok",
    "model_configured": "gemini-2.5-flash",
    "api_key_status": "configured"
  }
  ```

### 2. Send Message
- **Endpoint**: `POST /api/chat`
- **Request Body**:
  ```json
  {
    "session_id": "unique-uuid-string",
    "message": "Hello, explain photosynthesis."
  }
  ```
- **Response**:
  ```json
  {
    "session_id": "unique-uuid-string",
    "response": "Photosynthesis is the process...",
    "history": [
      { "role": "user", "content": "Hello, explain photosynthesis." },
      { "role": "assistant", "content": "Photosynthesis is the process..." }
    ]
  }
  ```

### 3. Clear Chat Session
- **Endpoint**: `DELETE /api/chat/{session_id}`
- **Response**: `204 No Content` (clears the conversation history for that session).
