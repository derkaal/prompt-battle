"""
Configuration module for API selection and settings.
Supports both OpenAI and Mistral APIs.
"""
import os
from dataclasses import dataclass
from typing import Optional
from enum import Enum


class APIProvider(Enum):
    OPENAI = "openai"
    MISTRAL = "mistral"


@dataclass
class APIConfig:
    """Configuration for API providers"""
    provider: APIProvider
    api_key: str
    model_name: str
    base_url: Optional[str] = None
    temperature: float = 0.1
    max_tokens: Optional[int] = None
    
    @classmethod
    def from_env(cls, provider: APIProvider) -> 'APIConfig':
        """Create config from environment variables"""
        if provider == APIProvider.OPENAI:
            return cls(
                provider=provider,
                api_key=os.getenv('OPENAI_API_KEY', ''),
                model_name=os.getenv('OPENAI_MODEL', 'gpt-4o-mini'),
                temperature=float(os.getenv('OPENAI_TEMPERATURE', '0.1')),
                max_tokens=int(os.getenv('OPENAI_MAX_TOKENS', '0')) or None
            )
        elif provider == APIProvider.MISTRAL:
            return cls(
                provider=provider,
                api_key=os.getenv('MISTRAL_API_KEY', ''),
                model_name=os.getenv('MISTRAL_MODEL', 'mistral-large-latest'),
                base_url=os.getenv(
                    'MISTRAL_BASE_URL', 'https://api.mistral.ai/v1'
                ),
                temperature=float(os.getenv('MISTRAL_TEMPERATURE', '0.1')),
                max_tokens=int(os.getenv('MISTRAL_MAX_TOKENS', '0')) or None
            )
        else:
            raise ValueError(f"Unsupported provider: {provider}")


def get_config(provider_name: str) -> APIConfig:
    """Get configuration for specified provider"""
    try:
        provider = APIProvider(provider_name.lower())
        return APIConfig.from_env(provider)
    except ValueError:
        supported = [p.value for p in APIProvider]
        raise ValueError(
            f"Unsupported provider: '{provider_name}'. Supported: {supported}"
        )