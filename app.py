import streamlit as st
import requests
import uuid
from config import settings

# Construct the Backend API base URL using settings
BACKEND_BASE_URL = f"http://{settings.api_host}:{settings.api_port}/api"

st.set_page_config(
    page_title="Gemini AI Chatbot",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Inject modern typography and custom styling for a premium UI feel
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

/* Typography styling */
html, body, [class*="css"], .stMarkdown {
    font-family: 'Outfit', sans-serif;
}

/* Gradient Header Title */
.gradient-title {
    font-size: 2.6rem;
    font-weight: 700;
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 40%, #ec4899 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 2px;
    padding-bottom: 5px;
}

.sub-text {
    font-size: 1.0rem;
    color: #71717a;
    margin-bottom: 24px;
}

/* Sidebar Info Card styles */
.sidebar-panel {
    background-color: rgba(124, 58, 237, 0.05);
    border: 1px solid rgba(124, 58, 237, 0.15);
    border-radius: 12px;
    padding: 16px;
    margin-top: 10px;
    margin-bottom: 20px;
}

.status-dot {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    margin-right: 8px;
}
.status-green { background-color: #22c55e; }
.status-red { background-color: #ef4444; }
.status-orange { background-color: #f97316; }

/* Customizing Streamlit's native buttons */
div.stButton > button {
    border-radius: 8px;
    font-weight: 500;
    transition: all 0.2s ease-in-out;
}
</style>
""", unsafe_allow_html=True)

# Helper Functions
def get_backend_health():
    """Checks the FastAPI backend connection and configuration health."""
    try:
        response = requests.get(f"{BACKEND_BASE_URL}/health", timeout=2)
        if response.status_code == 200:
            return response.json()
    except requests.exceptions.RequestException:
        pass
    return None

def clear_session_history(session_id: str):
    """Sends a request to clear backend session cache."""
    try:
        requests.delete(f"{BACKEND_BASE_URL}/chat/{session_id}", timeout=3)
    except Exception:
        pass

# Initialize Session ID (UUID) if not already created
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# Initialize local messages list
if "messages" not in st.session_state:
    st.session_state.messages = []
    
    # Proactively sync session history from backend on page refresh
    backend_status = get_backend_health()
    if backend_status:
        try:
            resp = requests.get(f"{BACKEND_BASE_URL}/chat/{st.session_state.session_id}", timeout=2)
            if resp.status_code == 200:
                st.session_state.messages = resp.json()
        except Exception:
            pass

# SIDEBAR PANEL - Health diagnostics and controls
with st.sidebar:
    st.image("https://img.icons8.com/nolan/96/artificial-intelligence.png", width=64)
    st.markdown("### Gemini AI Chatbot Settings")
    st.markdown("Configuration and runtime diagnostics:")
    
    # Perform Health Check
    health_data = get_backend_health()
    
    if health_data is None:
        # Backend is offline
        st.markdown(
            '<div class="sidebar-panel">'
            '<span class="status-dot status-red"></span><strong>Backend:</strong> Offline<br>'
            '<p style="font-size:0.85rem; color:#ef4444; margin-top:8px;">'
            'FastAPI server is not reachable. Ensure the backend is running via: <br>'
            '<code>uvicorn main:app --reload</code></p>'
            '</div>', 
            unsafe_allow_html=True
        )
    else:
        # Backend online
        api_status = health_data.get("api_key_status", "missing_or_invalid")
        model_name = health_data.get("model_configured", "Unknown")
        
        if api_status == "configured":
            st.markdown(
                f'<div class="sidebar-panel">'
                f'<span class="status-dot status-green"></span><strong>Backend:</strong> Connected<br>'
                f'💬 <strong>Model:</strong> <code>{model_name}</code>'
                f'</div>', 
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div class="sidebar-panel">'
                f'<span class="status-dot status-orange"></span><strong>Backend:</strong> Action Required<br>'
                f'💬 <strong>Model:</strong> <code>{model_name}</code><br>'
                f'<p style="font-size:0.85rem; color:#f97316; margin-top:8px;">'
                f'API key is missing or configured with a placeholder. Update your <code>.env</code> file.'
                f'</p>'
                f'</div>', 
                unsafe_allow_html=True
            )
            
    st.divider()
    
    # Session Reset button
    st.markdown("##### Manage Conversation")
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        clear_session_history(st.session_state.session_id)
        st.session_state.messages = []
        st.rerun()

# MAIN CHAT AREA
st.markdown('<div class="gradient-title">Gemini AI Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-text">A modern, modular AI chatbot powered by FastAPI and the new Google Gen AI SDK.</div>', unsafe_allow_html=True)

# Render Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input & Message Generation
if prompt := st.chat_input("Ask me anything..."):
    # 1. Add user message to state and render it
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
        
    # 2. Call the API to fetch the model response
    with st.chat_message("assistant"):
        # Show loading indicator during API latency
        with st.spinner("Assistant is thinking..."):
            try:
                response = requests.post(
                    f"{BACKEND_BASE_URL}/chat",
                    json={
                        "session_id": st.session_state.session_id,
                        "message": prompt
                    },
                    timeout=60 # Adequate timeout for standard generation
                )
                
                if response.status_code == 200:
                    data = response.json()
                    assistant_reply = data["response"]
                    st.markdown(assistant_reply)
                    
                    # Update local state message history to sync with backend
                    st.session_state.messages = data["history"]
                
                elif response.status_code == 401:
                    # Specific handling for auth failure
                    error_detail = response.json().get("detail", "Unauthorized")
                    st.error("🔑 API Key Error")
                    st.markdown(f"**Details:** {error_detail}")
                    
                else:
                    # Catch other server-level failures
                    error_detail = response.json().get("detail", "Internal server error")
                    st.error("⚠️ Backend API Service Error")
                    st.markdown(f"**Details:** {error_detail}")
                    
            except requests.exceptions.ConnectionError:
                st.error("🔌 Connection Failure")
                st.markdown(
                    "Could not connect to the FastAPI backend. "
                    "Make sure your backend server is active at "
                    f"`{BACKEND_BASE_URL.replace('/api', '')}`."
                )
            except Exception as e:
                st.error("🔮 Unexpected Error")
                st.markdown(f"An unexpected error occurred: `{str(e)}`")
