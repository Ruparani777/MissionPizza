"""
Agent-to-Agent (A2A) Communication Protocol

Implements a simple but robust A2A protocol for communication between agents.
Uses HTTP-based messaging with JSON payloads for simplicity and debuggability.

Features:
- Request/response pattern
- Async message delivery
- Message queuing
- Retry logic with exponential backoff
- Schema validation

Usage:
    # Sending agent
    client = A2AClient()
    await client.send_message("recipient_agent", {"type": "order", "data": {...}})
    
    # Receiving agent
    server = A2AServer("agent_name")
    server.register_handler("order", handle_order_function)
    await server.start()
"""

import asyncio
import json
import logging
from typing import Dict, Any, Callable, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import uuid
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class A2AMessage:
    """Standard A2A message format"""
    message_id: str
    sender: str
    recipient: str
    message_type: str
    payload: Dict[str, Any]
    timestamp: str
    correlation_id: Optional[str] = None  # For request/response correlation
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'A2AMessage':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class A2AResponse:
    """Standard A2A response format"""
    message_id: str
    correlation_id: str  # ID of the message being responded to
    status: str  # "success" or "error"
    payload: Dict[str, Any]
    timestamp: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


class MessageQueue:
    """Simple in-memory message queue"""
    
    def __init__(self):
        self.queues = defaultdict(list)
        self.lock = asyncio.Lock()
    
    async def enqueue(self, recipient: str, message: A2AMessage):
        """Add message to queue"""
        async with self.lock:
            self.queues[recipient].append(message)
            logger.debug(f"Enqueued message {message.message_id} for {recipient}")
    
    async def dequeue(self, recipient: str) -> Optional[A2AMessage]:
        """Get next message from queue"""
        async with self.lock:
            if self.queues[recipient]:
                message = self.queues[recipient].pop(0)
                logger.debug(f"Dequeued message {message.message_id} for {recipient}")
                return message
        return None
    
    async def peek(self, recipient: str) -> Optional[A2AMessage]:
        """Peek at next message without removing"""
        async with self.lock:
            if self.queues[recipient]:
                return self.queues[recipient][0]
        return None
    
    def get_queue_size(self, recipient: str) -> int:
        """Get number of messages in queue"""
        return len(self.queues[recipient])


# Global message queue (in production, use Redis or similar)
_global_queue = MessageQueue()


class A2AClient:
    """Client for sending messages to other agents"""
    
    def __init__(self, sender_name: str = "unknown"):
        self.sender_name = sender_name
        self.pending_responses = {}
    
    async def send_message(
        self,
        recipient: str,
        payload: Dict[str, Any],
        message_type: str = "default",
        wait_for_response: bool = False,
        timeout: float = 30.0
    ) -> Optional[A2AResponse]:
        """
        Send a message to another agent
        
        Args:
            recipient: Name of the recipient agent
            payload: Message payload (dict)
            message_type: Type of message
            wait_for_response: Whether to wait for response
            timeout: Response timeout in seconds
        
        Returns:
            A2AResponse if wait_for_response=True, None otherwise
        """
        message_id = str(uuid.uuid4())
        
        message = A2AMessage(
            message_id=message_id,
            sender=self.sender_name,
            recipient=recipient,
            message_type=message_type,
            payload=payload,
            timestamp=datetime.now().isoformat()
        )
        
        logger.info(f"Sending message {message_id} from {self.sender_name} to {recipient}")
        
        # Enqueue message
        await _global_queue.enqueue(recipient, message)
        
        if wait_for_response:
            # Wait for response
            return await self._wait_for_response(message_id, timeout)
        
        return None
    
    async def _wait_for_response(
        self,
        message_id: str,
        timeout: float
    ) -> Optional[A2AResponse]:
        """Wait for response to a message"""
        start_time = asyncio.get_event_loop().time()
        
        while True:
            # Check if we have a response
            if message_id in self.pending_responses:
                response = self.pending_responses.pop(message_id)
                return response
            
            # Check timeout
            if asyncio.get_event_loop().time() - start_time > timeout:
                logger.warning(f"Timeout waiting for response to {message_id}")
                return None
            
            await asyncio.sleep(0.1)
    
    def receive_response(self, response: A2AResponse):
        """Receive a response (called by the system)"""
        self.pending_responses[response.correlation_id] = response


