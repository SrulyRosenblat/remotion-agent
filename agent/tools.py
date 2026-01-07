"""
Custom MCP Tools for Remotion Operations

These tools provide the agent with specialized capabilities for
video generation, rendering, and project management.
"""

import os
import json
import subprocess
import asyncio
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class ToolResult:
    """Standard result format for tool execution"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_content(self) -> List[Dict[str, Any]]:
        """Format for MCP tool response"""
        return [{"type": "text", "text": json.dumps(self.to_dict(), indent=2)}]


class RemotionTools:
    """
    Collection of tools for Remotion video operations.

    These tools can be exposed as MCP tools for the Claude Agent SDK,
    or called directly from the agent implementation.
    """

    def __init__(self, project_dir: str, output_dir: str = "./output"):
        self.project_dir = Path(project_dir).resolve()
        self.output_dir = Path(output_dir).resolve()
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # Project Management Tools
    # =========================================================================

    async def initialize_project(self, project_name: str = "video-project") -> ToolResult:
        """
        Initialize a new Remotion project with the recommended structure.

        Args:
            project_name: Name for the project directory

        Returns:
            ToolResult with project setup status
        """
        try:
            project_path = self.project_dir / project_name

            if project_path.exists():
                return ToolResult(
                    success=False,
                    message=f"Project '{project_name}' already exists",
                    error="Project directory already exists"
                )

            # Create Remotion project using create-video
            process = await asyncio.create_subprocess_exec(
                "npx", "create-video@latest", project_name,
                "--template", "blank",
                cwd=str(self.project_dir),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode != 0:
                return ToolResult(
                    success=False,
                    message="Failed to create Remotion project",
                    error=stderr.decode()
                )

            return ToolResult(
                success=True,
                message=f"Created Remotion project at {project_path}",
                data={
                    "project_path": str(project_path),
                    "next_steps": [
                        "cd " + str(project_path),
                        "npm install",
                        "npm run dev (to start Remotion Studio)"
                    ]
                }
            )

        except Exception as e:
            return ToolResult(
                success=False,
                message="Error initializing project",
                error=str(e)
            )

    async def list_compositions(self, entry_point: str = "src/index.ts") -> ToolResult:
        """
        List all available compositions in the Remotion project.

        Args:
            entry_point: Path to the entry point file

        Returns:
            ToolResult with list of compositions
        """
        try:
            process = await asyncio.create_subprocess_exec(
                "npx", "remotion", "compositions", entry_point,
                "--output", "json",
                cwd=str(self.project_dir),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode != 0:
                return ToolResult(
                    success=False,
                    message="Failed to list compositions",
                    error=stderr.decode()
                )

            compositions = json.loads(stdout.decode())

            return ToolResult(
                success=True,
                message=f"Found {len(compositions)} composition(s)",
                data={"compositions": compositions}
            )

        except json.JSONDecodeError:
            # Fallback: parse text output
            try:
                process = await asyncio.create_subprocess_exec(
                    "npx", "remotion", "compositions", entry_point,
                    cwd=str(self.project_dir),
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await process.communicate()

                return ToolResult(
                    success=True,
                    message="Listed compositions (text format)",
                    data={"output": stdout.decode()}
                )
            except Exception as e:
                return ToolResult(
                    success=False,
                    message="Failed to parse compositions",
                    error=str(e)
                )
        except Exception as e:
            return ToolResult(
                success=False,
                message="Error listing compositions",
                error=str(e)
            )

    # =========================================================================
    # Rendering Tools
    # =========================================================================

    async def render_video(
        self,
        composition_id: str,
        output_name: str,
        entry_point: str = "src/index.ts",
        codec: str = "h264",
        crf: int = 23,
        props: Optional[Dict[str, Any]] = None,
        frame_range: Optional[tuple] = None,
        concurrency: int = 4,
        on_progress: Optional[callable] = None,
    ) -> ToolResult:
        """
        Render a Remotion composition to video file.

        Args:
            composition_id: ID of the composition to render
            output_name: Output filename (without extension)
            entry_point: Path to the entry point file
            codec: Video codec (h264, h265, vp9, prores, gif)
            crf: Constant Rate Factor (0-51, lower = better quality)
            props: Input props for the composition
            frame_range: Optional tuple of (start_frame, end_frame)
            concurrency: Number of parallel renders
            on_progress: Optional callback for progress updates

        Returns:
            ToolResult with render status and output path
        """
        try:
            # Determine output extension based on codec
            extensions = {
                "h264": "mp4",
                "h265": "mp4",
                "vp8": "webm",
                "vp9": "webm",
                "prores": "mov",
                "gif": "gif",
            }
            ext = extensions.get(codec, "mp4")
            output_path = self.output_dir / f"{output_name}.{ext}"

            # Build command
            cmd = [
                "npx", "remotion", "render",
                entry_point,
                composition_id,
                str(output_path),
                f"--codec={codec}",
                f"--crf={crf}",
                f"--concurrency={concurrency}",
            ]

            if props:
                cmd.append(f"--props={json.dumps(props)}")

            if frame_range:
                cmd.append(f"--frames={frame_range[0]}-{frame_range[1]}")

            # Execute render
            process = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=str(self.project_dir),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode != 0:
                return ToolResult(
                    success=False,
                    message="Render failed",
                    error=stderr.decode(),
                    data={"stdout": stdout.decode()}
                )

            # Get file info
            if output_path.exists():
                file_size = output_path.stat().st_size
                file_size_mb = file_size / (1024 * 1024)

                return ToolResult(
                    success=True,
                    message=f"Successfully rendered {composition_id}",
                    data={
                        "output_path": str(output_path),
                        "file_size_mb": round(file_size_mb, 2),
                        "codec": codec,
                        "crf": crf,
                    }
                )
            else:
                return ToolResult(
                    success=False,
                    message="Render completed but output file not found",
                    error="Output file missing"
                )

        except Exception as e:
            return ToolResult(
                success=False,
                message="Error during render",
                error=str(e)
            )

    async def render_still(
        self,
        composition_id: str,
        output_name: str,
        entry_point: str = "src/index.ts",
        frame: int = 0,
        image_format: str = "png",
        props: Optional[Dict[str, Any]] = None,
        scale: float = 1.0,
    ) -> ToolResult:
        """
        Render a single frame/still image from a composition.

        Args:
            composition_id: ID of the composition
            output_name: Output filename (without extension)
            entry_point: Path to the entry point file
            frame: Frame number to render
            image_format: Output format (png, jpeg, pdf)
            props: Input props for the composition
            scale: Output scale factor

        Returns:
            ToolResult with still render status
        """
        try:
            output_path = self.output_dir / f"{output_name}.{image_format}"

            cmd = [
                "npx", "remotion", "still",
                entry_point,
                composition_id,
                str(output_path),
                f"--frame={frame}",
                f"--scale={scale}",
            ]

            if props:
                cmd.append(f"--props={json.dumps(props)}")

            process = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=str(self.project_dir),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode != 0:
                return ToolResult(
                    success=False,
                    message="Still render failed",
                    error=stderr.decode()
                )

            return ToolResult(
                success=True,
                message=f"Rendered still from {composition_id} at frame {frame}",
                data={
                    "output_path": str(output_path),
                    "frame": frame,
                    "format": image_format,
                }
            )

        except Exception as e:
            return ToolResult(
                success=False,
                message="Error rendering still",
                error=str(e)
            )

    async def preview_composition(
        self,
        port: int = 3000,
    ) -> ToolResult:
        """
        Start the Remotion Studio for previewing compositions.

        Args:
            port: Port number for the dev server

        Returns:
            ToolResult with studio URL
        """
        try:
            # Check if already running
            process = await asyncio.create_subprocess_exec(
                "lsof", "-i", f":{port}",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, _ = await process.communicate()

            if stdout:
                return ToolResult(
                    success=True,
                    message="Remotion Studio already running",
                    data={"url": f"http://localhost:{port}"}
                )

            # Start studio in background
            process = await asyncio.create_subprocess_exec(
                "npx", "remotion", "studio",
                f"--port={port}",
                cwd=str(self.project_dir),
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )

            # Wait for server to start
            await asyncio.sleep(3)

            return ToolResult(
                success=True,
                message="Started Remotion Studio",
                data={
                    "url": f"http://localhost:{port}",
                    "pid": process.pid,
                }
            )

        except Exception as e:
            return ToolResult(
                success=False,
                message="Error starting preview",
                error=str(e)
            )

    # =========================================================================
    # Composition Analysis Tools
    # =========================================================================

    async def analyze_composition(
        self,
        composition_id: str,
        entry_point: str = "src/index.ts",
    ) -> ToolResult:
        """
        Analyze a composition to get detailed information.

        Args:
            composition_id: ID of the composition to analyze
            entry_point: Path to the entry point file

        Returns:
            ToolResult with composition analysis
        """
        try:
            # Get compositions list
            result = await self.list_compositions(entry_point)

            if not result.success:
                return result

            compositions = result.data.get("compositions", [])

            # Find the specific composition
            target = None
            for comp in compositions:
                if comp.get("id") == composition_id:
                    target = comp
                    break

            if not target:
                return ToolResult(
                    success=False,
                    message=f"Composition '{composition_id}' not found",
                    data={"available": [c.get("id") for c in compositions]}
                )

            # Calculate additional metrics
            fps = target.get("fps", 30)
            duration_frames = target.get("durationInFrames", 0)
            duration_seconds = duration_frames / fps if fps > 0 else 0

            analysis = {
                "id": composition_id,
                "width": target.get("width"),
                "height": target.get("height"),
                "fps": fps,
                "duration_frames": duration_frames,
                "duration_seconds": round(duration_seconds, 2),
                "duration_formatted": f"{int(duration_seconds // 60)}:{int(duration_seconds % 60):02d}",
                "aspect_ratio": f"{target.get('width', 0)}:{target.get('height', 0)}",
                "default_props": target.get("defaultProps", {}),
            }

            return ToolResult(
                success=True,
                message=f"Analyzed composition: {composition_id}",
                data=analysis
            )

        except Exception as e:
            return ToolResult(
                success=False,
                message="Error analyzing composition",
                error=str(e)
            )

    async def validate_project(self) -> ToolResult:
        """
        Validate the Remotion project setup.

        Returns:
            ToolResult with validation status and issues
        """
        issues = []
        warnings = []
        info = {}

        try:
            # Check package.json
            package_json = self.project_dir / "package.json"
            if not package_json.exists():
                issues.append("package.json not found")
            else:
                with open(package_json) as f:
                    pkg = json.load(f)
                    info["name"] = pkg.get("name")
                    info["version"] = pkg.get("version")

                    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}

                    if "remotion" not in deps:
                        issues.append("remotion package not installed")
                    else:
                        info["remotion_version"] = deps.get("remotion")

                    if "@remotion/cli" not in deps:
                        warnings.append("@remotion/cli not explicitly installed")

            # Check entry point
            entry_point = self.project_dir / "src" / "index.ts"
            if not entry_point.exists():
                entry_point = self.project_dir / "src" / "index.tsx"
                if not entry_point.exists():
                    issues.append("Entry point (src/index.ts or src/index.tsx) not found")

            # Check remotion.config
            config_files = list(self.project_dir.glob("remotion.config.*"))
            if not config_files:
                warnings.append("remotion.config.ts not found (optional)")

            # Check node_modules
            if not (self.project_dir / "node_modules").exists():
                issues.append("node_modules not found - run 'npm install'")

            is_valid = len(issues) == 0

            return ToolResult(
                success=is_valid,
                message="Project validation " + ("passed" if is_valid else "failed"),
                data={
                    "is_valid": is_valid,
                    "issues": issues,
                    "warnings": warnings,
                    "info": info,
                }
            )

        except Exception as e:
            return ToolResult(
                success=False,
                message="Error validating project",
                error=str(e)
            )

    # =========================================================================
    # Asset Management Tools
    # =========================================================================

    async def list_assets(self, asset_type: Optional[str] = None) -> ToolResult:
        """
        List available assets in the project.

        Args:
            asset_type: Filter by type (images, videos, audio, fonts)

        Returns:
            ToolResult with asset list
        """
        try:
            assets_dir = self.project_dir / "public"
            src_assets = self.project_dir / "src" / "assets"

            type_patterns = {
                "images": ["*.png", "*.jpg", "*.jpeg", "*.gif", "*.svg", "*.webp"],
                "videos": ["*.mp4", "*.webm", "*.mov", "*.avi"],
                "audio": ["*.mp3", "*.wav", "*.aac", "*.ogg", "*.m4a"],
                "fonts": ["*.ttf", "*.otf", "*.woff", "*.woff2"],
            }

            assets = {"images": [], "videos": [], "audio": [], "fonts": [], "other": []}

            for search_dir in [assets_dir, src_assets]:
                if not search_dir.exists():
                    continue

                for file_path in search_dir.rglob("*"):
                    if file_path.is_file():
                        rel_path = str(file_path.relative_to(self.project_dir))
                        categorized = False

                        for category, patterns in type_patterns.items():
                            if asset_type and category != asset_type:
                                continue
                            for pattern in patterns:
                                if file_path.match(pattern):
                                    assets[category].append({
                                        "path": rel_path,
                                        "name": file_path.name,
                                        "size_kb": round(file_path.stat().st_size / 1024, 2),
                                    })
                                    categorized = True
                                    break
                            if categorized:
                                break

                        if not categorized and not asset_type:
                            assets["other"].append({
                                "path": rel_path,
                                "name": file_path.name,
                            })

            # Count totals
            total = sum(len(v) for v in assets.values())

            return ToolResult(
                success=True,
                message=f"Found {total} asset(s)",
                data={
                    "assets": assets if not asset_type else {asset_type: assets.get(asset_type, [])},
                    "total": total,
                }
            )

        except Exception as e:
            return ToolResult(
                success=False,
                message="Error listing assets",
                error=str(e)
            )

    # =========================================================================
    # Utility Tools
    # =========================================================================

    async def get_ffmpeg_info(self) -> ToolResult:
        """
        Get FFmpeg installation info (required for rendering).

        Returns:
            ToolResult with FFmpeg version and capabilities
        """
        try:
            process = await asyncio.create_subprocess_exec(
                "ffmpeg", "-version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, _ = await process.communicate()

            if process.returncode != 0:
                return ToolResult(
                    success=False,
                    message="FFmpeg not found",
                    error="FFmpeg is required for rendering. Install it from https://ffmpeg.org"
                )

            version_line = stdout.decode().split("\n")[0]

            return ToolResult(
                success=True,
                message="FFmpeg is installed",
                data={"version": version_line}
            )

        except FileNotFoundError:
            return ToolResult(
                success=False,
                message="FFmpeg not found",
                error="FFmpeg is required for rendering. Install it from https://ffmpeg.org"
            )
        except Exception as e:
            return ToolResult(
                success=False,
                message="Error checking FFmpeg",
                error=str(e)
            )

    async def estimate_render_time(
        self,
        composition_id: str,
        entry_point: str = "src/index.ts",
        codec: str = "h264",
        concurrency: int = 4,
    ) -> ToolResult:
        """
        Estimate rendering time for a composition.

        Args:
            composition_id: ID of the composition
            entry_point: Path to entry point
            codec: Video codec
            concurrency: Number of parallel renders

        Returns:
            ToolResult with time estimate
        """
        try:
            # Get composition info
            analysis = await self.analyze_composition(composition_id, entry_point)

            if not analysis.success:
                return analysis

            duration_frames = analysis.data.get("duration_frames", 0)

            # Rough estimates (ms per frame based on codec)
            ms_per_frame = {
                "h264": 100,
                "h265": 200,
                "vp9": 300,
                "prores": 50,
                "gif": 80,
            }

            base_time = ms_per_frame.get(codec, 100)
            total_ms = (duration_frames * base_time) / concurrency
            total_seconds = total_ms / 1000

            return ToolResult(
                success=True,
                message="Estimated render time",
                data={
                    "composition_id": composition_id,
                    "frames": duration_frames,
                    "codec": codec,
                    "concurrency": concurrency,
                    "estimated_seconds": round(total_seconds, 1),
                    "estimated_formatted": f"{int(total_seconds // 60)}m {int(total_seconds % 60)}s",
                    "note": "Actual time may vary based on composition complexity and hardware"
                }
            )

        except Exception as e:
            return ToolResult(
                success=False,
                message="Error estimating render time",
                error=str(e)
            )


# Tool definitions for MCP server registration
TOOL_DEFINITIONS = [
    {
        "name": "remotion_initialize_project",
        "description": "Initialize a new Remotion video project with recommended structure",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_name": {
                    "type": "string",
                    "description": "Name for the project directory",
                    "default": "video-project"
                }
            }
        }
    },
    {
        "name": "remotion_list_compositions",
        "description": "List all available video compositions in the Remotion project",
        "input_schema": {
            "type": "object",
            "properties": {
                "entry_point": {
                    "type": "string",
                    "description": "Path to the entry point file",
                    "default": "src/index.ts"
                }
            }
        }
    },
    {
        "name": "remotion_render_video",
        "description": "Render a Remotion composition to a video file (MP4, WebM, etc.)",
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
                    "default": "h264",
                    "description": "Video codec to use"
                },
                "crf": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 51,
                    "default": 23,
                    "description": "Quality setting (lower = better quality, larger file)"
                },
                "props": {
                    "type": "object",
                    "description": "Input props for the composition"
                }
            },
            "required": ["composition_id", "output_name"]
        }
    },
    {
        "name": "remotion_render_still",
        "description": "Render a single frame/thumbnail from a composition",
        "input_schema": {
            "type": "object",
            "properties": {
                "composition_id": {
                    "type": "string",
                    "description": "ID of the composition"
                },
                "output_name": {
                    "type": "string",
                    "description": "Output filename (without extension)"
                },
                "frame": {
                    "type": "integer",
                    "default": 0,
                    "description": "Frame number to render"
                },
                "image_format": {
                    "type": "string",
                    "enum": ["png", "jpeg", "pdf"],
                    "default": "png"
                }
            },
            "required": ["composition_id", "output_name"]
        }
    },
    {
        "name": "remotion_analyze_composition",
        "description": "Get detailed analysis of a composition (duration, dimensions, props)",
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
        "name": "remotion_validate_project",
        "description": "Validate the Remotion project setup and check for issues",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "remotion_list_assets",
        "description": "List available media assets (images, videos, audio, fonts)",
        "input_schema": {
            "type": "object",
            "properties": {
                "asset_type": {
                    "type": "string",
                    "enum": ["images", "videos", "audio", "fonts"],
                    "description": "Filter by asset type (optional)"
                }
            }
        }
    },
    {
        "name": "remotion_estimate_render_time",
        "description": "Estimate how long a video render will take",
        "input_schema": {
            "type": "object",
            "properties": {
                "composition_id": {
                    "type": "string",
                    "description": "ID of the composition"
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
