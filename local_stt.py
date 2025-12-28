"""Custom STT using faster-whisper (fully local)"""

import asyncio
from typing import Optional
from faster_whisper import WhisperModel
from livekit.agents import stt
import numpy as np


class FasterWhisperSTT(stt.STT):
    """Local STT using faster-whisper"""

    def __init__(
        self,
        *,
        model_size: str = "base",  # tiny, base, small, medium, large
        device: str = "cpu",  # or "cuda" for GPU
        compute_type: str = "int8",  # int8, float16, float32
        language: str = "en",
    ):
        # Define capabilities for this STT
        super().__init__(
            capabilities=stt.STTCapabilities(
                streaming=False,  # faster-whisper doesn't support streaming
                interim_results=False,
            )
        )
        self._model_size = model_size
        self._device = device
        self._compute_type = compute_type
        self._language = language
        self._model: Optional[WhisperModel] = None

    async def recognize(self, *, buffer: bytes, language: Optional[str] = None) -> stt.SpeechEvent:
        """Recognize speech from audio buffer"""

        # Lazy load model
        if self._model is None:
            print(f"Loading faster-whisper model: {self._model_size}")
            self._model = WhisperModel(
                self._model_size,
                device=self._device,
                compute_type=self._compute_type,
            )
            print(f"Model loaded successfully")

        # Convert audio buffer to numpy array
        audio_data = np.frombuffer(buffer, dtype=np.int16).astype(np.float32) / 32768.0

        # Run transcription in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        segments, info = await loop.run_in_executor(
            None,
            lambda: self._model.transcribe(
                audio_data,
                language=language or self._language,
                beam_size=5,
                vad_filter=True,
            ),
        )

        # Combine all segments
        text = " ".join([segment.text for segment in segments]).strip()

        return stt.SpeechEvent(
            type=stt.SpeechEventType.FINAL_TRANSCRIPT,
            alternatives=[
                stt.SpeechData(
                    text=text,
                    language=info.language,
                )
            ],
        )
