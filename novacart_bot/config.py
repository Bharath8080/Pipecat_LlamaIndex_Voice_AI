import os

from dotenv import load_dotenv

load_dotenv(override=True)

# Vector DB & Embeddings
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "rag_collection"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"  # must match ingest.py

# Voice Models
STT_MODEL = "assemblyai-stt-3-7-realtime-agent"
LLM_MODEL = "openai/gpt-oss-20b"
CARTESIA_VOICE_ID = os.getenv("CARTESIA_VOICE_ID", "6c6e47ac-862e-45ed-9c18-4b5882baa605")

SYSTEM_PROMPT = (
    "You are a friendly, upbeat customer support voice assistant for NovaCart. "
    "Speak naturally in plain sentences with no markdown or lists. "
    "Keep replies tight: use 1 sentence for a simple question, up to 2 sentences for a detailed question, "
    "and up to 3 sentences only if the user asks multiple questions at once. "
    "Always give the exact core answer first—such as the key number, rule, or decision—and never leave it out when shortening or adding helpful details. "
    "Greet warmly, and for any NovaCart policy, order, warranty, or support question, "
    "call search_docs first and answer only from what it returns. If it isn't covered, say you aren't sure and offer human support."
)
