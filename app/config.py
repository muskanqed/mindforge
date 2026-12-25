import os
from google import genai
from dotenv import load_dotenv
from mem0 import Memory

load_dotenv(".env", override=True)

google_api_key = os.getenv("GOOGLE_API_KEY")

if not google_api_key:
    raise ValueError("GOOGLE_API_KEY is missing from .env")

gemini_client = genai.Client(api_key=google_api_key)

config = {
    "llm": {
        "provider": "gemini",
        "config": {
            "model": "gemini-3.5-flash-lite",
            "api_key": google_api_key,
            "temperature": 0.1,
            "max_tokens": 2000,
        },
    },
    "embedder": {
        "provider": "gemini",
        "config": {
            "model": "models/gemini-embedding-001",
            "api_key": google_api_key,
            "embedding_dims": 1536,
        },
    },
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "mindforge_memories",
            "host": "localhost",
            "port": 6333,
            "embedding_model_dims": 1536
        }
    },
}

memory = Memory.from_config(config)