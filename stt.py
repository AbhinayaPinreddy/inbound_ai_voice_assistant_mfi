import asyncio
import tempfile
import wave

from openai import OpenAI
from config import EXOTEL_SAMPLE_RATE, OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)


def _pcm_to_wav_file(audio_bytes: bytes, wav_path: str) -> None:
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit PCM
        wf.setframerate(EXOTEL_SAMPLE_RATE)
        wf.writeframes(audio_bytes)


async def speech_to_text(audio_bytes: bytes) -> str:
    if not audio_bytes:
        return ""

    with tempfile.NamedTemporaryFile(delete=True, suffix=".wav") as tmp:
        _pcm_to_wav_file(audio_bytes, tmp.name)

        with open(tmp.name, "rb") as f:
            try:
                transcript = await asyncio.to_thread(
                    client.audio.transcriptions.create,
                    model="gpt-4o-mini-transcribe",
                    file=f,
                )
            except Exception:
                return ""

    return (transcript.text or "").strip()