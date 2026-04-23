import base64
import json
import time
import uuid
import wave
from io import BytesIO

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from config import EXOTEL_SAMPLE_RATE
from orchestrator import process_audio

app = FastAPI()


@app.get("/health")
async def health_check():
    return {"status": "ok"}


def _extract_audio_chunk(message: dict) -> bytes:
    """
    Accept Exotel/telephony style JSON frames.
    Expected media payload is base64-encoded audio bytes.
    """
    event = message.get("event")
    if event != "media":
        return b""

    media = message.get("media", {})
    payload = media.get("payload")
    if not payload:
        return b""

    try:
        return base64.b64decode(payload)
    except Exception:
        return b""


def _wav_to_pcm16(wav_bytes: bytes) -> bytes:
    try:
        with wave.open(BytesIO(wav_bytes), "rb") as wf:
            if wf.getsampwidth() != 2 or wf.getnchannels() != 1:
                return b""
            return wf.readframes(wf.getnframes())
    except Exception:
        return b""


async def _send_exotel_media(
    websocket: WebSocket,
    stream_sid: str,
    audio_wav: bytes,
    sequence_number: int,
) -> int:
    pcm = _wav_to_pcm16(audio_wav)
    if not pcm:
        return sequence_number

    # Send ~100ms chunks to Exotel.
    chunk_size = int(EXOTEL_SAMPLE_RATE * 0.1 * 2)  # mono 16-bit
    chunk_index = 1
    timestamp_ms = 0
    for i in range(0, len(pcm), chunk_size):
        frame = pcm[i : i + chunk_size]
        if len(frame) < 320:
            continue

        sequence_number += 1
        message = {
            "event": "media",
            "sequence_number": sequence_number,
            "stream_sid": stream_sid,
            "media": {
                "chunk": chunk_index,
                "timestamp": str(timestamp_ms),
                "payload": base64.b64encode(frame).decode("ascii"),
            },
        }
        await websocket.send_text(json.dumps(message))
        chunk_index += 1
        timestamp_ms += 100

    return sequence_number


@app.websocket("/media-stream")
async def media_stream(websocket: WebSocket):
    await websocket.accept()

    call_id = str(uuid.uuid4())
    audio_buffer = bytearray()
    min_buffer_bytes = 6400
    max_wait_seconds = 0.45
    last_processed_at = time.monotonic()
    stream_sid = ""
    sequence_number = 0
    print("Call started:", call_id)

    try:
        while True:
            message = await websocket.receive()
            audio_bytes = b""
            is_exotel_event = False

            # Raw binary streaming client.
            if "bytes" in message and message["bytes"] is not None:
                audio_bytes = message["bytes"]

            # Exotel/telephony JSON streaming client.
            elif "text" in message and message["text"] is not None:
                try:
                    payload = json.loads(message["text"])
                    is_exotel_event = True
                    event = payload.get("event")
                    if event == "start":
                        stream_sid = payload.get("stream_sid", "") or payload.get(
                            "start", {}
                        ).get("stream_sid", "")
                        continue
                    if event == "stop":
                        break
                    audio_bytes = _extract_audio_chunk(payload)
                except json.JSONDecodeError:
                    audio_bytes = b""

            if not audio_bytes:
                continue

            audio_buffer.extend(audio_bytes)
            now = time.monotonic()
            should_process = (
                len(audio_buffer) >= min_buffer_bytes
                or (now - last_processed_at) >= max_wait_seconds
            )
            if not should_process:
                continue

            response_audio = await process_audio(bytes(audio_buffer), call_id)
            audio_buffer.clear()
            last_processed_at = now
            if not response_audio:
                continue

            if is_exotel_event and stream_sid:
                sequence_number = await _send_exotel_media(
                    websocket, stream_sid, response_audio, sequence_number
                )
            else:
                await websocket.send_bytes(response_audio)

    except WebSocketDisconnect:
        print("Call disconnected:", call_id)
    except Exception as e:
        print("Call ended:", e)