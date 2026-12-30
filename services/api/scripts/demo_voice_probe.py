"""Check server speech output for the local demo tenant without saving audio."""
import asyncio
import httpx


async def main() -> None:
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000/api/v1", timeout=60) as client:
        session = await client.post("/auth/guest-session", json={"tenantSlug": "zello-voice-demo"})
        session.raise_for_status()
        token = session.json()["accessToken"]
        response = await client.post("/voice/speech", headers={"Authorization": f"Bearer {token}"},
                                     json={"text": "Assalam o alaikum, main Zello hoon.", "language": "roman_urdu"})
        print("TTS status:", response.status_code, "bytes:", len(response.content), flush=True)
        response.raise_for_status()
        assert response.headers["content-type"].startswith("audio/") and len(response.content) > 1000


if __name__ == "__main__":
    asyncio.run(main())
