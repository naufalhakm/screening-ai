import httpx
import json
import asyncio
from typing import Dict, Any, Optional
from core.config import settings
import logging

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.api_key = settings.OPENROUTER_API_KEY
        self.base_url = settings.OPENROUTER_BASE_URL
        self.default_model = settings.DEFAULT_MODEL
        self.fallback_models = settings.FALLBACK_MODELS
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/screening-ai",
            "X-Title": "AI Job Screening System"
        }
    
    async def generate_text(self, prompt: str, system: str = None, temperature: float = 0.3) -> str:
        for attempt, model in enumerate([self.default_model] + self.fallback_models):
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    messages = []
                    if system:
                        messages.append({"role": "system", "content": system})
                    messages.append({"role": "user", "content": prompt})
                    
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=self.headers,
                        json={
                            "model": model,
                            "messages": messages,
                            "temperature": temperature,
                            "max_tokens": 1500
                        }
                    )
                    response.raise_for_status()
                    result = response.json()
                    return result["choices"][0]["message"]["content"]
                    
            except Exception as e:
                logger.warning(f"Model {model} failed: {str(e)}")
                if attempt < len(self.fallback_models):
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise
    
    def extract_json(self, content: str) -> Optional[Dict[str, Any]]:
        try:
            start = content.find('{')
            end = content.rfind('}') + 1
            if start != -1 and end != 0:
                json_str = content[start:end]
                return json.loads(json_str)
            return json.loads(content)
        except:
            return None