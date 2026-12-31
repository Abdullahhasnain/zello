"""Private local speech service: Faster Whisper + Silero VAD + Kokoro ONNX."""

import asyncio
from io import BytesIO
import os
from pathlib import Path
import subprocess
import tempfile
import wave

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

MODEL_DIR = Path(os.getenv("LOCAL_VOICE_MODEL_DIR", "/models"))
KOKORO_MODEL = MODEL_DIR / "kokoro-v1.0.int8.onnx"
KOKORO_VOICES = MODEL_DIR / "voices-v1.0.bin"
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
SERVICE_TOKEN = os.getenv("VOICE_SERVICE_TOKEN", "")
MAX_AUDIO_BYTES = 5_000_000

app = FastAPI(title="Zello private local voice", docs_url=None, redoc_url=None)
_whisper = None
_kokoro = None


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    language: str = "english"


def _authorized(request: Request) -> None:
    if not SERVICE_TOKEN or request.headers.get("x-voice-service-token") != SERVICE_TOKEN:
        raise HTTPException(status_code=401, detail="Voice service authentication required")


def _load_whisper():
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel

        _whisper = WhisperModel(
            WHISPER_MODEL, device=WHISPER_DEVICE, compute_type=WHISPER_COMPUTE_TYPE,
            download_root=str(MODEL_DIR / "whisper"),
        )
    return _whisper


def _load_kokoro():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro

        if not KOKORO_MODEL.is_file() or not KOKORO_VOICES.is_file():
            raise RuntimeError("Kokoro model files are missing; run the model download script")
        _kokoro = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
    return _kokoro


@app.on_event("startup")
async def preload_models() -> None:
    if os.getenv("LOCAL_VOICE_PRELOAD", "true").lower() == "true":
        await asyncio.to_thread(_load_whisper)
        await asyncio.to_thread(_load_kokoro)


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok" if _whisper is not None and _kokoro is not None else "loading",
        "whisper_loaded": _whisper is not None,
        "kokoro_loaded": _kokoro is not None,
    }


def _transcribe(audio: bytes, suffix: str) -> str:
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(audio)
        path = Path(tmp.name)
    try:
        segments, _ = _load_whisper().transcribe(
            str(path), beam_size=1, vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 400},
            initial_prompt="Pakistani shopping conversation; preserve product names and rupee prices.",
        )
        return " ".join(segment.text.strip() for segment in segments).strip()
    finally:
        path.unlink(missing_ok=True)


@app.post("/transcribe")
async def transcribe(request: Request) -> dict[str, str]:
    _authorized(request)
    content_type = request.headers.get("content-type", "").split(";", 1)[0]
    suffix = {
        "audio/webm": ".webm", "audio/ogg": ".ogg", "audio/mp4": ".mp4",
        "audio/mpeg": ".mp3", "audio/wav": ".wav", "audio/x-wav": ".wav",
        "audio/flac": ".flac",
    }.get(content_type)
    if suffix is None:
        raise HTTPException(status_code=415, detail="Unsupported audio type")
    audio = await request.body()
    if not audio or len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Invalid audio size")
    try:
        text = await asyncio.to_thread(_transcribe, audio, suffix)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Transcription unavailable") from exc
    if not text:
        raise HTTPException(status_code=422, detail="No speech detected")
    return {"text": text}


def _synthesize(text: str) -> bytes:
    import imageio_ffmpeg
    import numpy as np

    samples, sample_rate = _load_kokoro().create(
        text, voice=os.getenv("KOKORO_VOICE", "af_heart"), speed=1.0, lang="en-us",
    )
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
    buffer = BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm)
    result = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-f", "wav", "-i", "pipe:0",
         "-f", "mp3", "pipe:1"],
        input=buffer.getvalue(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        check=True, timeout=30,
    )
    return result.stdout


@app.post("/synthesize")
async def synthesize(payload: SpeechRequest, request: Request) -> Response:
    _authorized(request)
    if payload.language != "english":
        raise HTTPException(status_code=422, detail="Kokoro English voice only")
    try:
        audio = await asyncio.to_thread(_synthesize, payload.text)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Speech synthesis unavailable") from exc
    if not audio:
        raise HTTPException(status_code=503, detail="Empty speech audio")
    return Response(audio, media_type="audio/mpeg")
