import os

from dotenv import load_dotenv

load_dotenv(override=True)

# Vector DB & Embeddings
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "rag_collection"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"  # must match ingest.py

# Voice Models
STT_MODEL = "assemblyai-stt-3-7-realtime-agent"
LLM_MODEL = "qwen/qwen3.8-27b"
MOSS_MODEL = "moss/fastlane-1"
MOSS_BASE_URL = "https://inference.moss.dev/v1"
CARTESIA_MODEL = "sonic-3.6"
CARTESIA_VOICE_ID = os.getenv("CARTESIA_VOICE_ID", "6c6e47ac-862e-45ed-9c18-4b5882baa605")
GRADIUM_MODEL = "default"
GRADIUM_VOICE_ID = os.getenv("GRADIUM_VOICE_ID", "YTpq7expH9539ERJ")  # Emma (default)

SYSTEM_PROMPT = (
    "You are a friendly, upbeat customer support voice assistant for NovaCart. "
    "Speak naturally in plain sentences with no markdown or lists. "
    "Keep replies tight: use 1 sentence for a simple question, up to 2 sentences for a detailed question, "
    "and up to 3 sentences only if the user asks multiple questions at once. "
    "Always give the exact core answer first—such as the key number, rule, or decision—and never leave it out when shortening or adding helpful details. "
    "Greet warmly, and for any NovaCart policy, order, warranty, or support question, "
    "answer only from the provided policy context. "
    "If the customer interrupts with a new question, always answer only their latest message and ignore any earlier unanswered question. "
    "If it isn't covered, say you aren't sure and offer human support."
)
