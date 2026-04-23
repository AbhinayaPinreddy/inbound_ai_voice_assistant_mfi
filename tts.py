import asyncio

from openai import OpenAI
from config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

async def text_to_speech(text: str) -> bytes:
    if not text:
        return b""
    try:
        response = await asyncio.to_thread(
            client.audio.speech.create,
            model="gpt-4o-mini-tts",
            voice="alloy",
            input=text,
            instructions=(
                "Speak in clear Indian English accent. "
                "Tone should be warm, professional, and natural for Indian callers."
            ),
            response_format="wav",
            speed=1.08,
        )
        return response.content
    except Exception:
        return b""