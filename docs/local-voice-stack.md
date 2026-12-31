# Local free voice stack on Windows

This optional stack keeps the browser connected only to the Zello API. The
private model service runs behind the API on the Docker network. Nothing in
this file configures Vercel to call a private PC.

## Models and language behavior

| Job | Model | Where it runs |
| --- | --- | --- |
| Listen | Faster Whisper `base` (CPU int8 by default) | Private local voice service |
| Speech boundaries | Silero VAD through Faster Whisper; optional browser Silero for quicker turn ends | Private service / browser |
| Sales conversation | `qwen3:4b` through Ollama | Windows host, called only by API |
| Speak English | Kokoro ONNX int8 | Private local voice service |
| Speak Urdu or Roman Urdu | Existing multilingual Edge voice | API fallback |

Kokoro's [published voices](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)
do not include Urdu. English Kokoro speech is selected only for English
replies; the existing voice path stays available for Urdu and Roman Urdu.

## Setup

1. Install Docker Desktop and Ollama for Windows. Run `ollama pull qwen3:4b`.
2. From the repository root, run:

   ```powershell
   .\infra\scripts\download-local-voice-models.ps1
   ```

   This downloads the quantized Kokoro model and voices into
   `services/local_voice/models`, which Git ignores. Faster Whisper downloads
   its model into the same directory on first service startup.
3. Set a shared private token in the root `.env`:

   ```powershell
   $token = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
   Add-Content .env "LOCAL_VOICE_TOKEN=$token"
   ```

   If that variable already exists, replace its value instead of adding a
   duplicate. Keep `.env` out of Git.
4. Start the stack from the repository root:

   ```powershell
   docker compose -f docker-compose.yml -f docker-compose.ollama.yml -f docker-compose.local-voice.yml up --build
   ```

5. Set `ZELLO_VAD_MODE=silero` in `apps/dashboard/.env` and start the dashboard
   with `pnpm --filter @zello-ai/dashboard dev` if it is not already running.
   Open `http://localhost:3000/store/zello-voice-demo`. Browser Silero is
   optional; if its ONNX/WASM files cannot load, the existing RMS detector
   continues to work. The first browser Silero load may take longer.

The private voice container has no published port. The API calls it using
`LOCAL_VOICE_BASE_URL=http://local_voice:8002` and the shared token. The
browser continues using the existing `/api/v1/voice/*` endpoints. To return
to the existing voice setup, omit `docker-compose.local-voice.yml` and set
`ZELLO_VAD_MODE=rms`.

## Limits

- The models need CPU and memory on the machine running them. First startup
  downloads Faster Whisper and loads both speech models, so it is slower.
- Silero in the browser improves speech boundary detection after its model
  loads; it cannot make an unreachable model server respond.
- This local setup does not make the public Vercel demo use these models.
  A separate always-on model host with private network access is required
  for that. Do not expose Ollama or the voice service directly to browsers.
