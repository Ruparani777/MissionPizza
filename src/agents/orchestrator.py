"""
Agent Orchestrator

Coordinates the pizza ordering and scheduling agents, managing the complete
workflow from user input to delivery scheduling.

Usage:
    python orchestrator.py
    
    Or for interactive mode:
    python orchestrator.py --interactive
"""

import asyncio
import argparse
import logging
from typing import Dict, Any
import sys

from .ordering_agent import PizzaOrderingAgent
from .scheduling_agent import SchedulingAgent
from .a2a_protocol import A2AServer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PizzaOrchestrator:
    """Main orchestrator for the pizza ordering system"""
    
    def __init__(self, use_claude: bool = True, mock_mode: bool = True):
        self.ordering_agent = PizzaOrderingAgent(use_claude=use_claude, mock_mode=mock_mode)
        self.scheduling_agent = SchedulingAgent()
        self.scheduling_server = None
    
    async def initialize(self):
        """Initialize the orchestrator and start agents"""
        logger.info("Initializing Pizza Orchestrator...")
        
        # Start scheduling agent server
        self.scheduling_server = A2AServer("scheduling_agent")
        self.scheduling_server.register_handler(
            "order_placed",
            self.scheduling_agent.handle_order_notification
        )
        
        # Start server in background
        asyncio.create_task(self.scheduling_server.start())
        
        # Give server time to start
        await asyncio.sleep(0.5)
        
        logger.info("✅ Orchestrator initialized successfully")
    
    async def process_order(self, user_input: str) -> str:
        """
        Process a complete order from user input through to delivery scheduling
        
        Args:
            user_input: Natural language order from user
            
        Returns:
            Response message to display to user
        """
        logger.info(f"Processing order: {user_input}")
        
        try:
            # Step 1: Process order with ordering agent
            response = await self.ordering_agent.process_order(user_input)
            
            # The ordering agent handles A2A communication with scheduling agent
            # internally when order is placed
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing order: {e}")
            return f"Sorry, I encountered an error processing your order: {str(e)}"
    
    async def shutdown(self):
        """Shutdown the orchestrator"""
        logger.info("Shutting down orchestrator...")
        if self.scheduling_server:
            self.scheduling_server.stop()
        logger.info("Orchestrator shutdown complete")


async def interactive_mode(orchestrator: PizzaOrchestrator):
    """Run in interactive mode for testing"""
    print("=" * 60)
    print("🍕 PIZZA ORDERING SYSTEM - Interactive Mode")
    print("=" * 60)
    print("\nWelcome! I can help you order pizzas.")
    print("Type 'quit' or 'exit' to end the session.\n")
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("\nThank you for ordering! Goodbye! 👋")
                break
            
            # Process order
            print("\n🤖 Agent: ", end="", flush=True)
            response = await orchestrator.process_order(user_input)
            print(response)
            print()
            
        except KeyboardInterrupt:
            print("\n\nInterrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


async def demo_mode(orchestrator: PizzaOrchestrator):
    """Run automated demo"""
    print("=" * 60)
    print("🍕 PIZZA ORDERING SYSTEM - Demo Mode")
    print("=" * 60)
    print()
    
    # Initialize the orchestrator (start scheduling server)
    await orchestrator.initialize()
    
    demo_conversations = [
        {
            "description": "Simple single pizza order",
            "inputs": [
                "I'd like to order a large Margherita pizza",
                "Make it for delivery at 7pm",
            ]
        },
        {
            "description": "Multi-pizza order with specific time",
            "inputs": [
                "I need two pizzas for tonight",
                "One large pepperoni and one medium vegetarian",
                "Can you deliver at 6:30 PM?",
            ]
        },
        {
            "description": "Order with questions",
            "inputs": [
                "What pizzas do you have?",
                "I'll take a large Margherita",
                "Yes, deliver as soon as possible",
            ]
        }
    ]
    
    for i, conversation in enumerate(demo_conversations, 1):
        print(f"\n{'='*60}")
        print(f"Demo Scenario {i}: {conversation['description']}")
        print('='*60)
        
        # Reset agent state for new conversation
        orchestrator.ordering_agent.reset()
        
        for user_input in conversation['inputs']:
            print(f"\n👤 User: {user_input}")
            await asyncio.sleep(1)  # Simulate thinking time
            
            response = await orchestrator.process_order(user_input)
            print(f"\n🤖 Agent: {response}")
            
            await asyncio.sleep(2)  # Pause between interactions
        
        print(f"\n{'='*60}")
        print("Scenario complete!")
        await asyncio.sleep(3)
    
    print("\n" + "="*60)
    print("🎉 Demo Complete!")
    print("="*60)


async def main():
    parser = argparse.ArgumentParser(
        description='Pizza Ordering System Orchestrator'
    )
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Run in interactive mode'
    )
    parser.add_argument(
        '--claude',
        action='store_true',
        help='Use Claude instead of GPT-4'
    )
    parser.add_argument(
        '--real-api',
        action='store_true',
        help='Use real API calls (requires API keys with credits)'
    )
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run automated demo'
    )
    
    args = parser.parse_args()
    
    # Create orchestrator
    orchestrator = PizzaOrchestrator(use_claude=args.claude, mock_mode=not args.real_api)
    
    try:
        # Initialize
        await orchestrator.initialize()
        
        # Run appropriate mode
        if args.interactive:
            await interactive_mode(orchestrator)
        elif args.demo:
            await demo_mode(orchestrator)
        else:
            # Default to demo mode
            print("No mode specified. Running demo mode.")
            print("Use --interactive for interactive mode\n")
            await demo_mode(orchestrator)
    
    except KeyboardInterrupt:
        print("\nShutting down...")
    
    finally:
        await orchestrator.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)