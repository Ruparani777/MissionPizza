"""
Scheduling Agent

Coordinates pizza delivery scheduling by receiving order details from the ordering
agent via A2A protocol and creating calendar events using an external MCP server
(Google Calendar).

Usage:
    from scheduling_agent import SchedulingAgent
    agent = SchedulingAgent()
    await agent.start()
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CalendarMCPClient:
    """Client for interacting with Google Calendar MCP server"""
    
    def __init__(self, calendar_mcp_url: str = None):
        self.calendar_mcp_url = calendar_mcp_url or os.getenv(
            "CALENDAR_MCP_URL",
            "http://localhost:8001"
        )
    
    async def create_event(
        self,
        title: str,
        start_time: datetime,
        end_time: datetime,
        description: str = ""
    ) -> Dict[str, Any]:
        """Create a calendar event"""
        # In a real implementation, this would call the Calendar MCP server
        # For now, mock the response
        event_id = f"evt_{hash(title) % 100000:05d}"
        
        logger.info(f"Creating calendar event: {title} at {start_time}")
        
        return {
            "event_id": event_id,
            "title": title,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "calendar_link": f"https://calendar.google.com/event?eid={event_id}",
            "status": "confirmed"
        }
    
    async def check_availability(self, start_time: datetime, end_time: datetime) -> bool:
        """Check if time slot is available"""
        # Mock availability check
        # In real implementation, query calendar for conflicts
        return True
    
    async def update_event(self, event_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing calendar event"""
        logger.info(f"Updating calendar event: {event_id}")
        return {"event_id": event_id, "status": "updated", **updates}


