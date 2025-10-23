import streamlit as st
import asyncio
from pathlib import Path
import sys
from datetime import datetime
import base64
import json
from collections.abc import AsyncIterable

# Add parent directory to path so we can import agent
sys.path.append(str(Path(__file__).parent))

# Import the AI agent creator function
from agent.kd_agent import create_agent
from dotenv import load_dotenv
import nest_asyncio
nest_asyncio.apply()

# Import Pydantic AI events
try:
    from pydantic_ai.messages import (
        AgentStreamEvent,
        FunctionToolCallEvent,
        FunctionToolResultEvent,
        PartDeltaEvent,
        PartStartEvent,
    )
    from pydantic_ai import RunContext
except ImportError:
    # Fallback if specific event types aren't available
    AgentStreamEvent = object
    FunctionToolCallEvent = object
    FunctionToolResultEvent = object
    PartDeltaEvent = object
    PartStartEvent = object
    RunContext = object

# Load environment variables
load_dotenv()
import os

# Page configuration
st.set_page_config(
    page_title="KD Articles Chat Assistant",
    page_icon="💬",
    layout="wide"
)

# API Key input in sidebar
with st.sidebar:
    st.header("⚙️ Configuration")

    # Get API key from user input or environment
    api_key_input = st.text_input(
        "Gemini API Key",
        type="password",
        help="Enter your Google Gemini API key. Get one at https://makersuite.google.com/app/apikey",
        value=os.getenv("GEMINI_API_KEY", "")
    )

    if api_key_input:
        os.environ["GEMINI_API_KEY"] = api_key_input
        st.success("✅ API Key configured!")
    else:
        st.warning("⚠️ Please enter your Gemini API key to use the assistant.")

    st.markdown("---")
    st.markdown("### About")
    st.markdown("AI-powered assistant for Kinima Dimokratias articles.")
    st.markdown("[Get API Key](https://makersuite.google.com/app/apikey)")

# Function to convert image to base64
@st.cache_data
def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except Exception:
        return None

# Get base64 of logo
logo_image = get_base64_image("images/kd_logo.jpg")

# Custom CSS with wallpaper background
if logo_image:
    st.markdown(f"""
    <style>
        /* Main app with wallpaper background */
        .stApp {{
            background-image: url(data:image/jpeg;base64,{logo_image});
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        
        /* MAIN CONTENT CONTAINER POSITIONING */
        /* CENTER THE CONTENT WITH MARGINS FROM BOTH SIDES */
        .block-container {{
            max-width: 1400px !important;
            padding-left: 5rem !important;
            padding-right: 5rem !important;
            padding-top: 2rem !important;
            padding-bottom: 2rem !important;
            margin-left: auto !important;
            margin-right: auto !important;
        }}

        /* Add white background to content area */
        .element-container, .stMarkdown, .stChatMessage {{
            background-color: rgba(255, 255, 255, 0.9);
            border-radius: 10px;
        }}
        
        /* Sidebar styling with transparency */
        .css-1d391kg, .css-1oe5cao {{
            background-color: rgba(107, 70, 193, 0.95) !important;
            color: #FFFFFF;
        }}
        
        /* Chat messages with stronger background */
        .stChatMessage {{
            background-color: rgba(255, 255, 255, 0.95);
            border: 1px solid #6B46C1;
            border-radius: 10px;
            margin: 0.5rem 0;
            padding: 1rem;
        }}
        
        /* Limit chat area height */
        .element-container:has(.stChatMessage) {{
            max-height: 60vh;
            overflow-y: auto;
        }}
        
        /* Headers */
        h1, h2, h3 {{
            color: #6B46C1 !important;
            text-align: center;
        }}
        
        /* Input box styling */
        .stTextInput > div > div > input {{
            background-color: rgba(255, 255, 255, 0.95);
            border: 2px solid #6B46C1;
        }}
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
        /* Fallback styling if logo doesn't load */
        .stApp {{
            background-color: #F0F0F0;
        }}
    </style>
    """, unsafe_allow_html=True)

# Title
st.title("Kinima Dimokratias Assistant")
st.caption("Ask me about articles in Greek or English")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I can help you find articles from Kinima Dimokratias. Ask me anything!"}
    ]

