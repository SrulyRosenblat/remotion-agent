"""
Configuration for the Remotion Agent
"""

import os
from dataclasses import dataclass, field
from typing import Optional, List
from pathlib import Path


@dataclass
class RenderSettings:
    """Video render settings"""
    codec: str = "h264"
    crf: int = 23
    fps: int = 30
    width: int = 1920
    height: int = 1080
    audio_codec: str = "aac"
    audio_bitrate: str = "192k"
    concurrency: int = 4
    timeout_ms: int = 30000


@dataclass
class AgentConfig:
    """Configuration for the Remotion Agent"""

    # API Configuration
    anthropic_api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("ANTHROPIC_API_KEY")
    )

    # Project paths
    project_dir: str = field(
        default_factory=lambda: os.getenv("REMOTION_PROJECT_DIR", "./video-templates")
    )
    output_dir: str = "./output"
    skills_dir: str = "./.claude/skills"

    # Agent settings
    model: str = "claude-sonnet-4-20250514"
    max_turns: int = 100
    enable_context_compaction: bool = True

    # Render settings
    render_settings: RenderSettings = field(default_factory=RenderSettings)

    # Allowed tools
    allowed_tools: List[str] = field(default_factory=lambda: [
        "Read",
        "Write",
        "Edit",
        "Glob",
        "Grep",
        "Bash",
        "Skill",
        "WebSearch",
        "WebFetch",
    ])

    # Permission mode: 'default', 'acceptEdits', 'plan', 'bypassPermissions'
    permission_mode: str = "acceptEdits"

    def __post_init__(self):
        """Validate configuration after initialization"""
        if not self.anthropic_api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable is required. "
                "Set it in your .env file or environment."
            )

        # Ensure directories exist
        Path(self.project_dir).mkdir(parents=True, exist_ok=True)
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls) -> "AgentConfig":
        """Create configuration from environment variables"""
        render_settings = RenderSettings(
            codec=os.getenv("DEFAULT_CODEC", "h264"),
            crf=int(os.getenv("DEFAULT_CRF", "23")),
            fps=int(os.getenv("DEFAULT_FPS", "30")),
            width=int(os.getenv("DEFAULT_WIDTH", "1920")),
            height=int(os.getenv("DEFAULT_HEIGHT", "1080")),
            concurrency=int(os.getenv("RENDER_CONCURRENCY", "4")),
        )

        return cls(
            project_dir=os.getenv("REMOTION_PROJECT_DIR", "./video-templates"),
            output_dir=os.getenv("OUTPUT_DIR", "./output"),
            render_settings=render_settings,
            permission_mode=os.getenv("PERMISSION_MODE", "acceptEdits"),
        )


# Preset configurations for common use cases
PRESETS = {
    "youtube": RenderSettings(
        codec="h264",
        crf=18,
        fps=30,
        width=1920,
        height=1080,
        audio_bitrate="192k",
    ),
    "instagram_story": RenderSettings(
        codec="h264",
        crf=23,
        fps=30,
        width=1080,
        height=1920,
        audio_bitrate="128k",
    ),
    "instagram_post": RenderSettings(
        codec="h264",
        crf=23,
        fps=30,
        width=1080,
        height=1080,
        audio_bitrate="128k",
    ),
    "tiktok": RenderSettings(
        codec="h264",
        crf=23,
        fps=30,
        width=1080,
        height=1920,
        audio_bitrate="128k",
    ),
    "twitter": RenderSettings(
        codec="h264",
        crf=23,
        fps=30,
        width=1280,
        height=720,
        audio_bitrate="128k",
    ),
    "preview": RenderSettings(
        codec="h264",
        crf=32,
        fps=30,
        width=1280,
        height=720,
        concurrency=8,
    ),
    "high_quality": RenderSettings(
        codec="h264",
        crf=15,
        fps=60,
        width=1920,
        height=1080,
        audio_bitrate="320k",
    ),
    "4k": RenderSettings(
        codec="h264",
        crf=18,
        fps=30,
        width=3840,
        height=2160,
        audio_bitrate="256k",
        concurrency=2,
    ),
}
