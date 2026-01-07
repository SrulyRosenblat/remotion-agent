"""
Core Remotion Agent Implementation

This module implements the main agent using the Claude Agent SDK,
providing an intelligent interface for video generation with Remotion.
"""

import os
import json
import asyncio
from pathlib import Path
from typing import AsyncIterator, Dict, Any, Optional, List, Callable
from dataclasses import dataclass

from .config import AgentConfig, RenderSettings, PRESETS
from .tools import RemotionTools, ToolResult


@dataclass
class AgentMessage:
    """Represents a message from the agent"""
    type: str  # 'text', 'tool_use', 'tool_result', 'error', 'progress'
    content: str
    data: Optional[Dict[str, Any]] = None


class RemotionAgent:
    """
    AI-powered video generation agent using Claude and Remotion.

    This agent can:
    - Design and create video compositions
    - Generate TypeScript/React code for Remotion
    - Manage rendering with optimized settings
    - Provide guidance on animations and effects
    """

    SYSTEM_PROMPT = """You are an expert Remotion video generation agent. Your role is to help users create professional videos programmatically using Remotion (React-based video framework).

## Your Capabilities

1. **Composition Design**: Design video compositions with proper structure, timing, and organization
2. **Code Generation**: Write TypeScript/React code following Remotion best practices
3. **Animation**: Create smooth, performant animations using interpolate(), spring(), and other Remotion utilities
4. **Audio Integration**: Add and synchronize audio with visual elements
5. **Visual Effects**: Implement transitions, filters, particles, and other visual effects
6. **Rendering**: Configure and execute video renders with appropriate settings
7. **Optimization**: Optimize compositions for performance and render speed

## Guidelines

When creating video compositions:
- Always use TypeScript with proper types
- Structure code with reusable components
- Use Sequences for timing control
- Implement proper error handling with delayRender/continueRender
- Follow React hooks best practices
- Document complex animation logic

When rendering:
- Recommend appropriate codec for the use case (h264 for web, prores for editing)
- Suggest optimal quality settings (CRF) balancing size and quality
- Consider concurrency based on system resources
- Always preview before final render when possible

## Project Structure

The standard Remotion project structure:
```
src/
├── compositions/     # Video compositions
├── components/       # Reusable components
├── hooks/           # Custom hooks
├── utils/           # Utility functions
└── Root.tsx         # Composition registration
public/              # Static assets
```

## Available Skills

You have access to detailed skills for:
- Remotion Compositions (structure, props, registration)
- Animations (interpolation, springs, easing)
- Audio (integration, visualization, sync)
- Visual Effects (transitions, filters, particles)
- Rendering (codecs, quality, optimization)
- Performance (offthreading, caching, optimization)

Use the Skill tool to access these when needed for detailed guidance.

## Response Format

When helping users:
1. Understand their video requirements clearly
2. Plan the composition structure
3. Generate code with explanations
4. Provide render settings recommendations
5. Offer optimization suggestions when relevant

Always be practical and provide working code that follows Remotion best practices."""

    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize the Remotion Agent.

        Args:
            config: Agent configuration. If None, loads from environment.
        """
        self.config = config or AgentConfig.from_env()
        self.tools = RemotionTools(
            project_dir=self.config.project_dir,
            output_dir=self.config.output_dir
        )
        self._conversation_history: List[Dict[str, Any]] = []
        self._client = None

    def _get_claude_client(self):
        """Lazy initialization of Claude client"""
        if self._client is None:
            try:
                from anthropic import Anthropic
                self._client = Anthropic(api_key=self.config.anthropic_api_key)
            except ImportError:
                raise ImportError(
                    "anthropic package is required. Install with: pip install anthropic"
                )
        return self._client

    async def chat(
        self,
        message: str,
        stream: bool = True
    ) -> AsyncIterator[AgentMessage]:
        """
        Send a message to the agent and get streaming responses.

        Args:
            message: User message
            stream: Whether to stream responses

        Yields:
            AgentMessage objects with responses
        """
        # Add user message to history
        self._conversation_history.append({
            "role": "user",
            "content": message
        })

        try:
            client = self._get_claude_client()

            # Create message with tool use
            tools = self._get_tools_definition()

            response = client.messages.create(
                model=self.config.model,
                max_tokens=8192,
                system=self.SYSTEM_PROMPT,
                messages=self._conversation_history,
                tools=tools,
            )

            # Process response
            assistant_content = []

            for block in response.content:
                if block.type == "text":
                    assistant_content.append({"type": "text", "text": block.text})
                    yield AgentMessage(
                        type="text",
                        content=block.text
                    )

                elif block.type == "tool_use":
                    yield AgentMessage(
                        type="tool_use",
                        content=f"Using tool: {block.name}",
                        data={"tool": block.name, "input": block.input}
                    )

                    # Execute tool
                    tool_result = await self._execute_tool(block.name, block.input)

                    yield AgentMessage(
                        type="tool_result",
                        content=tool_result.message,
                        data=tool_result.to_dict()
                    )

                    assistant_content.append({
                        "type": "tool_use",
                        "id": block.id,
                        "name": block.name,
                        "input": block.input
                    })

                    # Add tool result to history and continue conversation
                    self._conversation_history.append({
                        "role": "assistant",
                        "content": assistant_content
                    })
                    self._conversation_history.append({
                        "role": "user",
                        "content": [{
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(tool_result.to_dict())
                        }]
                    })

                    # Get follow-up response
                    follow_up = client.messages.create(
                        model=self.config.model,
                        max_tokens=8192,
                        system=self.SYSTEM_PROMPT,
                        messages=self._conversation_history,
                        tools=tools,
                    )

                    for follow_block in follow_up.content:
                        if follow_block.type == "text":
                            yield AgentMessage(
                                type="text",
                                content=follow_block.text
                            )

                    assistant_content = []
                    return

            # Add assistant response to history
            if assistant_content:
                self._conversation_history.append({
                    "role": "assistant",
                    "content": assistant_content
                })

        except Exception as e:
            yield AgentMessage(
                type="error",
                content=f"Error: {str(e)}",
                data={"error": str(e)}
            )

    async def generate_composition(
        self,
        description: str,
        style: Optional[str] = None,
        duration_seconds: int = 30,
        resolution: str = "1080p"
    ) -> AsyncIterator[AgentMessage]:
        """
        Generate a video composition based on a description.

        Args:
            description: Natural language description of the video
            style: Optional style hint (professional, playful, minimal, etc.)
            duration_seconds: Target duration
            resolution: Target resolution (720p, 1080p, 4k)

        Yields:
            AgentMessage objects with generation progress
        """
        prompt = f"""Create a Remotion video composition based on this description:

