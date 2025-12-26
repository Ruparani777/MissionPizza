"""
Pizza Ordering Agent

An AI-powered agent that processes natural language pizza orders and interacts
with the MCP server to place orders. Uses GPT-4 or Claude for understanding
user intent and managing the conversation.

Usage:
    from ordering_agent import PizzaOrderingAgent
    agent = PizzaOrderingAgent()
    response = await agent.process_order("I want a large Margherita")
"""

import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Order:
    """Represents a pizza order"""
    size: str
    pizza_type: str
    quantity: int = 1
    toppings: List[str] = None
    special_instructions: Optional[str] = None
    delivery_time: Optional[str] = None


@dataclass
class OrderResult:
    """Result of placing an order"""
    success: bool
    order_id: Optional[str] = None
    estimated_prep_time: Optional[int] = None
    total_price: Optional[float] = None
    error_message: Optional[str] = None


class MCPClient:
    """Client for interacting with MCP server"""
    
    def __init__(self, server_url: str = "http://localhost:8000"):
        self.server_url = server_url
    
    async def list_menu(self) -> List[Dict[str, Any]]:
        """Get available menu items"""
        # In a real implementation, this would call the MCP server
        # For now, return mock data
        return [
            {"name": "Margherita", "sizes": ["small", "medium", "large"], "base_price": 10},
            {"name": "Pepperoni", "sizes": ["small", "medium", "large"], "base_price": 12},
            {"name": "Vegetarian", "sizes": ["small", "medium", "large"], "base_price": 11},
            {"name": "Hawaiian", "sizes": ["small", "medium", "large"], "base_price": 13},
        ]
    
    async def place_order(self, order: Order) -> OrderResult:
        """Place an order via MCP server"""
        try:
            # Mock successful order placement
            order_id = f"ORD-{hash(str(order)) % 100000:05d}"
            prep_time = 25 + (5 if order.size == "large" else 0)
            
            # Calculate price based on size
            size_multiplier = {"small": 1.0, "medium": 1.3, "large": 1.6}
            base_price = 12  # Default base price
            total_price = base_price * size_multiplier.get(order.size, 1.0) * order.quantity
            
            logger.info(f"Order placed: {order_id}")
            
            return OrderResult(
                success=True,
                order_id=order_id,
                estimated_prep_time=prep_time,
                total_price=total_price
            )
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return OrderResult(
                success=False,
                error_message=str(e)
            )
    
    async def track_order(self, order_id: str) -> Dict[str, Any]:
        """Track order status"""
        return {
            "order_id": order_id,
            "status": "preparing",
            "estimated_completion": "25 minutes"
        }


