# 🎬 Remotion Video Agent

An AI-powered video generation agent using the Claude Agent SDK, Streamlit, and Remotion. Create professional videos programmatically with natural language instructions.

## Features

- **🤖 AI-Powered Generation**: Describe your video in natural language, get complete Remotion code
- **🎨 Rich Skills Library**: Comprehensive knowledge of compositions, animations, audio, effects, and rendering
- **🔧 Custom Tools**: Specialized tools for project management, rendering, and optimization
- **💬 Interactive UI**: Beautiful Streamlit interface with chat history and progress tracking
- **📦 Sample Templates**: Ready-to-use video compositions for common use cases

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- FFmpeg (for rendering)
- Anthropic API key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-repo/remotion-agent.git
   cd remotion-agent
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Remotion dependencies**
   ```bash
   cd video-templates
   npm install
   cd ..
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

## Project Structure

```
remotion-agent/
├── agent/                    # Core agent implementation
│   ├── __init__.py
│   ├── core.py              # Main agent class
│   ├── tools.py             # Custom MCP tools
│   └── config.py            # Configuration management
├── .claude/
│   ├── skills/              # Remotion expertise
│   │   ├── remotion-compositions/
│   │   ├── remotion-animations/
│   │   ├── remotion-audio/
│   │   ├── remotion-effects/
│   │   ├── remotion-rendering/
│   │   └── remotion-performance/
│   ├── agents/              # Subagent definitions
│   │   ├── composer.md
│   │   ├── renderer.md
│   │   └── optimizer.md
│   └── settings.json        # Claude settings
├── video-templates/         # Remotion project
│   ├── src/
│   │   ├── compositions/    # Sample compositions
│   │   ├── components/      # Reusable components
│   │   └── Root.tsx         # Composition registry
│   ├── package.json
│   └── remotion.config.ts
├── app.py                   # Streamlit application
├── requirements.txt
└── README.md
```

## Usage

### Chat Interface

Use natural language to interact with the agent:

```
"Create a 30-second YouTube intro with animated logo"
"Design a slideshow that shows 5 images with fade transitions"
"Help me add a particle effect to my video background"
"Render my composition with high quality settings for YouTube"
```

### Quick Actions

- **List Compositions**: View all available video templates
- **Validate Project**: Check project setup and dependencies
- **Create Video**: Open the video creation wizard

### Render Presets

| Preset | Resolution | Use Case |
|--------|------------|----------|
| youtube | 1920x1080 | YouTube videos |
| instagram_story | 1080x1920 | Instagram/TikTok stories |
| instagram_post | 1080x1080 | Instagram posts |
| twitter | 1280x720 | Twitter videos |
| preview | 1280x720 | Quick preview renders |
| high_quality | 1920x1080 @60fps | Premium output |

## Sample Compositions

The project includes ready-to-use compositions:

1. **IntroAnimation** - Professional video intro with animated title
2. **TextReveal** - Multiple text animation styles (fade, slide, typewriter, wave, bounce)
3. **Slideshow** - Image slideshow with transitions
4. **LogoAnimation** - Animated logo reveal (scale, slide, rotate, glitch, particles)
5. **ParticleBackground** - Animated particle system
6. **Thumbnail** - Static thumbnail generator (modern, bold, minimal, playful styles)

## Skills Reference

The agent has access to comprehensive Remotion knowledge:

### Compositions
- Structure and registration
- Props and validation with Zod
- Dynamic duration calculation
- Still image generation

### Animations
- `interpolate()` for smooth transitions
- `spring()` for physics-based motion
- Easing functions and curves
- Staggered animations

### Audio
- Audio component usage
- Volume control and ducking
- Audio visualization
- TTS integration

### Effects
- Transitions (fade, slide, wipe, zoom)
- CSS filters and color grading
- Text effects (typewriter, glitch)
- Particle systems

### Rendering
- Codec selection and configuration
- Quality optimization
- Progress tracking
- Cloud rendering with Lambda

### Performance
- Offthreading patterns
- Asset optimization
- Memory management
- Render time reduction

## API Reference

### RemotionAgent

```python
from agent import RemotionAgent, create_agent

# Create agent
agent = create_agent(
    project_dir="./video-templates",
    output_dir="./output"
)

# Chat with the agent
async for message in agent.chat("Create a video intro"):
    print(message.content)

# Generate composition
async for message in agent.generate_composition(
    description="A 30-second intro with animated logo",
    duration_seconds=30,
    resolution="1080p"
):
    print(message.content)

# Render video
async for message in agent.render_video(
    composition_id="IntroAnimation",
    output_name="my-intro",
    preset="youtube"
):
    print(message.content)
```

### RemotionTools

```python
from agent import RemotionTools

tools = RemotionTools(
    project_dir="./video-templates",
    output_dir="./output"
)

# List compositions
result = await tools.list_compositions()

# Render video
result = await tools.render_video(
    composition_id="IntroAnimation",
    output_name="my-video",
    codec="h264",
    crf=23
)

# Validate project
result = await tools.validate_project()
```

## Configuration

### Environment Variables

```bash
ANTHROPIC_API_KEY=your_api_key    # Required
REMOTION_PROJECT_DIR=./video-templates
OUTPUT_DIR=./output
DEFAULT_CODEC=h264
DEFAULT_CRF=23
DEFAULT_FPS=30
RENDER_CONCURRENCY=4
```

### Custom Render Settings

```python
from agent.config import RenderSettings, PRESETS

# Use preset
settings = PRESETS["youtube"]

# Custom settings
custom = RenderSettings(
    codec="h264",
    crf=18,
    fps=60,
    width=1920,
    height=1080,
    concurrency=4
)
```

## Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black agent/ app.py
ruff check agent/ app.py
```

### Adding New Compositions

1. Create composition in `video-templates/src/compositions/`
2. Define Zod schema for props
3. Register in `video-templates/src/Root.tsx`
4. Test with `npx remotion preview`

## Contributing

Contributions are welcome! Please read our contributing guidelines and submit pull requests.

## License

MIT License - see LICENSE file for details.

## Resources

- [Remotion Documentation](https://www.remotion.dev/docs)
- [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk)
- [Streamlit Documentation](https://docs.streamlit.io/)
