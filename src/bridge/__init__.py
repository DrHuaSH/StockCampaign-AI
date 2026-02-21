"""
桥接系统模块
包含本地LLM处理器和手动桥接系统
"""

from .ollama_client import OllamaClient, LocalLLMProcessor
from .bridge_types import (
    BridgeMode, BridgeSource, QueryType,
    BridgeRequest, BridgeResponse, APIConfig
)
from .bridge_system import BridgeSystem
from .prompt_generator import BridgePromptGenerator
from .response_parser import BridgeResponseParser

__all__ = [
    'OllamaClient',
    'LocalLLMProcessor',
    'BridgeMode',
    'BridgeSource',
    'QueryType',
    'BridgeRequest',
    'BridgeResponse',
    'APIConfig',
    'BridgeSystem',
    'BridgePromptGenerator',
    'BridgeResponseParser'
]
