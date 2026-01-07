"""
Remotion Video Agent - Streamlit Application

A beautiful, interactive UI for the AI-powered video generation agent.
"""

import streamlit as st
import asyncio
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List

# Import agent components
from agent.core import RemotionAgent, create_agent
from agent.config import AgentConfig, PRESETS, RenderSettings
from agent.tools import RemotionTools

# Page configuration
st.set_page_config(
    page_title="Remotion Video Agent",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://www.remotion.dev/docs",
        "Report a bug": "https://github.com/anthropics/claude-agent-sdk/issues",
        "About": "AI-powered video generation using Remotion and Claude"
    }
)

# Custom CSS
st.markdown("""
<style>
    /* Main container styling */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Chat message styling */
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }

    .chat-message.user {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }

    .chat-message.assistant {
        background-color: #f5f5f5;
        border-left: 4px solid #9c27b0;
    }

    .chat-message.tool {
        background-color: #fff3e0;
        border-left: 4px solid #ff9800;
        font-family: monospace;
        font-size: 0.9em;
    }

    .chat-message.error {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
    }

    /* Status indicators */
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        font-weight: bold;
    }

    .status-success {
        background-color: #c8e6c9;
        color: #2e7d32;
    }

    .status-error {
        background-color: #ffcdd2;
        color: #c62828;
    }

    .status-warning {
        background-color: #fff9c4;
        color: #f57f17;
    }

    /* Code blocks */
    .code-block {
        background-color: #1e1e1e;
        color: #d4d4d4;
        padding: 1rem;
        border-radius: 0.5rem;
        overflow-x: auto;
        font-family: 'Consolas', 'Monaco', monospace;
    }

    /* Sidebar styling */
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }

    /* Button styling */
    .stButton > button {
        width: 100%;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ============================================================================
# Session State Initialization
# ============================================================================

def init_session_state():
    """Initialize session state variables"""
    defaults = {
        "messages": [],
        "agent": None,
        "project_status": None,
        "current_render": None,
        "render_history": [],
        "show_settings": False,
        "selected_preset": "youtube",
        "custom_settings": {},
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_agent() -> Optional[RemotionAgent]:
    """Get or create the agent instance"""
    if st.session_state.agent is None:
        try:
            # Check for API key
            api_key = os.getenv("ANTHROPIC_API_KEY") or st.session_state.get("api_key")
            if not api_key:
                return None

            # Create agent with configuration
            project_dir = st.session_state.get("project_dir", "./video-templates")
            output_dir = st.session_state.get("output_dir", "./output")

            st.session_state.agent = create_agent(
                project_dir=project_dir,
                output_dir=output_dir,
            )
        except Exception as e:
            st.error(f"Failed to initialize agent: {str(e)}")
            return None

    return st.session_state.agent


# ============================================================================
# UI Components
# ============================================================================

def render_sidebar():
    """Render the sidebar with controls and settings"""
    with st.sidebar:
        st.title("🎬 Remotion Agent")
        st.markdown("---")

        # API Key configuration
        with st.expander("🔑 API Configuration", expanded=not os.getenv("ANTHROPIC_API_KEY")):
            api_key = st.text_input(
                "Anthropic API Key",
                type="password",
                value=st.session_state.get("api_key", ""),
                help="Enter your Anthropic API key"
            )
            if api_key:
                st.session_state.api_key = api_key
                os.environ["ANTHROPIC_API_KEY"] = api_key

            if os.getenv("ANTHROPIC_API_KEY"):
                st.success("API key configured")
            else:
                st.warning("API key required")

        # Project configuration
        with st.expander("📁 Project Settings", expanded=False):
            project_dir = st.text_input(
                "Project Directory",
                value=st.session_state.get("project_dir", "./video-templates"),
                help="Path to your Remotion project"
            )
            st.session_state.project_dir = project_dir

            output_dir = st.text_input(
                "Output Directory",
                value=st.session_state.get("output_dir", "./output"),
                help="Path for rendered videos"
            )
            st.session_state.output_dir = output_dir

            if st.button("Reset Agent", use_container_width=True):
                st.session_state.agent = None
                st.rerun()

        # Render presets
        with st.expander("🎛️ Render Settings", expanded=True):
            preset = st.selectbox(
                "Preset",
                options=list(PRESETS.keys()),
                index=list(PRESETS.keys()).index(st.session_state.selected_preset),
                help="Select a render preset"
            )
            st.session_state.selected_preset = preset

            if preset in PRESETS:
                settings = PRESETS[preset]
                st.caption(f"**Codec:** {settings.codec}")
                st.caption(f"**Resolution:** {settings.width}x{settings.height}")
                st.caption(f"**FPS:** {settings.fps}")
                st.caption(f"**Quality (CRF):** {settings.crf}")

            st.markdown("---")

            # Custom settings override
            st.subheader("Custom Overrides")

            custom_crf = st.slider(
                "Quality (CRF)",
                min_value=0,
                max_value=51,
                value=st.session_state.custom_settings.get("crf", 23),
                help="Lower = better quality, larger file"
            )
            st.session_state.custom_settings["crf"] = custom_crf

            custom_concurrency = st.slider(
                "Concurrency",
                min_value=1,
                max_value=16,
                value=st.session_state.custom_settings.get("concurrency", 4),
                help="Parallel render processes"
            )
            st.session_state.custom_settings["concurrency"] = custom_concurrency

        # Project status
        with st.expander("📊 Project Status", expanded=False):
            if st.button("Check Status", use_container_width=True):
                check_project_status()

            if st.session_state.project_status:
                status = st.session_state.project_status
                if status.get("project_valid"):
                    st.success("Project is valid")
                else:
                    st.error("Project has issues")

                if status.get("ffmpeg_installed"):
                    st.success(f"FFmpeg: {status.get('ffmpeg_version', 'Installed')[:50]}...")
                else:
                    st.error("FFmpeg not found")

        # Quick actions
        st.markdown("---")
        st.subheader("Quick Actions")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("📋 List Comps", use_container_width=True):
                add_quick_message("List all available compositions in my project")

        with col2:
            if st.button("🔍 Validate", use_container_width=True):
                add_quick_message("Validate my Remotion project setup")

        if st.button("🎨 Create Video", use_container_width=True):
            st.session_state.show_video_wizard = True

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            agent = get_agent()
            if agent:
                agent.clear_history()
            st.rerun()


def check_project_status():
    """Check and update project status"""
    agent = get_agent()
    if agent:
        with st.spinner("Checking project status..."):
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                status = loop.run_until_complete(agent.get_project_status())
                st.session_state.project_status = status
            except Exception as e:
                st.error(f"Error checking status: {str(e)}")


def add_quick_message(message: str):
    """Add a message to the chat from quick action"""
    st.session_state.messages.append({
        "role": "user",
        "content": message,
        "timestamp": datetime.now().isoformat()
    })
    st.session_state.pending_message = message


def render_chat_message(message: Dict[str, Any]):
    """Render a single chat message"""
    role = message.get("role", "assistant")
    content = message.get("content", "")
    msg_type = message.get("type", "text")

    if role == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(content)
    elif role == "assistant":
        with st.chat_message("assistant", avatar="🤖"):
            if msg_type == "tool_use":
                st.markdown(f"**Using tool:** `{message.get('data', {}).get('tool', 'unknown')}`")
                with st.expander("Tool Input"):
                    st.json(message.get("data", {}).get("input", {}))
            elif msg_type == "tool_result":
                data = message.get("data", {})
                if data.get("success"):
                    st.success(content)
                else:
                    st.error(content)
                with st.expander("Details"):
                    st.json(data)
            elif msg_type == "error":
                st.error(content)
            else:
                st.markdown(content)
    elif role == "system":
        with st.chat_message("assistant", avatar="ℹ️"):
            st.info(content)


def render_video_wizard():
    """Render the video creation wizard dialog"""
    with st.expander("🎬 Create New Video", expanded=True):
        st.markdown("### Describe Your Video")

        description = st.text_area(
            "Video Description",
            height=150,
            placeholder="""Describe the video you want to create. For example:

"Create a 30-second intro animation with:
- Company logo animation with scale and fade effects
- Animated text revealing the tagline
- Smooth gradient background transition
- Subtle particle effects"
""",
            help="Be as specific as possible about visual elements, timing, and effects"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            duration = st.number_input(
                "Duration (seconds)",
                min_value=1,
                max_value=300,
                value=30,
                help="Target video duration"
            )

        with col2:
            resolution = st.selectbox(
                "Resolution",
                options=["720p", "1080p", "4k", "square (1080x1080)", "story (1080x1920)"],
                index=1
            )

        with col3:
            style = st.selectbox(
                "Style",
                options=["professional", "playful", "minimal", "dramatic", "modern", "retro"],
                index=0
            )

        include_audio = st.checkbox("Include audio/music suggestions", value=False)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("✨ Generate Composition", type="primary", use_container_width=True):
                if description:
                    message = f"""Create a Remotion video composition:

**Description:** {description}

**Settings:**
- Duration: {duration} seconds
- Resolution: {resolution}
- Style: {style}
{'- Include audio sync recommendations' if include_audio else ''}

Please design and generate the complete composition code."""

                    st.session_state.messages.append({
                        "role": "user",
                        "content": message,
                        "timestamp": datetime.now().isoformat()
                    })
                    st.session_state.pending_message = message
                    st.session_state.show_video_wizard = False
                    st.rerun()
                else:
                    st.warning("Please describe your video first")

        with col2:
            if st.button("Cancel", use_container_width=True):
                st.session_state.show_video_wizard = False
                st.rerun()


def render_main_content():
    """Render the main chat interface"""
    st.title("🎬 Remotion Video Agent")
    st.markdown("*AI-powered video generation with Remotion*")

    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY") and not st.session_state.get("api_key"):
        st.warning("⚠️ Please configure your Anthropic API key in the sidebar to get started.")
        st.info("""
        **Getting Started:**
        1. Enter your Anthropic API key in the sidebar
        2. Configure your project directory (or use the default)
        3. Start chatting to create videos!

        **Example prompts:**
        - "Create a 30-second intro video with animated text"
        - "Design a YouTube thumbnail composition"
        - "Help me add smooth transitions between scenes"
        - "Render my composition with YouTube-optimized settings"
        """)
        return

    # Video wizard
    if st.session_state.get("show_video_wizard", False):
        render_video_wizard()
        st.markdown("---")

    # Chat container
    chat_container = st.container()

    with chat_container:
        # Display chat messages
        for message in st.session_state.messages:
            render_chat_message(message)

    # Chat input
    st.markdown("---")

    # Input area
    prompt = st.chat_input("Ask me to create videos, generate compositions, or help with Remotion...")

    # Handle pending message from quick actions
    if hasattr(st.session_state, "pending_message") and st.session_state.pending_message:
        prompt = st.session_state.pending_message
        st.session_state.pending_message = None

    if prompt:
        process_user_message(prompt)


def process_user_message(prompt: str):
    """Process a user message and get agent response"""
    # Add user message to chat
    if not any(m.get("content") == prompt and m.get("role") == "user"
               for m in st.session_state.messages[-1:]):
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now().isoformat()
        })

    # Get agent response
    agent = get_agent()
    if not agent:
        st.session_state.messages.append({
            "role": "system",
            "content": "Agent not available. Please check your API key configuration.",
            "type": "error"
        })
        st.rerun()
        return

    # Process with agent
    with st.spinner("Thinking..."):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            async def collect_responses():
                responses = []
                async for msg in agent.chat(prompt):
                    responses.append({
                        "role": "assistant",
                        "content": msg.content,
                        "type": msg.type,
                        "data": msg.data,
                        "timestamp": datetime.now().isoformat()
                    })
                return responses

            responses = loop.run_until_complete(collect_responses())

            # Add responses to messages
            for response in responses:
                st.session_state.messages.append(response)

        except Exception as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Error: {str(e)}",
                "type": "error",
                "timestamp": datetime.now().isoformat()
            })

    st.rerun()


# ============================================================================
# Help & Documentation Tab
# ============================================================================

def render_help_tab():
    """Render help and documentation"""
    st.markdown("""
    ## 🎬 Remotion Video Agent - Help

    ### What is this?

    This is an AI-powered agent that helps you create professional videos using
    [Remotion](https://www.remotion.dev/) - a framework for creating videos programmatically
    with React and TypeScript.

    ### What can it do?

    - **Design Compositions**: Describe your video idea and get complete code
    - **Generate Animations**: Create smooth, performant animations
    - **Add Effects**: Transitions, filters, particles, and more
    - **Handle Audio**: Integrate music, sound effects, and voiceovers
    - **Render Videos**: Export to MP4, WebM, GIF, and more
    - **Optimize Performance**: Get tips for faster rendering

    ### Example Prompts

    ```
    "Create a 30-second YouTube intro with animated logo and text"

    "Design a slideshow composition that takes an array of images"

    "Help me add a smooth fade transition between scenes"

    "Render my composition for Instagram Stories"

    "How can I sync animations to audio beats?"

    "Optimize my composition for faster rendering"
    ```

    ### Render Presets

    | Preset | Resolution | Use Case |
    |--------|------------|----------|
    | youtube | 1920x1080 | YouTube videos |
    | instagram_story | 1080x1920 | Instagram/TikTok stories |
    | instagram_post | 1080x1080 | Instagram posts |
    | twitter | 1280x720 | Twitter videos |
    | preview | 1280x720 | Quick preview renders |
    | high_quality | 1920x1080 @ 60fps | Premium output |

    ### Tips for Best Results

    1. **Be Specific**: Include details about colors, timing, and effects
    2. **Start Simple**: Build complexity gradually
    3. **Use Presets**: Select appropriate render presets for your platform
    4. **Preview First**: Use the preview preset for testing
    5. **Check Status**: Use the "Check Status" button to verify your setup

    ### Resources

    - [Remotion Documentation](https://www.remotion.dev/docs)
    - [Remotion GitHub](https://github.com/remotion-dev/remotion)
    - [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk)
    """)


# ============================================================================
# Main Application
# ============================================================================

def main():
    """Main application entry point"""
    init_session_state()

    # Create tabs
    tab1, tab2 = st.tabs(["💬 Chat", "❓ Help"])

    with tab1:
        render_main_content()

    with tab2:
        render_help_tab()

    # Render sidebar
    render_sidebar()


if __name__ == "__main__":
    main()
