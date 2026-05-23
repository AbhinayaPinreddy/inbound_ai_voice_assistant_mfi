# Inbound Calling System for MFIs (AI Voice Agent)

This project is a FastAPI-based voice bot backend for inbound calls.
It receives real-time call audio over WebSocket (Exotel AgentStream), runs STT + LLM + RAG logic, and sends synthesized voice back to the caller.

---

## What This Project Does

- Accepts inbound telephony audio stream at `ws://.../media-stream`
- Converts caller speech to text (STT)
- Understands intent (EMI, loan balance, extension, general)
- Uses RAG/session state for better, grounded responses
- Generates a short voice reply (TTS)
- Streams bot audio response back to caller

---

## Current Stack

- **Backend:** FastAPI + Uvicorn
- **Transport:** WebSocket
- **STT:** OpenAI (`gpt-4o-mini-transcribe`)
- **LLM:** OpenAI (`gpt-4o-mini`)
- **TTS:** OpenAI (`gpt-4o-mini-tts`)
- **Telephony:** Exotel AgentStream (bidirectional Voicebot mode)

---

## Project Structure

- `main.py` - FastAPI app, WebSocket endpoint, Exotel event handling
- `orchestrator.py` - End-to-end call pipeline orchestration
- `stt.py` - Speech-to-text logic
- `llm.py` - Response generation logic
- `tts.py` - Text-to-speech logic
- `intent.py` - Intent classification
- `rag.py` - Data retrieval / grounding logic
- `memory.py` - Per-call session state
- `config.py` - Environment configuration
- `requirements.txt` - Python dependencies

---

## Prerequisites

- Python 3.10+ (recommended)
- Exotel account with AgentStream/Voicebot support
- OpenAI API key
- `ngrok` (for local testing with Exotel)

---

## 1) Setup

From PowerShell:

```powershell
cd "C:\Users\hp\Desktop\superteams.ai\Inbound Calling Systems"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

---

## 2) Configure Environment

Create/update `.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
EXOTEL_SAMPLE_RATE=8000
```

Notes:
- Keep `EXOTEL_SAMPLE_RATE=8000` unless you also change Exotel applet sample rate.
- Never commit `.env` or real API keys to git.

---

## 3) Run the Server

```powershell
cd "C:\Users\hp\Desktop\superteams.ai\Inbound Calling Systems"
.\venv\Scripts\Activate.ps1
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Health check:
- Open: `http://localhost:8000/health`
- Expected response: `{"status":"ok"}`

---

## 4) Expose Local Server (for Exotel Testing)

Run in a second terminal:

```powershell
ngrok http 8000
```

Copy your public HTTPS URL from ngrok, for example:
- `https://abcd-1234.ngrok-free.app`

Your Exotel WebSocket URL becomes:
- `wss://abcd-1234.ngrok-free.app/media-stream`

---

## 5) Configure Exotel Inbound Flow

In Exotel dashboard:

1. Open your inbound call flow.
2. Use **Voicebot Applet / AgentStream (Bidirectional)**.
3. Set bot URL to:
   - `wss://<your-public-domain>/media-stream`
4. Set sample rate to `8000`.
5. Save and publish.
6. Attach flow to your Exotel number.

Now call your Exotel number from a phone.

---

## 6) Expected Runtime Flow

1. Exotel sends `start` event.
2. Exotel sends caller `media` chunks (base64 PCM).
3. Server buffers chunks, transcribes speech.
4. LLM generates a short response using intent + RAG + session state.
5. TTS generates bot voice.
6. Server sends Exotel `media` events back with base64 PCM audio.
7. Caller hears bot response.

---

## Troubleshooting

### No bot response on call

- Verify uvicorn is running without errors.
- Verify ngrok is running and URL is correct in Exotel.
- Confirm Exotel URL is `wss://.../media-stream` (not `http://`).
- Confirm `.env` has a valid `OPENAI_API_KEY`.
- Confirm sample rate matches (`8000` in both Exotel and `.env`).

### Server starts but call disconnects

- Check terminal logs for JSON event errors.
- Ensure firewall/network allows stable WebSocket connection.
- Ensure Exotel flow is published after URL change.
## Collaboration

This project was created in collaboration with [Superteams.ai](https://superteams.ai).

The collaboration involved contributing technical content, sharing insights, and building projects/blogs focused on learning, innovation, and community engagement in the tech ecosystem.

