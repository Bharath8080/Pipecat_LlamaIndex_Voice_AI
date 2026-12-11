import os

from pipecat.services.assemblyai.stt import AssemblyAISTTService
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.deepgram.stt import DeepgramSTTService  # noqa: F401
from pipecat.services.groq.llm import GroqLLMService

from novacart_bot.config import CARTESIA_VOICE_ID, LLM_MODEL, STT_MODEL, SYSTEM_PROMPT


def create_stt():
    return AssemblyAISTTService(
        api_key=os.getenv("ASSEMBLYAI_API_KEY"),
        vad_force_turn_endpoint=False,  # Use AssemblyAI's built-in turn detection
        settings=AssemblyAISTTService.Settings(
            model=STT_MODEL,
            min_turn_silence=100,
            max_turn_silence=550,
            keyterms_prompt=[
                "NovaCart", "DOA", "Dead on Arrival", "Tier 2", "Tier 3",
                "NovaWash", "NovaPhone", "NovaView", "NovaCare", "NovaCoins",
                "UPI", "BNPL", "EMI", "COD", "RTO", "GSTIN",
            ],
        ),
    )
    # return DeepgramSTTService(
    #     api_key=os.getenv("DEEPGRAM_API_KEY"),
    #     settings=DeepgramSTTService.Settings(
    #         interim_results=True,
    #         punctuate=True,
    #     ),
    # )


def create_llm():
    return GroqLLMService(
        api_key=os.getenv("GROQ_API_KEY", ""),
        settings=GroqLLMService.Settings(
            model=LLM_MODEL,
            system_instruction=SYSTEM_PROMPT,
            reasoning_effort="low",
        ),
    )


def create_tts():
    return CartesiaTTSService(
        api_key=os.getenv("CARTESIA_API_KEY", ""),
        settings=CartesiaTTSService.Settings(voice=CARTESIA_VOICE_ID),
    )
