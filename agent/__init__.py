"""
Remotion Video Generation Agent

An AI-powered agent for creating and rendering videos using Remotion,
built with the Claude Agent SDK.
"""

from .core import RemotionAgent
from .tools import RemotionTools
from .config import AgentConfig

__all__ = ["RemotionAgent", "RemotionTools", "AgentConfig"]
__version__ = "1.0.0"
