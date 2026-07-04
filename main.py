import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.chat_routes import router as chat_router
from config import settings
from utils.logger import setup_logger

logger = setup_logger("main", settings.log_level)

app = FastAPI(
    title="Gemini Chatbot API Backend",
    description="A robust, modular, and production-quality FastAPI backend for the Gemini Chatbot.",
    version="1.0.0"
)

# Enable CORS for frontend flexibility (e.g. if Streamlit and FastAPI run on different hosts/ports)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Chat endpoints router
app.include_router(chat_router)

@app.on_event("startup")
async def startup_event():
    logger.info("=========================================")
    logger.info("Starting Gemini Chatbot Backend Server...")
    logger.info(f"Configured Host: {settings.api_host}")
    logger.info(f"Configured Port: {settings.api_port}")
    logger.info(f"Configured Gemini Model: {settings.gemini_model}")
    logger.info("=========================================")
    
    # Check API key configuration and warn if placeholder remains
    if not settings.gemini_api_key or "your_gemini_api_key_here" in settings.gemini_api_key:
        logger.warning(
            "\n\n!!! WARNING !!!\n"
            "GEMINI_API_KEY environment variable is not set or contains the default placeholder.\n"
            "Please update the GEMINI_API_KEY variable in your `.env` file before calling the chatbot endpoints.\n"
        )

if __name__ == "__main__":
    # Allows running the backend directly using `python main.py`
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
