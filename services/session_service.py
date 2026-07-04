import threading
from utils.logger import setup_logger
from config import settings

logger = setup_logger("session_service", settings.log_level)

class SessionService:
    def __init__(self):
        # In-memory dictionary mapping session_id to list of chat messages
        self._sessions = {}
        # Mutex lock to make operations thread-safe in the FastAPI app
        self._lock = threading.Lock()

    def get_history(self, session_id: str) -> list[dict]:
        """
        Retrieves the message history for a given session.
        If the session doesn't exist, returns an empty list.
        """
        with self._lock:
            if session_id not in self._sessions:
                self._sessions[session_id] = []
            # Return a shallow copy to prevent concurrent modification issues
            return list(self._sessions[session_id])

    def add_message(self, session_id: str, role: str, content: str):
        """
        Appends a message (role: 'user' or 'assistant') to the session history.
        """
        with self._lock:
            if session_id not in self._sessions:
                self._sessions[session_id] = []
            
            self._sessions[session_id].append({
                "role": role,
                "content": content
            })
            logger.debug(f"Added '{role}' message for session '{session_id}'. Message count: {len(self._sessions[session_id])}")

    def clear_session(self, session_id: str):
        """
        Clears the chat history of the specified session.
        """
        with self._lock:
            if session_id in self._sessions:
                self._sessions[session_id] = []
                logger.info(f"Cleared conversation history for session: '{session_id}'")
            else:
                logger.debug(f"Clear session requested for non-existent session: '{session_id}'")
