# Run Zello with Qwen3 4B on Windows

Install [Ollama for Windows](https://ollama.com/download/windows), run the installer,
and open Ollama. In a new PowerShell window run:

```powershell
ollama pull qwen3:4b
ollama list
ollama run qwen3:4b "Say hello briefly."
Invoke-RestMethod http://localhost:11434/api/tags
```

If the service isn't running, start it with `ollama serve` in another terminal.
The first model load may take longer than later requests.

## Project setup

Use Docker Desktop with Linux containers, Node 20+ and pnpm 9. From the repo root,
follow [first-time setup](development.md#first-time-setup) for missing environment
files only. Keep existing credentials. Set valid dashboard Clerk credentials and
matching API issuer/JWKS values. The admin uses its own Clerk account.

For native Python development, set these in `services/api/.env`:

```dotenv
AI_PROVIDER=ollama
AI_ASSISTANT_ENABLED=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3:4b
OLLAMA_THINK=false
AI_REQUEST_TIMEOUT_SECONDS=60
AI_PLAN_TIMEOUT_SECONDS=10
```

The URL and model above are the native defaults. Replace older
`OLLAMA_CHAT_MODEL` entries with `OLLAMA_MODEL`. The legacy name remains supported.
Keep other required API settings, including OPENAI_API_KEY. A placeholder is enough
for local chat. Semantic search still uses OpenAI with this provider and can send
search queries there with a valid key. Chat falls back to local catalog keyword
search on embedding errors. Speech and indexing have separate dependencies.

## Docker Desktop with native Next.js

Set the same API values as above. The last Compose file selects Ollama and
overrides localhost with host.docker.internal inside the API container. To use
another server, set OLLAMA_BASE_URL in PowerShell before running Compose.
Never put it in NEXT_PUBLIC variables. Keep Ollama private.

```powershell
docker compose -f docker-compose.yml -f docker-compose.dev.yml -f docker-compose.ollama.yml up -d --build api
docker compose exec -T api python -c "import os,httpx; print(httpx.get(os.environ['OLLAMA_BASE_URL']+'/api/tags').json())"
Invoke-RestMethod http://localhost:8000/health
pnpm install --frozen-lockfile
pnpm --filter=@zello-ai/dashboard dev
```

If the host check succeeds but the container cannot connect, check Docker Desktop
host connectivity or use the [native backend](development.md#running-natively).
Avoid exposing port 11434 publicly. API health checks Postgres and Redis only.
Rerun Compose after changing environment settings. To switch back, restore the
previous AI_PROVIDER in services/api/.env and rerun without the Ollama overlay.

At http://localhost:3000 create a store, add a product, and visit
`http://localhost:3000/store/<your-slug>`. Ask for its price and stock in
English, Roman Urdu or Urdu. Compare with the product card. Ask to add it,
then verify the actual cart quantity. Try an unavailable item as well.
Qwen plans searches and selects a short localized answer from backend-generated
choices. Only catalog fields are shown. This limits open-ended discussion and
doesn't translate merchant-supplied names or attributes. The existing order
service handles additions. Missing models, connection failures and timeouts
produce retry guidance with available catalog results.