class SchedulingAgent:
    """AI agent for coordinating delivery scheduling"""
    
    def __init__(self):
        self.calendar_client = CalendarMCPClient()
        self.pending_orders = {}
        self.scheduled_deliveries = {}
    
    async def handle_order_notification(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle order notification from ordering agent"""
        logger.info(f"Received order notification: {message}")
        
        order_id = message.get("order_id")
        delivery_time_str = message.get("delivery_time")
        prep_time = message.get("prep_time", 25)
        
        # Calculate delivery time
        if delivery_time_str:
            delivery_time = self._parse_time(delivery_time_str)
        else:
            # Default to current time + prep time + 10 min buffer
            delivery_time = datetime.now() + timedelta(minutes=prep_time + 10)
        
        # Check availability
        end_time = delivery_time + timedelta(minutes=15)  # 15 min delivery window
        available = await self.calendar_client.check_availability(delivery_time, end_time)
        
        if not available:
            # Find alternative time
            logger.warning("Requested time not available, finding alternative")
            delivery_time = await self._find_alternative_time(delivery_time)
        
        # Create calendar event
        event = await self._create_delivery_event(order_id, delivery_time, prep_time)
        
        # Store scheduled delivery
        self.scheduled_deliveries[order_id] = {
            "delivery_time": delivery_time,
            "event": event
        }
        
        logger.info(f"Delivery scheduled for order {order_id} at {delivery_time}")
        
        return {
            "status": "scheduled",
            "order_id": order_id,
            "delivery_time": delivery_time.isoformat(),
            "event_id": event["event_id"],
            "calendar_link": event["calendar_link"]
        }
    
    def _parse_time(self, time_str: str) -> datetime:
        """Parse time string to datetime"""
        now = datetime.now()
        
        # Handle common formats
        time_str = time_str.lower().strip()
        
        if "pm" in time_str or "am" in time_str:
            # Parse 12-hour format
            try:
                time_obj = datetime.strptime(time_str, "%I:%M %p")
                delivery_time = now.replace(
                    hour=time_obj.hour,
                    minute=time_obj.minute,
                    second=0,
                    microsecond=0
                )
                
                # If time has passed today, schedule for tomorrow
                if delivery_time < now:
                    delivery_time += timedelta(days=1)
                
                return delivery_time
            except:
                pass
        
        # Default to 1 hour from now
        return now + timedelta(hours=1)
    
    async def _find_alternative_time(self, requested_time: datetime) -> datetime:
        """Find alternative delivery time if requested slot is unavailable"""
        # Try 30 min later
        alternative = requested_time + timedelta(minutes=30)
        
        end_time = alternative + timedelta(minutes=15)
        if await self.calendar_client.check_availability(alternative, end_time):
            return alternative
        
        # Try 1 hour later
        alternative = requested_time + timedelta(hours=1)
        return alternative
    
    async def _create_delivery_event(
        self,
        order_id: str,
        delivery_time: datetime,
        prep_time: int
    ) -> Dict[str, Any]:
        """Create calendar event for delivery"""
        title = f"🍕 Pizza Delivery - Order #{order_id}"
        end_time = delivery_time + timedelta(minutes=15)
        
        description = f"""Pizza delivery scheduled
Order ID: {order_id}
Preparation time: {prep_time} minutes
Delivery window: 15 minutes

Please be available to receive your order!
"""
        
        event = await self.calendar_client.create_event(
            title=title,
            start_time=delivery_time,
            end_time=end_time,
            description=description
        )
        
        return event
    
    async def reschedule_delivery(
        self,
        order_id: str,
        new_time: datetime
    ) -> Dict[str, Any]:
        """Reschedule an existing delivery"""
        if order_id not in self.scheduled_deliveries:
            raise ValueError(f"Order {order_id} not found")
        
        scheduled = self.scheduled_deliveries[order_id]
        event_id = scheduled["event"]["event_id"]
        
        # Update calendar event
        end_time = new_time + timedelta(minutes=15)
        updates = {
            "start_time": new_time.isoformat(),
            "end_time": end_time.isoformat()
        }
        
        updated_event = await self.calendar_client.update_event(event_id, updates)
        
        # Update local state
        scheduled["delivery_time"] = new_time
        scheduled["event"] = updated_event
        
        logger.info(f"Rescheduled order {order_id} to {new_time}")
        
        return {
            "status": "rescheduled",
            "order_id": order_id,
            "new_time": new_time.isoformat()
        }
    
    async def get_delivery_status(self, order_id: str) -> Dict[str, Any]:
        """Get status of a scheduled delivery"""
        if order_id not in self.scheduled_deliveries:
            return {"status": "not_found"}
        
        scheduled = self.scheduled_deliveries[order_id]
        delivery_time = scheduled["delivery_time"]
        
        now = datetime.now()
        if delivery_time > now:
            time_until = (delivery_time - now).total_seconds() / 60
            status = "scheduled"
            message = f"Delivery in {int(time_until)} minutes"
        elif delivery_time <= now < delivery_time + timedelta(minutes=15):
            status = "in_progress"
            message = "Driver is on the way"
        else:
            status = "completed"
            message = "Delivery completed"
        
        return {
            "status": status,
            "order_id": order_id,
            "delivery_time": delivery_time.isoformat(),
            "message": message,
            "event_id": scheduled["event"]["event_id"]
        }
    
    async def start(self):
        """Start the scheduling agent"""
        from a2a_protocol import A2AServer
        
        logger.info("Starting scheduling agent...")
        
        # Create A2A server to receive messages
        server = A2AServer("scheduling_agent")
        
        # Register message handler
        server.register_handler("order_placed", self.handle_order_notification)
        
        # Start listening
        await server.start()


async def demo():
    """Demo the scheduling agent"""
    agent = SchedulingAgent()
    
    # Simulate order notification
    message = {
        "type": "order_placed",
        "order_id": "ORD-12345",
        "delivery_time": "7:00 PM",
        "prep_time": 25
    }
    
    print("=== Scheduling Agent Demo ===\n")
    print(f"Received order notification: {json.dumps(message, indent=2)}\n")
    
    result = await agent.handle_order_notification(message)
    
    print(f"Scheduling result: {json.dumps(result, indent=2)}\n")
    
    # Check status
    status = await agent.get_delivery_status(message["order_id"])
    print(f"Delivery status: {json.dumps(status, indent=2)}")


if __name__ == "__main__":
    asyncio.run(demo())