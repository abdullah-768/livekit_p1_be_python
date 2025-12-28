# Running the Fully Local Voice Agent

## ✅ What You Have

A **100% local voice AI agent** with NO cloud dependencies or API keys needed:

- **STT**: faster-whisper (runs on your CPU/GPU)
- **LLM**: Ollama with llama3.2:3b (2GB model)
- **TTS**: Microsoft Edge TTS (free, local)
- **VAD**: Silero (local voice activity detection)

**Zero cost. Zero data leaving your machine.**

---

## 🚀 How to Run

### Terminal 1: Start Ollama Service

```bash
ollama serve
```

Keep this running in the background.

### Terminal 2: Start LiveKit Server

```bash
cd /home/abdullah/work/livekit_poc
livekit-server --config livekit.yaml --dev
```

### Terminal 3: Start the Local Agent

```bash
cd /home/abdullah/work/livekit_poc/be-app-python
source venv/bin/activate
python agent_fully_local.py dev
```

You should see:
```
Starting Fully Local LiveKit Voice Agent...
============================================================
Configuration:
  STT: faster-whisper (local)
  LLM: Ollama llama3.2:3b (local)
  TTS: edge-tts (local)
  VAD: Silero (local)
============================================================
```

### Terminal 4: Start Frontend

```bash
cd /home/abdullah/work/livekit_poc/fe-app
pnpm run dev
```

### Open Browser

Go to http://localhost:3000 and start talking!

---

## 🔧 Customization

### Change STT Model (Speed vs Accuracy)

In `agent_fully_local.py` line 63-67:

```python
stt=FasterWhisperSTT(
    model_size="base",  # Options: tiny, base, small, medium, large
    device="cpu",       # Use "cuda" if you have NVIDIA GPU
    language="en",
),
```

- **tiny**: Fastest, least accurate (~40MB)
- **base**: Good balance (~150MB) **← Recommended**
- **small**: Better accuracy (~500MB)
- **medium**: Very accurate (~1.5GB)
- **large**: Best accuracy (~3GB)

### Change LLM Model

In `agent_fully_local.py` line 71-75:

```python
llm=openai.LLM(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    model="llama3.2:3b",  # Change this
),
```

First download a different model:
```bash
ollama pull llama3.2:1b     # Faster, less capable (1.3GB)
ollama pull llama3.1:8b     # Smarter, slower (4.7GB)
ollama pull mistral:7b      # Alternative LLM (4.1GB)
```

Then update the `model=` parameter.

### Change TTS Voice

In `agent_fully_local.py` line 78-84:

```python
tts=EdgeTTS(
    voice="en-US-AriaNeural",  # Change this
),
```

Available voices:
- `en-US-AriaNeural` - Female (US)
- `en-US-GuyNeural` - Male (US)
- `en-GB-SoniaNeural` - Female (British)
- `en-AU-NatashaNeural` - Female (Australian)

See all voices: `edge-tts --list-voices | grep "en-"`

### Modify System Prompt

In `agent_fully_local.py` line 87-97, change the instructions to customize behavior.

---

## 📊 Performance Tips

1. **GPU Acceleration** (if you have NVIDIA GPU):
   ```python
   stt=FasterWhisperSTT(
       model_size="small",  # Can use larger models
       device="cuda",       # Use GPU!
       language="en",
   ),
   ```

2. **Reduce Latency**:
   - Use `tiny` or `base` Whisper model
   - Use `llama3.2:1b` for faster LLM responses

3. **Better Quality**:
   - Use `small` or `medium` Whisper model
   - Use `llama3.1:8b` for smarter responses

---

## 🐛 Troubleshooting

### "Ollama not found"
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve
```

### "Model not found"
```bash
ollama pull llama3.2:3b
ollama list  # Verify it's downloaded
```

### "faster-whisper not installed"
```bash
source venv/bin/activate
pip install faster-whisper edge-tts soundfile
```

### "Agent not connecting"
Make sure all 3 services are running:
1. ✅ Ollama (`ollama serve`)
2. ✅ LiveKit server (`livekit-server --config livekit.yaml --dev`)
3. ✅ Python agent (`python agent_fully_local.py dev`)

---

## 💰 Comparison: Local vs Cloud

| Aspect | Fully Local | Cloud (OpenAI, etc.) |
|--------|-------------|----------------------|
| **Cost** | $0 | ~$0.10/hour |
| **Privacy** | 100% private | Data sent to cloud |
| **Internet** | Not required | Required |
| **Latency** | Depends on hardware | Usually faster |
| **Quality** | Good | Excellent |
| **Setup** | More complex | Just API keys |

---

**You're now running a fully private, fully local voice AI agent! 🎉**
