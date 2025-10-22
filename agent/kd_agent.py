import asyncio
import sys
import os
from pydantic_ai import Agent
from dotenv import load_dotenv
from agent.system_prompt import get_system_prompt
from agent.tools import (
    get_articles_by_date_and_time,
    get_article_details
)

# Add project root to path for scrapers imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

# LLM Configuration and Agent Initialization with system prompt
kd_agent = Agent("gemini-2.0-flash",
              system_prompt=get_system_prompt(),
              tools=[
                  get_articles_by_date_and_time,
                  get_article_details
              ])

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