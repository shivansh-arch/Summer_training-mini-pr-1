from google import genai
from google.genai import types
from google.genai.errors import APIError
from config import settings
from utils.logger import setup_logger

logger = setup_logger("gemini_service", settings.log_level)

class GeminiServiceError(Exception):
    """Base exception for Gemini service errors."""
    pass

class InvalidAPIKeyError(GeminiServiceError):
    """Raised when the Gemini API key is missing or invalid."""
    pass

class GeminiService:
    def __init__(self):
        self.api_key = settings.gemini_api_key
        self.model = settings.gemini_model
        self._validate_api_key()
        
        # Initialize client lazily to avoid throwing errors on import
        self.client = None

    def _validate_api_key(self):
        """
        Validates that a valid-looking API key is present.
        """
        if not self.api_key or self.api_key.strip() == "" or "your_gemini_api_key_here" in self.api_key:
            logger.error("Gemini API key is missing or configured with placeholder value.")
            raise InvalidAPIKeyError(
                "Gemini API key is not configured. Please update the GEMINI_API_KEY value "
                "in your `.env` file with a valid API key from Google AI Studio."
            )

    def _get_client(self) -> genai.Client:
        """
        Returns the GenAI client. Initializes it if not already done.
        """
        if not self.client:
            self._validate_api_key()
            try:
                # Initialize Google Gen AI client
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.error(f"Failed to initialize Google Gen AI Client: {e}")
                raise GeminiServiceError(f"Failed to initialize Gemini Client: {str(e)}")
        return self.client

    def _map_history(self, history: list[dict]) -> list[types.Content]:
        """
        Maps standard chat message dictionaries to types.Content required by google-genai SDK.
        """
        mapped_history = []
        for message in history:
            # Map standard roles to Gemini roles: user -> user, assistant -> model
            role = "user" if message.get("role") == "user" else "model"
            content_text = message.get("content", "")
            
            mapped_history.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=content_text)]
                )
            )
        return mapped_history

    def generate_chat_response(self, prompt: str, history: list[dict]) -> str:
        """
        Creates a chat session with the provided history and sends the new prompt to Gemini.
        Returns the text response.
        """
        client = self._get_client()
        mapped_history = self._map_history(history)
        
        try:
            logger.info(f"Initiating chat generation with model '{self.model}'...")
            
            # Create a chat session with historical messages
            chat = client.chats.create(
                model=self.model,
                history=mapped_history
            )
            
            # Send the new message to get a response
            response = chat.send_message(prompt)
            
            if not response.text:
                logger.warning("Received empty response text from Gemini API.")
                return "I received an empty response. Please try rephrasing your message."
                
            return response.text
            
        except APIError as e:
            logger.error(f"Gemini API error occurred: {e}")
            if e.code == 403 or "API_KEY_INVALID" in str(e):
                raise InvalidAPIKeyError(
                    "The provided Gemini API key is invalid. Please check your credentials."
                )
            raise GeminiServiceError(f"Gemini API error: {str(e)}")
            
        except Exception as e:
            logger.error(f"Unexpected error in Gemini service: {e}")
            raise GeminiServiceError(f"An unexpected error occurred: {str(e)}")
