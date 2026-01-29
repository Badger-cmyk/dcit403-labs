

import asyncio
import os
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv() 
except ImportError:
    print("\n Warning: python-dotenv not installed!")
    print("Install it with: pip install python-dotenv")
    print("Falling back to system environment variables...\n")


class BasicBehaviour(CyclicBehaviour):
    """
    A simple cyclic behavior that executes periodically.
    """
    
    async def run(self):
        """
        Main behavior execution method.
        Runs continuously until the agent is stopped.
        """
        print(f"[{self.agent.jid}] Basic Agent is running...")
        print(f"[{self.agent.jid}] Agent is active and monitoring.")
        
        # Wait for 5 seconds before next cycle
        await asyncio.sleep(5)


class BasicSPADEAgent(Agent):
    """
    A basic SPADE agent demonstrating fundamental agent capabilities.
    """
    
    async def setup(self):
        """
        Agent setup method - called when agent starts.
        Initializes behaviors and agent state.
        """
        print(f"[{self.jid}] Agent starting...")
        print(f"[{self.jid}] Agent successfully initialized!")
        
        # Add the cyclic behavior to the agent
        behaviour = BasicBehaviour()
        self.add_behaviour(behaviour)


async def main():
    """
    Main function to create and run the SPADE agent.
    """
    print("=" * 60)
    print("Starting Basic SPADE Agent - Lab 1")
    print("=" * 60)
    
    # Get credentials from environment variables
    JID = os.getenv("AGENT_JID")
    PASSWORD = os.getenv("AGENT_PASSWORD")
    
    # Check if credentials are set
    if not JID or not PASSWORD:
        print("\n ERROR: Credentials not found!")
        print("\nPlease create a .env file with your credentials:")
        print("""
AGENT_JID=yourusername@xmpp.jp
AGENT_PASSWORD=yourpassword
""")
        print("\nSteps to fix:")
        print("1. Copy .env.example to .env")
        print("   Windows: copy .env.example .env")
        print("   Linux/Mac: cp .env.example .env")
        print("\n2. Edit .env and add your actual credentials")
        print("\n3. Make sure .env is in .gitignore")
        print("\n4. Run the script again")
        print("=" * 60)
        return
    
    print(f"\n✓ Credentials loaded from .env file")
    print(f"  JID: {JID}")
    print(f"  Password: {'*' * len(PASSWORD)}")
    
    # Create the agent instance
    agent = BasicSPADEAgent(JID, PASSWORD)
    
    # Start the agent
    await agent.start()
    print(f"\n[SYSTEM] Agent {JID} has been started successfully!")
    print("[SYSTEM] Agent is now running. Press Ctrl+C to stop.\n")
    
    # Keep the agent running
    try:
        await asyncio.sleep(30)
    except KeyboardInterrupt:
        print("\n[SYSTEM] Stopping agent...")
    
    # Stop the agent
    await agent.stop()
    print("[SYSTEM] Agent stopped successfully.")
    print("=" * 60)


if __name__ == "__main__":
    # Run the main async function
    asyncio.run(main())