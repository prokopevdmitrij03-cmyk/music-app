import httpx
from app.core.config import settings


class GenAPIClient:
    def __init__(self):
        self.base_url = settings.GENAPI_URL
        self.headers = {
            "Authorization": f"Bearer {settings.GENAPI_KEY}",
            "Content-Type": "application/json",
        }

    async def generate_music(self, title: str, tags: str, prompt: str) -> dict:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.base_url}/networks/suno",
                headers=self.headers,
                json={
                    "title": title,
                    "tags": tags,
                    "prompt": prompt,
                },
            )
            return response.json()

    async def get_status(self, request_id: int) -> dict:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{self.base_url}/request/get/{request_id}",
                headers=self.headers,
            )
            return response.json()


genapi_client = GenAPIClient()
