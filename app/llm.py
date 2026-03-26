import os
import requests
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from .models import AgentConfig

class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, config: AgentConfig, api_key: str) -> dict:
        pass

    @abstractmethod
    def list_models(self, api_key: str) -> List[Dict]:
        pass

class TogetherProvider(LLMProvider):
    BASE_URL = "https://api.together.ai/v1/chat/completions"
    MODELS_URL = "https://api.together.ai/v1/models"
    
    # Cost per 1M tokens (together is generally flat-ish but varies)
    PRICING = {
        "mistralai/Mixtral-8x7B-Instruct-v0.1": {"in": 0.60, "out": 0.60},
        "meta-llama/Llama-3.3-70B-Instruct-Turbo": {"in": 0.88, "out": 0.88},
        "meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo": {"in": 0.18, "out": 0.18},
        "default": {"in": 1.0, "out": 1.0}
    }

    def generate(self, prompt: str, config: AgentConfig, api_key: str) -> dict:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": config.model,
            "messages": [
                {"role": "system", "content": config.system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "reasoning": {"enabled": False} # Required for newer models/API versions
        }
        
        response = requests.post(self.BASE_URL, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        text = data["choices"][0]["message"]["content"]
        tokens_in = data["usage"]["prompt_tokens"]
        tokens_out = data["usage"]["completion_tokens"]

        pricing = self.PRICING.get(config.model, self.PRICING["default"])
        cost = (tokens_in * pricing["in"] / 1_000_000) + (tokens_out * pricing["out"] / 1_000_000)

        return {
            "text": text,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "cost": round(cost, 6)
        }

    def list_models(self, api_key: str) -> List[Dict]:
        headers = {"Authorization": f"Bearer {api_key}"}
        response = requests.get(self.MODELS_URL, headers=headers)
        response.raise_for_status()
        
        # Return simplified model objects
        models = []
        for m in response.json():
            # Only include chat/instruct models for our purposes
            if 'chat' in m.get('type', '') or 'instruct' in m.get('id', '').lower():
                models.append({
                    "id": m["id"],
                    "name": m.get("display_name", m["id"]),
                    "context_length": m.get("context_length", 0)
                })
        return sorted(models, key=lambda x: x["name"])

# Registry to manage multiple providers
PROVIDERS = {
    "together": TogetherProvider()
}

# ─── Public API ───

def get_provider(name: str = "together") -> LLMProvider:
    return PROVIDERS.get(name)

def generate(prompt: str, config: AgentConfig, api_key: str, provider_name: str = "together") -> dict:
    provider = get_provider(provider_name)
    if not provider:
        raise ValueError(f"Provider {provider_name} not supported.")
    return provider.generate(prompt, config, api_key)

def list_models(api_key: str, provider_name: str = "together") -> List[Dict]:
    provider = get_provider(provider_name)
    if not provider:
        raise ValueError(f"Provider {provider_name} not supported.")
    return provider.list_models(api_key)
