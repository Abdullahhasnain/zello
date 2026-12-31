from unittest.mock import AsyncMock

import pytest

from app.modules.voice.provider import FallbackVoiceProvider, VoiceProviderError
from app.modules.voice.service import VoiceService


@pytest.mark.asyncio
async def test_local_stt_failure_uses_existing_provider() -> None:
    local = AsyncMock()
    local.transcribe.side_effect = VoiceProviderError("offline")
    existing = AsyncMock()
    existing.transcribe.return_value = "DEMO White Shirt"
    provider = FallbackVoiceProvider(local, existing)

    text = await provider.transcribe(b"audio", filename="turn.webm", content_type="audio/webm")

    assert text == "DEMO White Shirt"
    existing.transcribe.assert_awaited_once()


@pytest.mark.asyncio
async def test_kokoro_only_handles_english_and_falls_back_on_failure() -> None:
    local = AsyncMock()
    local.synthesize.side_effect = VoiceProviderError("offline")
    multilingual = AsyncMock()
    multilingual.synthesize.return_value = b"mp3"
    service = VoiceService(
        multilingual,
        tts_provider=multilingual,
        tts_by_language={"english": FallbackVoiceProvider(local, multilingual)},
        max_audio_bytes=5_000_000,
    )

    assert await service.synthesize("Hello", "english") == b"mp3"
    local.synthesize.assert_awaited_once()
    assert await service.synthesize("Assalam o Alaikum", "roman_urdu") == b"mp3"
    assert local.synthesize.await_count == 1
