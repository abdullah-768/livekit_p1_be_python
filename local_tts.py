"""Custom TTS using edge-tts (fully local, Microsoft Edge TTS)"""

import asyncio
import tempfile
import os
import edge_tts
from livekit.agents import tts
from livekit import rtc
import soundfile as sf


class EdgeTTS(tts.TTS):
    """Local TTS using Microsoft Edge TTS (free, no API key needed)"""

    def __init__(
        self,
        *,
        voice: str = "en-US-AriaNeural",  # Female voice
    ):
        super().__init__(
            capabilities=tts.TTSCapabilities(
                streaming=False,  # edge-tts doesn't support streaming
            )
        )
        self._voice = voice

    def synthesize(self, text: str) -> "ChunkedStream":
        """Synthesize speech from text"""
        return ChunkedStream(text, self._voice)


class ChunkedStream(tts.ChunkedStream):
    """Stream audio chunks from edge-tts"""

    def __init__(self, text: str, voice: str):
        super().__init__()
        self._text = text
        self._voice = voice

    async def _run(self):
        """Generate audio chunks"""
        # Create temporary file for audio
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
            tmp_path = tmp_file.name

        try:
            # Generate speech using edge-tts
            communicate = edge_tts.Communicate(self._text, self._voice)
            await communicate.save(tmp_path)

            # Read the audio file
            audio_data, sample_rate = sf.read(tmp_path, dtype="int16")

            # Convert to AudioFrame
            # Create frames of ~20ms each
            samples_per_frame = int(sample_rate * 0.02)  # 20ms of audio
            num_frames = len(audio_data) // samples_per_frame

            for i in range(num_frames):
                start = i * samples_per_frame
                end = start + samples_per_frame
                frame_data = audio_data[start:end]

                # Convert to bytes
                frame_bytes = frame_data.tobytes()

                # Create AudioFrame
                frame = rtc.AudioFrame(
                    data=frame_bytes,
                    sample_rate=sample_rate,
                    num_channels=1,
                    samples_per_channel=len(frame_data),
                )

                # Queue the frame
                self._event_ch.send_nowait(
                    tts.SynthesizedAudio(
                        request_id="",
                        frame=frame,
                    )
                )

        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