# Initialize tool events tracking
if "event_history" not in st.session_state:
    st.session_state.event_history = []

if "current_query_events" not in st.session_state:
    st.session_state.current_query_events = []

# Helper function to display processing steps
def display_processing_steps(steps_list):
    """Display processing steps for a message"""
    if not steps_list:
        return

    with st.expander("🔍 Processing Steps", expanded=False):
        for evt in steps_list:
            if evt["type"] == "tool_call":
                # Use dynamic description - all on one line
                args_str = json.dumps(evt['args'], ensure_ascii=False)
                tool_name = evt['tool_name']

                if tool_name == "search_articles_by_topic":
                    query = evt['args'].get("query", "unknown")
                    description = f"🔧 Calling tool: **{tool_name}** → Searching for articles that match: **{query}** {args_str}"
                elif tool_name == "get_articles_by_date_and_time":
                    date = evt['args'].get("date_str", "unknown")
                    time = evt['args'].get("time_str")
                    if time:
                        description = f"🔧 Calling tool: **{tool_name}** → Getting articles from **{date}** at **{time}** {args_str}"
                    else:
                        description = f"🔧 Calling tool: **{tool_name}** → Getting articles from **{date}** {args_str}"
                elif tool_name == "get_article_details":
                    identifier = evt['args'].get("identifier", "unknown")
                    description = f"🔧 Calling tool: **{tool_name}** → Getting details for article: **{identifier}** {args_str}"
                else:
                    description = f"🔧 Calling tool: **{tool_name}** {args_str}"

                st.markdown(description)
                st.markdown("")

            elif evt["type"] == "tool_result":
                # Count results if it's a list - all on one line
                result_text = "✅ Tool completed"
                try:
                    content = evt['content']
                    if content.startswith('[') and 'kinimadimokratias.gr' in content:
                        count = content.count('kinimadimokratias.gr')
                        result_text = f"✅ Tool completed → Found {count} articles"
                except Exception:
                    pass

                st.markdown(result_text)
                st.markdown("")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        # Show processing steps if this is an assistant message with steps
        if message["role"] == "assistant" and message.get("steps"):
            display_processing_steps(message["steps"])

        # Show the message content
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask about articles..."):
    # Check if API key is provided
    if not api_key_input:
        st.error("⚠️ Please enter your Gemini API key in the sidebar to use the assistant.")
        st.stop()

    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate and display assistant response
    with st.chat_message("assistant"):
        # Create placeholder for step-by-step display above the response
        steps_placeholder = st.empty()

        # Create placeholder for streaming response
        text_placeholder = st.empty()

        # Reset current events for this conversation
        st.session_state.current_query_events = []
        
        # Helper function to format tool call description
        def format_tool_description(tool_name: str, args: dict) -> str:
            """Generate human-readable description based on tool name and arguments"""
            args_str = json.dumps(args, ensure_ascii=False)

            if tool_name == "search_articles_by_topic":
                query = args.get("query", "unknown")
                return f"🔧 Calling tool: **{tool_name}** → **\"{query}\"**"
            elif tool_name == "get_articles_by_date_and_time":
                date = args.get("date_str", "unknown")
                time = args.get("time_str")
                if time:
                    return f"🔧 Calling tool: **{tool_name}** → Getting articles from **{date}** at **{time}** {args_str}"
                else:
                    return f"🔧 Calling tool: **{tool_name}** → Getting articles from **{date}** {args_str}"
            elif tool_name == "get_article_details":
                identifier = args.get("identifier", "unknown")
                return f"🔧 Calling tool: **{tool_name}** → Getting details for article: **{identifier}** {args_str}"
            else:
                # Fallback for any unknown tools
                return f"🔧 Calling tool: **{tool_name}** {args_str}"

        # Shared function to update live steps display (prevents duplication)
        def update_live_steps_display():
            """Update the live processing steps display"""
            with steps_placeholder.container():
                with st.expander("🔍 Processing Steps", expanded=True):
                    for evt in st.session_state.current_query_events:
                        if evt["type"] == "tool_call":
                            # Show tool call with running spinner
                            description = format_tool_description(evt['tool_name'], evt['args'])
                            # Check if this tool has completed yet
                            tool_id = evt.get('tool_call_id')
                            has_result = any(e["type"] == "tool_result" and e.get("tool_call_id") == tool_id
                                           for e in st.session_state.current_query_events)

                            if has_result:
                                st.markdown(description)
                            else:
                                # Show with spinner emoji for running tools
                                st.markdown(f"{description} ⏳ **Running...**")
                            st.markdown("")
                        elif evt["type"] == "tool_result":
                            # Count results if it's a list
                            result_text = "✅ Tool succeeded"
                            try:
                                content = evt['content']
                                if content.startswith('[') and 'kinimadimokratias.gr' in content:
                                    count = content.count('kinimadimokratias.gr')
                                    result_text = f"✅ Tool succeeded → Found {count} articles"
                            except Exception:
                                pass
                            st.markdown(result_text)
                            st.markdown("")

        # Event handler using pure Pydantic AI event system
        async def handle_events(
            ctx: RunContext,
            event_stream: AsyncIterable[AgentStreamEvent],
        ):
            step_counter = 0

            async for event in event_stream:
                # Print raw event data to terminal for debugging
                print(f"PYDANTIC_AI_EVENT: {type(event).__name__}")
                print(f"EVENT_DATA: {event}")

                # Add timestamp to event
                timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]  # HH:MM:SS.mmm

                if isinstance(event, FunctionToolCallEvent):
                    step_counter += 1

                    # Store for history
                    tool_event = {
                        "type": "tool_call",
                        "tool_name": event.part.tool_name,
                        "args": event.part.args,
                        "tool_call_id": getattr(event.part, 'tool_call_id', None),
                        "timestamp": timestamp,
                        "step": step_counter
                    }
                    st.session_state.current_query_events.append(tool_event)

                    # Update the live display (shared function for both events)
                    update_live_steps_display()

                elif isinstance(event, FunctionToolResultEvent):
                    step_counter += 1

                    # Store result
                    result_event = {
                        "type": "tool_result",
                        "tool_call_id": event.tool_call_id,
                        "content": str(event.result.content),
                        "timestamp": timestamp,
                        "step": step_counter
                    }
                    st.session_state.current_query_events.append(result_event)

                    # Update the live display (shared function for both events)
                    update_live_steps_display()

                elif isinstance(event, PartStartEvent):
                    # Agent starting to generate response
                    print(f"PART_START: {event}")

                elif isinstance(event, PartDeltaEvent):
                    # Response text streaming (don't log to avoid spam)
                    print(f"PART_DELTA: {event}")

                else:
                    # Other events
                    print(f"OTHER_EVENT: {type(event).__name__} - {event}")

        with st.spinner("⏳ Generating response... (Check tool execution events above!)"):
            # Create agent with current API key
            kd_agent = create_agent()

            # Get complete response without streaming text
            async def get_complete_response():
                try:
                    # Use regular run (not run_stream) - tool events still visible via event_stream_handler
                    result = await kd_agent.run(
                        prompt,
                        event_stream_handler=handle_events
                    )
                    response_text = result.output if hasattr(result, 'output') else str(result)
                    return response_text

                except Exception as e:
                    # Fallback error handling
                    result = await kd_agent.run(
                        prompt,
                        event_stream_handler=handle_events
                    )
                    response_text = result.output if hasattr(result, 'output') else str(result)
                    return response_text

            # Get the response
            response = asyncio.run(get_complete_response())

            # Display the complete response once
            text_placeholder.markdown(response)
            
            # Check if response looks like a list of articles and format it
            if response.startswith("[") and response.endswith("]"):
                try:
                    import ast
                    articles_list = ast.literal_eval(response)
                    if isinstance(articles_list, list):
                        response = "\n\n".join(articles_list)
                        text_placeholder.markdown(response)
                except Exception:
                    pass
            
            # Save events to history and reset current events
            if st.session_state.current_query_events:
                st.session_state.event_history.append(st.session_state.current_query_events.copy())

            # Add to chat history with processing steps
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "steps": st.session_state.current_query_events.copy()  # Save steps with this message
            })

            # Reset current events for next query
            st.session_state.current_query_events = []