"""
Fully Local LiveKit Voice Agent

Uses:
- Ollama (llama3.2:3b) for LLM
- faster-whisper for STT (local)
- edge-tts for TTS (local, free Microsoft Edge TTS)
- Silero for VAD (local)

All processing happens locally - NO API KEYS NEEDED!
"""

import asyncio
import logging
from dotenv import load_dotenv
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
    llm,
    voice,
)
from livekit.plugins import silero, openai

# Import our custom local STT and TTS
from local_stt import FasterWhisperSTT
from local_tts import EdgeTTS

# Load environment variables
load_dotenv('.env.local')

logger = logging.getLogger("voice-agent-local")
logger.setLevel(logging.INFO)


def prewarm(proc: JobProcess):
    """Prewarm models to reduce latency on first use"""
    logger.info("Loading VAD model...")
    proc.userdata["vad"] = silero.VAD.load()
    logger.info("VAD model loaded")


async def entrypoint(ctx: JobContext):
    """Main entry point for the fully local voice agent"""

    logger.info("Connecting to room...")
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # Configure the voice agent with FULLY LOCAL models
    logger.info("Configuring fully local voice assistant...")

    # Create the agent
    assistant = voice.Agent(
        instructions=(
            "You are a helpful voice AI assistant running completely locally on the user's machine. "
            "No data leaves their computer. "
            "The user is interacting with you via voice. "
            "Keep your responses concise, natural, and conversational. "
            "Respond in 1-3 short sentences. "
            "Do not use complex formatting, emojis, asterisks, or special symbols."
        ),

        # VAD: Silero (local, already loaded)
        vad=ctx.proc.userdata["vad"],

        # STT: faster-whisper (fully local, no API key)
        stt=FasterWhisperSTT(
            model_size="base",  # tiny < base < small < medium < large
                                # base is good balance of speed/accuracy
            device="cpu",       # Change to "cuda" if you have GPU
            language="en",
        ),

        # LLM: Ollama (fully local)
        llm=openai.LLM(
            base_url="http://localhost:11434/v1",  # Ollama's OpenAI-compatible API
            api_key="ollama",  # Dummy key (not used for local Ollama)
            model="llama3.2:3b",  # The model we downloaded
        ),

        # TTS: edge-tts (fully local, free Microsoft Edge TTS)
        tts=EdgeTTS(
            voice="en-US-AriaNeural",  # Female voice
            # Other options:
            # "en-US-GuyNeural" - Male
            # "en-GB-SoniaNeural" - British Female
            # "en-AU-NatashaNeural" - Australian Female
        ),
    )

    logger.info("Starting voice assistant session...")

    # Create and start the agent session
    session = voice.AgentSession(agent=assistant)
    session.start(ctx.room)

    logger.info("Voice assistant ready!")

    # Keep the agent running
    await asyncio.sleep(float('inf'))


if __name__ == "__main__":
    logger.info("Starting Fully Local LiveKit Voice Agent...")
    logger.info("=" * 60)
    logger.info("Configuration:")
    logger.info("  STT: faster-whisper (local)")
    logger.info("  LLM: Ollama llama3.2:3b (local)")
    logger.info("  TTS: edge-tts (local)")
    logger.info("  VAD: Silero (local)")
    logger.info("=" * 60)

    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
        ),
    )
