import asyncio
import logging
from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
    llm,
)
from livekit.agents.voice_assistant import VoiceAssistant
from livekit.plugins import deepgram, openai, silero

# Load environment variables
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

    # Configure the voice assistant with HYBRID approach:
    # - Using OpenAI for STT (Whisper) - requires OPENAI_API_KEY
    # - Using OpenAI for LLM for now - you can swap to local Ollama later
    # - Using OpenAI for TTS for now - you can swap to local later

    assistant = VoiceAssistant(
        vad=ctx.proc.userdata["vad"],
        stt=openai.STT(
            model="whisper-1",  # Cloud-based STT, most reliable option
        ),
        llm=openai.LLM(
            model="gpt-4.1-mini",  # You can swap this for local Ollama
        ),
        tts=openai.TTS(
            voice="alloy",  # OpenAI TTS voice
        ),
        chat_ctx=llm.ChatContext().append(
            role="system",
            text=(
                "You are a helpful voice AI assistant. "
                "The user is interacting with you via voice. "
                "Keep your responses concise and conversational. "
                "Do not use complex formatting, emojis, or symbols in your responses."
            ),
        ),
    )

    # Start the assistant
    assistant.start(ctx.room, participant)

    # Keep the agent running
    await asyncio.sleep(float('inf'))


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
        ),
    )
