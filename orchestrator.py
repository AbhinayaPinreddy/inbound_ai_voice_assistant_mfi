from intent import detect_intent
from llm import generate_response
from memory import get_session
from rag import fetch_data
from stt import speech_to_text
from tts import text_to_speech


async def process_audio(audio_bytes: bytes, call_id: str):
    if not audio_bytes:
        return b""

    # 1. STT
    user_text = (await speech_to_text(audio_bytes)).strip()
    if not user_text:
        return b""
    print("User:", user_text)

    # 2. Session and duplicate suppression.
    session = get_session(call_id)
    if user_text.lower() == session.get("last_user_text", "").lower():
        return b""
    session["last_user_text"] = user_text
    session["history"].append(user_text)

    # 3. Intent
    intent = detect_intent(user_text)

    # 4. RAG
    data = fetch_data(intent, user_text, session)

    # 5. Combine prompt.
    prompt = f"""
You are an inbound assistant for a microfinance institution.
User asked: {user_text}
Detected intent: {intent}
Relevant info: {data}
Conversation history: {session["history"][-6:]}
Rules:
- Speak in Indian English, short and clear.
- Keep response under 2 sentences for lower voice latency.
- If account-specific detail is missing, ask for loan ID once.
    """

    # 6. LLM with simple cache for repeated questions.
    cache_key = user_text.lower().strip()
    response_text = session["response_cache"].get(cache_key)
    if not response_text:
        response_text = await generate_response(prompt)
        session["response_cache"][cache_key] = response_text

    print("Bot:", response_text)

    # 7. Save history
    session["history"].append(response_text)

    # 8. TTS
    audio_output = await text_to_speech(response_text)

    return audio_output