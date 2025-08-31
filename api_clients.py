"""
Abstract API client interface and implementations for OpenAI and Mistral APIs.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import json

from config import APIConfig


class APIResponse:
    """Standardized response format for all API providers"""
    
    def __init__(self, content: str, tool_calls: Optional[List[Dict]] = None):
        self.content = content
        self.tool_calls = tool_calls or []


class APIClient(ABC):
    """Abstract base class for API clients"""
    
    def __init__(self, config: APIConfig):
        self.config = config
    
    @abstractmethod
    def create_completion(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        tool_choice: str = "auto"
    ) -> APIResponse:
        """Create a chat completion with optional tool calling"""
        pass


class OpenAIClient(APIClient):
    """OpenAI API client implementation"""
    
    def __init__(self, config: APIConfig):
        super().__init__(config)
        try:
            import openai
            self.client = openai.OpenAI(api_key=config.api_key)
        except ImportError:
            raise ImportError(
                "OpenAI package not found. Install with: pip install openai"
            )
    
    def create_completion(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        tool_choice: str = "auto"
    ) -> APIResponse:
        """Create completion using OpenAI API"""
        kwargs = {
            "model": self.config.model_name,
            "messages": messages,
            "temperature": self.config.temperature,
        }
        
        if self.config.max_tokens:
            kwargs["max_tokens"] = self.config.max_tokens
            
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = tool_choice
        
        response = self.client.chat.completions.create(**kwargs)
        message = response.choices[0].message
        
        # Extract tool calls if present
        tool_calls = []
        if message.tool_calls:
            for tool_call in message.tool_calls:
                tool_calls.append({
                    "name": tool_call.function.name,
                    "arguments": json.loads(tool_call.function.arguments)
                })
        
        return APIResponse(
            content=message.content or "",
            tool_calls=tool_calls
        )


class MistralClient(APIClient):
    """Mistral AI API client implementation"""
    
    def __init__(self, config: APIConfig):
        super().__init__(config)
        try:
            from mistralai import Mistral
            self.client = Mistral(api_key=config.api_key)
        except ImportError:
            raise ImportError(
                "Mistral AI package not found. "
                "Install with: pip install mistralai"
            )
    
    def create_completion(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        tool_choice: str = "auto"
    ) -> APIResponse:
        """Create completion using Mistral API"""
        
        kwargs = {
            "model": self.config.model_name,
            "messages": messages,
            "temperature": self.config.temperature,
        }
        
        if self.config.max_tokens:
            kwargs["max_tokens"] = self.config.max_tokens
            
        if tools:
            # Convert OpenAI tool format to Mistral format
            mistral_tools = []
            for tool in tools:
                mistral_tools.append({
                    "type": "function",
                    "function": tool["function"]
                })
            kwargs["tools"] = mistral_tools
            
            if tool_choice != "none":
                kwargs["tool_choice"] = "auto"
        
        response = self.client.chat.complete(**kwargs)
        message = response.choices[0].message
        
        # Extract tool calls if present
        tool_calls = []
        if hasattr(message, 'tool_calls') and message.tool_calls:
            for tool_call in message.tool_calls:
                tool_calls.append({
                    "name": tool_call.function.name,
                    "arguments": json.loads(tool_call.function.arguments)
                })
        
        return APIResponse(
            content=message.content or "",
            tool_calls=tool_calls
        )


def create_client(config: APIConfig) -> APIClient:
    """Factory function to create appropriate API client"""
    if config.provider.value == "openai":
        return OpenAIClient(config)
    elif config.provider.value == "mistral":
        return MistralClient(config)
    else:
        raise ValueError(f"Unsupported provider: {config.provider}")