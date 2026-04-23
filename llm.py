import asyncio

from openai import OpenAI
from config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

async def generate_response(prompt: str) -> str:
    try:
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model="gpt-4o-mini",
            temperature=0.2,
            max_tokens=120,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a helpful MFI inbound voice assistant for Indian borrowers. "
                        "Use simple Indian English, avoid long explanations, and ask at most one "
                        "clarifying question when required."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content
        return content or "I can help you with your loan and EMI questions."
    except Exception:
        return "I am facing a temporary issue. Please try again in a moment."