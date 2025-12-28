# LiveKit Python Voice Agent

This is a Python-based LiveKit voice agent with support for local models.

## Current Setup (Hybrid - Recommended)

The `agent.py` file uses:
- ✅ **STT**: OpenAI Whisper (cloud) - ~$0.006/minute
- ✅ **LLM**: OpenAI GPT-4.1-mini (cloud) - minimal cost
- ✅ **TTS**: OpenAI TTS (cloud) - minimal cost
- ✅ **VAD**: Silero (local) - free

This is the **most reliable** setup and costs are minimal (a few cents per hour).

## Environment Setup

1. **Create/activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables in `.env.local`:**
   ```bash
   LIVEKIT_API_KEY="your-key"
   LIVEKIT_API_SECRET="your-secret"
   LIVEKIT_URL="ws://localhost:7880"
   OPENAI_API_KEY="sk-..."  # Required for Whisper STT
   ```

## Running the Agent

1. **Start LiveKit server** (in another terminal):
   ```bash
   livekit-server --config ../livekit.yaml --dev
   ```

2. **Run the agent:**
   ```bash
   source venv/bin/activate
   python agent.py dev
   ```

## Future: Fully Local Setup

To run fully locally, you would need:

1. **Install Ollama:**
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ollama serve
   ollama pull llama3.2:3b
   ```

2. **Install local STT/TTS:**
   ```bash
   pip install faster-whisper piper-tts
   ```

3. **Use `agent_local.py`** (when implemented)

### Limitations of Fully Local

The Python SDK currently has limited support for fully local models:
- No official Ollama plugin yet (can use OpenAI plugin with ollama-compatible endpoint)
- Faster-whisper requires custom implementation
- Piper TTS requires custom implementation

**Recommendation**: Use the hybrid approach in `agent.py` for now. Costs are minimal and reliability is high.

## Differences from Node.js Agent

| Feature | Node.js SDK | Python SDK |
|---------|-------------|------------|
| Local LLM (Ollama) | ✅ Official plugin | ⚠️ No official plugin |
| Local STT | ❌ Limited | ✅ faster-whisper |
| Local TTS | ❌ Limited | ✅ Piper, Coqui |
| Maturity | Newer | More mature |
| Local support | Limited | Better |

## Testing

Start the frontend app and connect to test the voice agent:
```bash
cd ../fe-app
pnpm run dev
```

Then open http://localhost:3000 in your browser.
