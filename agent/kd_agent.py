import asyncio
import sys
import os
from pathlib import Path
from datetime import datetime, timedelta
from pydantic_ai import Agent
from dotenv import load_dotenv
from agent.tools import (
    get_articles_by_date_and_time,
    get_article_details
)

# Add project root to path for scrapers imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

# Load system prompt and format with dynamic dates
def load_system_prompt():
    """Load system prompt from txt file and fill in dynamic dates"""
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    day_before_yesterday = today - timedelta(days=2)

    today_str = today.strftime("%d/%m/%Y")
    yesterday_str = yesterday.strftime("%d/%m/%Y")
    day_before_yesterday_str = day_before_yesterday.strftime("%d/%m/%Y")

    prompt_path = Path(__file__).parent / "system_prompt.txt"
    with open(prompt_path, 'r', encoding='utf-8') as f:
        template = f.read()

    return template.format(
        today_str=today_str,
        yesterday_str=yesterday_str,
        day_before_yesterday_str=day_before_yesterday_str
    )

# LLM Configuration and Agent Initialization with system prompt
def create_agent():
    """Create and return a new agent instance"""
    return Agent("gemini-2.0-flash",
                 system_prompt=load_system_prompt(),
                 tools=[
                     get_articles_by_date_and_time,
                     get_article_details
                 ])

# Create agent instance (will be recreated if API key changes)
kd_agent = None
try:
    kd_agent = create_agent()
except Exception:
    # Agent creation will fail if API key is not set yet
    # This is expected on Streamlit Cloud before user enters key
    pass

async def main():
    """Main function to run the agent"""
    print("\n" + "="*70)
    print("🤖 Καλώς ήρθατε στον Βοηθό Άρθρων Κινήματος Δημοκρατίας")
    print("   Welcome to Kinima Dimokratias Article Assistant")
    print("="*70)
    print("\nΜπορώ να σας βοηθήσω να βρείτε άρθρα:")
    print("I can help you find articles:")
    print("  • By date (e.g., 'σημερινά άρθρα', 'yesterday's articles')")
    print("  • By time (e.g., 'articles from today before 14:00')")
    print("  • Get article details by ID or title")
    print("\nType 'exit' or 'έξοδος' to quit\n")
    
    # Main interaction loop - hardcoded directly
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            # Check for exit commands
            if user_input.lower() in ['exit', 'quit', 'bye', 'έξοδος', 'τέλος']:
                print("\nΑντίο! / Goodbye! 👋")
                break
            
            # Skip if empty
            if not user_input:
                continue
            
            # Show processing message
            print("\n🔍 Processing...")
            
            # Send to AI agent
            response = await kd_agent.run(user_input)
            
            # Display the result
            border = "-"*70
            print("\n" + border)
            # Extract the actual text from the response
            if hasattr(response, 'data'):
                print(response.data)
            elif hasattr(response, 'output'):
                print(response.output)
            else:
                print(str(response))
            print(border + "\n")

        except KeyboardInterrupt:
            print("\nΑντίο! / Goodbye! 👋")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again or rephrase your request.\n")

if __name__ == "__main__":
    asyncio.run(main())