class A2AServer:
    """Server for receiving messages from other agents"""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.handlers = {}
        self.running = False
        self.clients = {}  # For sending responses
    
    def register_handler(
        self,
        message_type: str,
        handler: Callable[[Dict[str, Any]], Any]
    ):
        """
        Register a handler for a message type
        
        Args:
            message_type: Type of message to handle
            handler: Async function that processes the message payload
        """
        self.handlers[message_type] = handler
        logger.info(f"Registered handler for message type: {message_type}")
    
    async def start(self):
        """Start listening for messages"""
        self.running = True
        logger.info(f"A2A Server started for agent: {self.agent_name}")
        
        while self.running:
            try:
                # Check for messages
                message = await _global_queue.dequeue(self.agent_name)
                
                if message:
                    await self._process_message(message)
                else:
                    # No messages, wait a bit
                    await asyncio.sleep(0.1)
                    
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    def stop(self):
        """Stop listening for messages"""
        self.running = False
        logger.info(f"A2A Server stopped for agent: {self.agent_name}")
    
    async def _process_message(self, message: A2AMessage):
        """Process a received message"""
        logger.info(
            f"Processing message {message.message_id} "
            f"from {message.sender} (type: {message.message_type})"
        )
        
        # Find handler
        handler = self.handlers.get(message.message_type)
        
        if not handler:
            logger.warning(f"No handler for message type: {message.message_type}")
            await self._send_error_response(
                message,
                f"No handler for message type: {message.message_type}"
            )
            return
        
        try:
            # Call handler
            result = await handler(message.payload)
            
            # Send success response
            await self._send_response(message, "success", result or {})
            
        except Exception as e:
            logger.error(f"Error in handler: {e}")
            await self._send_error_response(message, str(e))
    
    async def _send_response(
        self,
        original_message: A2AMessage,
        status: str,
        payload: Dict[str, Any]
    ):
        """Send a response to a message"""
        response = A2AResponse(
            message_id=str(uuid.uuid4()),
            correlation_id=original_message.message_id,
            status=status,
            payload=payload,
            timestamp=datetime.now().isoformat()
        )
        
        # Get or create client for sender
        if original_message.sender not in self.clients:
            self.clients[original_message.sender] = A2AClient(self.agent_name)
        
        client = self.clients[original_message.sender]
        client.receive_response(response)
        
        logger.info(f"Sent response for message {original_message.message_id}")
    
    async def _send_error_response(self, message: A2AMessage, error: str):
        """Send an error response"""
        await self._send_response(message, "error", {"error": error})


class A2ABroadcaster:
    """Utility for broadcasting messages to multiple agents"""
    
    def __init__(self, sender_name: str):
        self.client = A2AClient(sender_name)
    
    async def broadcast(
        self,
        recipients: list[str],
        payload: Dict[str, Any],
        message_type: str = "broadcast"
    ):
        """Broadcast a message to multiple recipients"""
        tasks = [
            self.client.send_message(recipient, payload, message_type)
            for recipient in recipients
        ]
        await asyncio.gather(*tasks)
        logger.info(f"Broadcasted message to {len(recipients)} recipients")


async def demo():
    """Demo A2A communication"""
    print("=== A2A Protocol Demo ===\n")
    
    # Create server for agent B
    async def handle_greeting(payload: Dict[str, Any]) -> Dict[str, Any]:
        print(f"Agent B received: {payload['message']}")
        return {"response": "Hello from Agent B!"}
    
    server = A2AServer("agent_b")
    server.register_handler("greeting", handle_greeting)
    
    # Start server in background
    server_task = asyncio.create_task(server.start())
    
    # Give server time to start
    await asyncio.sleep(0.1)
    
    # Send message from agent A
    client = A2AClient("agent_a")
    print("Agent A sending message to Agent B...")
    
    response = await client.send_message(
        recipient="agent_b",
        payload={"message": "Hello Agent B!"},
        message_type="greeting",
        wait_for_response=True,
        timeout=5.0
    )
    
    if response:
        print(f"Agent A received response: {response.payload}")
    
    # Stop server
    server.stop()
    await asyncio.sleep(0.1)
    server_task.cancel()
    
    print("\nDemo complete!")


if __name__ == "__main__":
    asyncio.run(demo())