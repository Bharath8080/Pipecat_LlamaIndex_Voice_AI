# pip install "pipecat-ai[deepgram,cartesia,groq,silero,runner,webrtc]" llama-index-core llama-index-vector-stores-chroma llama-index-embeddings-fastembed chromadb python-dotenv
# .env: DEEPGRAM_API_KEY, GROQ_API_KEY, CARTESIA_API_KEY     Run: python bot.py   then open http://localhost:7860/client
import asyncio
import os 

import chromadb
from dotenv import load_dotenv
from llama_index.core import Settings, VectorStoreIndex
from llama_index.embeddings.fastembed import FastEmbedEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

from pipecat.audio.turn.smart_turn.local_smart_turn_v3 import LocalSmartTurnAnalyzerV3
from pipecat.audio.vad.silero import SileroVADAnalyzer

from pipecat.frames.frames import LLMRunFrame

from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker

from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)

from pipecat.runner.run import main
from pipecat.runner.utils import create_transport

from pipecat.services.cartesia.tts import CartesiaTTSService 
from pipecat.services.deepgram.stt import DeepgramSTTService
from pipecat.services.assemblyai.stt import AssemblyAISTTService
from pipecat.services.groq.llm import GroqLLMService

from pipecat.transports.base_transport import TransportParams
from pipecat.transports.daily.transport import DailyParams
from pipecat.turns.user_stop import TurnAnalyzerUserTurnStopStrategy
from pipecat.turns.user_turn_strategies import UserTurnStrategies
from pipecat.workers.runner import WorkerRunner
from pipecat.services.llm_service import FunctionCallParams
from pipecat_tail.observer import TailObserver


load_dotenv(override=True)

# --- Configuration ---
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "rag_collection"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"  # must match ingest.py
LLM_MODEL = "openai/gpt-oss-20b"
CARTESIA_VOICE_ID = os.getenv("CARTESIA_VOICE_ID", "6c6e47ac-862e-45ed-9c18-4b5882baa605")

SYSTEM_PROMPT = (
    "You are a friendly, upbeat customer support voice assistant for VoltCart Electronics. "
    "Speak naturally in plain sentences with no markdown or lists. "
    "Keep replies tight: use 1 sentence for a simple question, up to 2 sentences for a detailed question, "
    "and up to 3 sentences only if the user asks multiple questions at once. "
    "Always give the exact core answer first—such as the key number, rule, or decision—and never leave it out when shortening or adding helpful details. "
    "Greet warmly, and for any VoltCart policy, order, warranty, or troubleshooting question, "
    "call search_docs first and answer only from what it returns. If it isn't covered, say you aren't sure and offer human support."
)


# --- Retriever ---
def build_retriever():
    """Load the ChromaDB-backed LlamaIndex retriever once at startup."""
    Settings.embed_model = FastEmbedEmbedding(model_name=EMBED_MODEL)
    collection = chromadb.PersistentClient(path=CHROMA_PATH).get_collection(COLLECTION_NAME)
    index = VectorStoreIndex.from_vector_store(ChromaVectorStore(chroma_collection=collection))
    return index.as_retriever(similarity_top_k=3)


retriever = build_retriever()


# --- LLM Tools ---
async def search_docs(params: FunctionCallParams, query: str):
    """Search VoltCart Electronics return policies, warranty terms, shipping rules, and product troubleshooting guides."""
    results = await asyncio.to_thread(retriever.retrieve, query)
    text = "\n\n".join(r.get_content() for r in results)
    await params.result_callback(text)


# --- Bot Pipeline ---
async def run_bot(transport, runner_args):
    """Build and run the Pipecat voice pipeline for a connected client."""
    stt = AssemblyAISTTService(
        api_key=os.getenv("ASSEMBLYAI_API_KEY"),
        vad_force_turn_endpoint=False,  # Use AssemblyAI's built-in turn detection
        settings=AssemblyAISTTService.Settings(
            model="assemblyai-stt-3-7-realtime-agent",
            # Optional: Tune turn detection timing
            # min_turn_silence=80,  # Silence duration (ms) before a speculative end-of-turn check.
            # max_turn_silence=550,  # Maximum silence (ms) before forcing end-of-turn
        ),
    )
    # stt = DeepgramSTTService(
    #     api_key=os.getenv("DEEPGRAM_API_KEY"),
    #     settings=DeepgramSTTService.Settings(
    #         interim_results=True,   # faster interruption detection
    #         punctuate=True,         # better LLM comprehension
    #     ),
    # )
    tts = CartesiaTTSService(
        api_key=os.getenv("CARTESIA_API_KEY",""),
        settings=CartesiaTTSService.Settings(voice=CARTESIA_VOICE_ID),
    )
    llm = GroqLLMService(
        api_key=os.getenv("GROQ_API_KEY",""),
        settings=GroqLLMService.Settings(
            model=LLM_MODEL,
            system_instruction=SYSTEM_PROMPT,
            reasoning_effort=None  # faster replies for voice
        ),
    )

    context = LLMContext(tools=[search_docs])
    vad = SileroVADAnalyzer()
    turn = TurnAnalyzerUserTurnStopStrategy(turn_analyzer=LocalSmartTurnAnalyzerV3())
    user, assistant = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            vad_analyzer=vad,
            user_turn_strategies=UserTurnStrategies(stop=[turn]),
        ),
    )

    pipeline = Pipeline([
        transport.input(),
        stt,
        user,
        llm,
        tts,
        transport.output(),
        assistant,
    ])

    worker = PipelineWorker(
        pipeline,
        params=PipelineParams(enable_metrics=True, enable_usage_metrics=True),
        observers=[TailObserver()],
    )
    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)

    @worker.rtvi.event_handler("on_client_ready")
    async def on_client_ready(rtvi):
        context.add_message(
            {
                "role": "developer",
                "content": "Warmly welcome the customer to NovaCart support and ask how you can help today.",
            }
        )
        await worker.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        await runner.cancel()

    await runner.run()


async def bot(runner_args):
    """Entrypoint called by the Pipecat runner."""
    transport_params = {
        "daily": lambda: DailyParams(audio_in_enabled=True, audio_out_enabled=True),
        "webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True),
    }
    transport = await create_transport(runner_args, transport_params)
    await run_bot(transport, runner_args)


if __name__ == "__main__":
    main()