class PizzaOrderingAgent:
    """AI agent for processing pizza orders"""
    
    def __init__(self, use_claude: bool = False, mock_mode: bool = True):
        self.use_claude = use_claude
        self.mock_mode = mock_mode
        
        if not mock_mode:
            if use_claude:
                self.client = AsyncAnthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            else:
                self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        else:
            self.client = None  # No client needed in mock mode
        
        self.mcp_client = MCPClient()
        self.conversation_history = []
        self.current_order = None
    
    async def process_order(self, user_input: str) -> str:
        """Process a natural language order request"""
        logger.info(f"Processing order: {user_input}")
        
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Get menu for context
        menu = await self.mcp_client.list_menu()
        
        # Create system prompt
        system_prompt = self._create_system_prompt(menu)
        
        # Get AI response
        if self.use_claude:
            response = await self._call_claude(system_prompt)
        else:
            response = await self._call_openai(system_prompt)
        
        # Parse and execute order if ready
        if self._should_place_order(response):
            order = self._extract_order(response)
            if order:
                result = await self.mcp_client.place_order(order)
                if result.success:
                    # Notify scheduling agent via A2A
                    await self._notify_scheduling_agent(order, result)
                    
                    response += f"\n\n✅ Order #{result.order_id} placed successfully!"
                    response += f"\nEstimated prep time: {result.estimated_prep_time} minutes"
                    response += f"\nTotal: ${result.total_price:.2f}"
                    response += f"\n\n📅 Coordinating delivery schedule..."
                else:
                    response += f"\n\n❌ Error: {result.error_message}"
        
        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })
        
        return response
    
    def _create_system_prompt(self, menu: List[Dict]) -> str:
        """Create system prompt with menu context"""
        menu_str = "\n".join([
            f"- {item['name']}: Available in {', '.join(item['sizes'])}"
            for item in menu
        ])
        
        return f"""You are a helpful pizza ordering assistant. You help customers order pizzas naturally.

Available Menu:
{menu_str}

Instructions:
1. Be friendly and conversational
2. Extract order details: size, pizza type, quantity, delivery time
3. Ask clarifying questions if details are missing
4. Validate orders against the menu
5. When you have all details, indicate "READY_TO_ORDER" in your response
6. Format order details as JSON in your response

Example order JSON:
{{
    "size": "large",
    "pizza_type": "Margherita",
    "quantity": 1,
    "delivery_time": "7:00 PM"
}}

Be concise but friendly. Don't use excessive emojis."""
    
    async def _call_openai(self, system_prompt: str) -> str:
        """Mock OpenAI API call for testing without credits"""
        # Mock responses for testing
        last_user_message = self.conversation_history[-1]["content"] if self.conversation_history else ""
        
        if "margherita" in last_user_message.lower():
            return "I'd be happy to help you order a large Margherita pizza! That sounds delicious. READY_TO_ORDER\n\nOrder Details:\n{\n    \"size\": \"large\",\n    \"pizza_type\": \"Margherita\",\n    \"quantity\": 1,\n    \"delivery_time\": \"7:00 PM\"\n}"
        elif "pepperoni" in last_user_message.lower():
            return "Great choice! A large pepperoni pizza is always a favorite. READY_TO_ORDER\n\nOrder Details:\n{\n    \"size\": \"large\",\n    \"pizza_type\": \"Pepperoni\",\n    \"quantity\": 1,\n    \"delivery_time\": \"ASAP\"\n}"
        elif "vegetarian" in last_user_message.lower():
            return "Perfect! Our vegetarian pizza is loaded with fresh veggies. READY_TO_ORDER\n\nOrder Details:\n{\n    \"size\": \"medium\",\n    \"pizza_type\": \"Vegetarian\",\n    \"quantity\": 1,\n    \"delivery_time\": \"6:30 PM\"\n}"
        elif "menu" in last_user_message.lower() or "what" in last_user_message.lower():
            return "We have several delicious pizzas: Margherita (classic tomato and mozzarella), Pepperoni (spicy pepperoni), Vegetarian (loaded with veggies), and Hawaiian (ham and pineapple). All available in small, medium, and large sizes!"
        elif "two" in last_user_message.lower() or "multiple" in last_user_message.lower():
            return "I'd be happy to help with multiple pizzas! Could you tell me what types and sizes you'd like?"
        else:
            return "I'm here to help you order pizzas! What would you like to order today?"
    
    async def _call_claude(self, system_prompt: str) -> str:
        """Mock Claude API call for testing without credits"""
        return await self._call_openai(system_prompt)  # Use same mock responses
    
    def _should_place_order(self, response: str) -> bool:
        """Check if agent is ready to place order"""
        return "READY_TO_ORDER" in response.upper()
    
    def _extract_order(self, response: str) -> Optional[Order]:
        """Extract order details from response"""
        try:
            # Look for JSON in response
            start = response.find('{')
            end = response.rfind('}') + 1
            if start != -1 and end > start:
                order_json = json.loads(response[start:end])
                return Order(
                    size=order_json.get('size', 'medium'),
                    pizza_type=order_json.get('pizza_type', 'Margherita'),
                    quantity=order_json.get('quantity', 1),
                    delivery_time=order_json.get('delivery_time')
                )
        except Exception as e:
            logger.error(f"Error extracting order: {e}")
        
        return None
    
    async def _notify_scheduling_agent(self, order: Order, result: OrderResult):
        """Send order details to scheduling agent via A2A protocol"""
        from .a2a_protocol import A2AClient
        
        a2a_client = A2AClient()
        message = {
            "type": "order_placed",
            "order_id": result.order_id,
            "delivery_time": order.delivery_time,
            "prep_time": result.estimated_prep_time
        }
        
        try:
            await a2a_client.send_message("scheduling_agent", message, message_type="order_placed")
            logger.info("Notified scheduling agent")
        except Exception as e:
            logger.error(f"Failed to notify scheduling agent: {e}")
    
    def reset(self):
        """Reset conversation state"""
        self.conversation_history = []
        self.current_order = None


async def demo():
    """Demo the ordering agent"""
    agent = PizzaOrderingAgent(use_claude=True)
    
    test_orders = [
        "I'd like to order a large Margherita pizza",
        "Make that two pizzas",
        "Can I get it delivered at 7pm?",
    ]
    
    print("=== Pizza Ordering Agent Demo ===\n")
    
    for user_input in test_orders:
        print(f"User: {user_input}")
        response = await agent.process_order(user_input)
        print(f"Agent: {response}\n")
        await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(demo())