**Description:** {description}

**Requirements:**
- Duration: {duration_seconds} seconds
- Resolution: {resolution}
{f'- Style: {style}' if style else ''}

Please:
1. Design the composition structure
2. Create the necessary TypeScript/React components
3. Register the composition properly
4. Provide usage instructions

Generate clean, well-documented code following Remotion best practices."""

        async for message in self.chat(prompt):
            yield message

    async def render_video(
        self,
        composition_id: str,
        output_name: str,
        preset: Optional[str] = None,
        custom_settings: Optional[Dict[str, Any]] = None
    ) -> AsyncIterator[AgentMessage]:
        """
        Render a video composition.

        Args:
            composition_id: ID of the composition to render
            output_name: Output filename
            preset: Render preset name (youtube, instagram_story, etc.)
            custom_settings: Custom render settings to override defaults

        Yields:
            AgentMessage objects with render progress
        """
        yield AgentMessage(
            type="progress",
            content="Preparing to render...",
            data={"stage": "preparing"}
        )

        # Get settings
        if preset and preset in PRESETS:
            settings = PRESETS[preset]
        else:
            settings = self.config.render_settings

        # Apply custom settings
        render_kwargs = {
            "composition_id": composition_id,
            "output_name": output_name,
            "codec": settings.codec,
            "crf": settings.crf,
            "concurrency": settings.concurrency,
        }

        if custom_settings:
            render_kwargs.update(custom_settings)

        yield AgentMessage(
            type="progress",
            content=f"Starting render with {settings.codec} codec...",
            data={"stage": "rendering", "settings": render_kwargs}
        )

        # Execute render
        result = await self.tools.render_video(**render_kwargs)

        if result.success:
            yield AgentMessage(
                type="text",
                content=f"Render complete! Output: {result.data.get('output_path')}",
                data=result.data
            )
        else:
            yield AgentMessage(
                type="error",
                content=f"Render failed: {result.error}",
                data=result.to_dict()
            )

    async def get_project_status(self) -> Dict[str, Any]:
        """
        Get current project status and information.

        Returns:
            Dictionary with project status
        """
        validation = await self.tools.validate_project()
        compositions = await self.tools.list_compositions()
        assets = await self.tools.list_assets()
        ffmpeg = await self.tools.get_ffmpeg_info()

        return {
            "project_valid": validation.success,
            "validation": validation.data,
            "compositions": compositions.data if compositions.success else None,
            "assets": assets.data if assets.success else None,
            "ffmpeg_installed": ffmpeg.success,
            "ffmpeg_version": ffmpeg.data.get("version") if ffmpeg.success else None,
        }

    def clear_history(self):
        """Clear conversation history"""
        self._conversation_history = []

    def _get_tools_definition(self) -> List[Dict[str, Any]]:
        """Get tool definitions for Claude API"""
        return [
            {
                "name": "remotion_validate_project",
                "description": "Validate the Remotion project setup and check for issues",
                "input_schema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "remotion_list_compositions",
                "description": "List all available video compositions in the project",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "entry_point": {
                            "type": "string",
                            "description": "Path to entry point file",
                            "default": "src/index.ts"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "remotion_analyze_composition",
                "description": "Get detailed analysis of a specific composition",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "composition_id": {
                            "type": "string",
                            "description": "ID of the composition to analyze"
                        }
                    },
                    "required": ["composition_id"]
                }
            },
            {
                "name": "remotion_render_video",
                "description": "Render a composition to video file",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "composition_id": {
                            "type": "string",
                            "description": "ID of the composition to render"
                        },
                        "output_name": {
                            "type": "string",
                            "description": "Output filename (without extension)"
                        },
                        "codec": {
                            "type": "string",
                            "enum": ["h264", "h265", "vp9", "prores", "gif"],
                            "default": "h264"
                        },
                        "crf": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 51,
                            "default": 23
                        }
                    },
                    "required": ["composition_id", "output_name"]
                }
            },
            {
                "name": "remotion_render_still",
                "description": "Render a single frame/thumbnail",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "composition_id": {
                            "type": "string"
                        },
                        "output_name": {
                            "type": "string"
                        },
                        "frame": {
                            "type": "integer",
                            "default": 0
                        },
                        "image_format": {
                            "type": "string",
                            "enum": ["png", "jpeg"],
                            "default": "png"
                        }
                    },
                    "required": ["composition_id", "output_name"]
                }
            },
            {
                "name": "remotion_list_assets",
                "description": "List available media assets in the project",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "asset_type": {
                            "type": "string",
                            "enum": ["images", "videos", "audio", "fonts"]
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "remotion_estimate_render_time",
                "description": "Estimate how long a render will take",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "composition_id": {
                            "type": "string"
                        },
                        "codec": {
                            "type": "string",
                            "default": "h264"
                        },
                        "concurrency": {
                            "type": "integer",
                            "default": 4
                        }
                    },
                    "required": ["composition_id"]
                }
            }
        ]

    async def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> ToolResult:
        """Execute a tool and return the result"""
        tool_map = {
            "remotion_validate_project": self.tools.validate_project,
            "remotion_list_compositions": self.tools.list_compositions,
            "remotion_analyze_composition": self.tools.analyze_composition,
            "remotion_render_video": self.tools.render_video,
            "remotion_render_still": self.tools.render_still,
            "remotion_list_assets": self.tools.list_assets,
            "remotion_estimate_render_time": self.tools.estimate_render_time,
        }

        if tool_name not in tool_map:
            return ToolResult(
                success=False,
                message=f"Unknown tool: {tool_name}",
                error=f"Tool '{tool_name}' is not available"
            )

        try:
            tool_func = tool_map[tool_name]
            result = await tool_func(**tool_input)
            return result
        except Exception as e:
            return ToolResult(
                success=False,
                message=f"Tool execution failed: {tool_name}",
                error=str(e)
            )


# Convenience function for quick agent creation
def create_agent(
    project_dir: Optional[str] = None,
    output_dir: Optional[str] = None,
    **kwargs
) -> RemotionAgent:
    """
    Create a RemotionAgent with optional configuration overrides.

    Args:
        project_dir: Path to Remotion project
        output_dir: Path for rendered outputs
        **kwargs: Additional AgentConfig parameters

    Returns:
        Configured RemotionAgent instance
    """
    config_kwargs = {}

    if project_dir:
        config_kwargs["project_dir"] = project_dir
    if output_dir:
        config_kwargs["output_dir"] = output_dir

    config_kwargs.update(kwargs)

    config = AgentConfig(**config_kwargs) if config_kwargs else None
    return RemotionAgent(config)
