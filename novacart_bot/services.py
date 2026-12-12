import os

from pipecat.services.assemblyai.stt import AssemblyAISTTService  # noqa: F401
from pipecat.services.cartesia.tts import CartesiaTTSService
from pipecat.services.deepgram.flux.stt import DeepgramFluxSTTService
from pipecat.services.gradium.tts import GradiumTTSService  # noqa: F401
from pipecat.services.groq.llm import GroqLLMService

from novacart_bot.config import (
    CARTESIA_MODEL,
    CARTESIA_VOICE_ID,
    GRADIUM_MODEL,  # noqa: F401
    GRADIUM_VOICE_ID,  # noqa: F401
    LLM_MODEL,
    STT_MODEL,
    SYSTEM_PROMPT,
)


def create_stt():
    return DeepgramFluxSTTService(
        api_key=os.getenv("DEEPGRAM_API_KEY", ""),
        settings=DeepgramFluxSTTService.Settings(
            model=STT_MODEL,
            keyterm=[
                "NovaCart", "DOA", "Dead on Arrival", "Tier 2", "Tier 3",
                "NovaWash", "NovaPhone", "NovaView", "NovaCare", "NovaCoins",
                "UPI", "BNPL", "EMI", "COD", "RTO", "GSTIN",
            ],
        ),
    )
    # return AssemblyAISTTService(
    #     api_key=os.getenv("ASSEMBLYAI_API_KEY"),
    #     vad_force_turn_endpoint=False,
    #     settings=AssemblyAISTTService.Settings(
    #         model="assemblyai-stt-3-7-realtime-agent",
    #         min_turn_silence=100,
    #         max_turn_silence=400,
    #         keyterms_prompt=[
    #             "NovaCart", "DOA", "Dead on Arrival", "Tier 2", "Tier 3",
    #             "NovaWash", "NovaPhone", "NovaView", "NovaCare", "NovaCoins",
    #             "UPI", "BNPL", "EMI", "COD", "RTO", "GSTIN",
    #         ],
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
        settings=CartesiaTTSService.Settings(
            model=CARTESIA_MODEL,
            voice=CARTESIA_VOICE_ID,
        ),
    )
    # return GradiumTTSService(
    #     api_key=os.getenv("GRADIUM_API_KEY", ""),
    #     settings=GradiumTTSService.Settings(
    #         model=GRADIUM_MODEL,
    #         voice=GRADIUM_VOICE_ID,
    #         language="en",
    #     ),
    # )
