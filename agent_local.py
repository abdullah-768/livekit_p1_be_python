"""
This is a FULLY LOCAL version using:
- Ollama for LLM (local)
- Whisper (local via faster-whisper)
- Piper for TTS (local)

NOTE: This requires additional setup:
1. Install Ollama: curl -fsSL https://ollama.com/install.sh | sh
2. Pull a model: ollama pull llama3.2:3b
3. Install additional Python packages:
   pip install faster-whisper piper-tts

For now, use agent.py which uses a hybrid approach with OpenAI.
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
)
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import silero
# from livekit.plugins import ollama  # Not yet available in Python SDK
# You would need to use OpenAI plugin with ollama-compatible endpoint

load_dotenv('.env.local')

logger = logging.getLogger("voice-agent")
logger.setLevel(logging.INFO)


def prewarm(proc: JobProcess):
    """Prewarm models to reduce latency on first use"""
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    """Main entry point for the voice agent"""

    # Connect to the room
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # Get participant when they join
    participant = await ctx.wait_for_participant()
    logger.info(f"Participant joined: {participant.identity}")

    # TODO: Configure with local models once plugins are available
    # For now, this is a placeholder showing the structure

    logger.error("Fully local agent not yet implemented. Use agent.py instead.")


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
        ),
    )
