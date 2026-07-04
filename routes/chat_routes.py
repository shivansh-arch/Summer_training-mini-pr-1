from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field
from services.gemini_service import GeminiService, InvalidAPIKeyError, GeminiServiceError
from services.session_service import SessionService
from config import settings
from utils.logger import setup_logger

logger = setup_logger("chat_routes", settings.log_level)
router = APIRouter(prefix="/api")

# Instantiate services to share state across requests (lazy load API client)
_gemini_service = GeminiService()
_session_service = SessionService()

def get_gemini_service() -> GeminiService:
    return _gemini_service

def get_session_service() -> SessionService:
    return _session_service

# Request & Response Schemas
class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Unique session identifier for the user's thread")
    message: str = Field(..., min_length=1, description="Message string sent to the chatbot")

class MessageItem(BaseModel):
    role: str = Field(..., description="Role of the message author: 'user' or 'assistant'")
    content: str = Field(..., description="The textual content of the message")

class ChatResponse(BaseModel):
    session_id: str
    response: str
    history: list[MessageItem]

class HealthResponse(BaseModel):
    status: str
    model_configured: str
    api_key_status: str

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    gemini_svc: GeminiService = Depends(get_gemini_service),
    session_svc: SessionService = Depends(get_session_service)
):
    """
    Sends a message to the chatbot. Automatically retrieves session history,
    calls Gemini API to generate the response, saves the history, and returns the response.
    """
    session_id = request.session_id
    user_message = request.message
    
    # 1. Fetch current chat history for session_id (excludes current prompt)
    history = session_svc.get_history(session_id)
    
    try:
        # 2. Call Gemini service to generate a response
        assistant_response = gemini_svc.generate_chat_response(user_message, history)
        
        # 3. Save both user message and assistant reply to the session manager
        session_svc.add_message(session_id, "user", user_message)
        session_svc.add_message(session_id, "assistant", assistant_response)
        
        # 4. Get updated history list to send back
        updated_history = session_svc.get_history(session_id)
        
        return ChatResponse(
            session_id=session_id,
            response=assistant_response,
            history=updated_history
        )
        
    except InvalidAPIKeyError as e:
        logger.error(f"Unauthorized API request: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except GeminiServiceError as e:
        logger.error(f"Gemini API request failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/chat/{session_id}", response_model=list[MessageItem])
async def get_history_endpoint(
    session_id: str,
    session_svc: SessionService = Depends(get_session_service)
):
    """
    Retrieves the entire conversation history for the specified session_id.
    """
    return session_svc.get_history(session_id)

@router.delete("/chat/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def clear_history_endpoint(
    session_id: str,
    session_svc: SessionService = Depends(get_session_service)
):
    """
    Clears conversation history for the specified session_id.
    """
    session_svc.clear_session(session_id)
    return

@router.get("/health", response_model=HealthResponse)
async def health_endpoint(
    gemini_svc: GeminiService = Depends(get_gemini_service)
):
    """
    Performs a health check and verifies whether the Gemini API key has been populated.
    """
    api_status = "configured"
    try:
        gemini_svc._validate_api_key()
    except InvalidAPIKeyError:
        api_status = "missing_or_invalid"
        
    return HealthResponse(
        status="ok",
        model_configured=settings.gemini_model,
        api_key_status=api_status
    )
