"""
Auto-generated MCP Server
Generated from OpenAPI specification
"""

import asyncio
import json
import logging
from typing import Any, Dict
import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Base URL for the API
BASE_URL = "http://localhost:8000"

# Create MCP server instance
app = Server("pizza-mcp-server")

# Tool definitions
TOOLS = [
    {
        "name": "list_menu",
        "description": "Returns a list of available pizzas with sizes and prices",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        },
        "method": "post",
        "path": "/api/list_menu"
    },
    {
        "name": "get_menu_item",
        "description": "Returns details about a specific pizza",
        "input_schema": {
            "type": "object",
            "properties": {
                "pizza_id": {
                    "type": "string",
                    "description": "ID of the pizza"
                }
            },
            "required": [
                "pizza_id"
            ]
        },
        "method": "post",
        "path": "/api/get_menu_item"
    },
    {
        "name": "place_order",
        "description": "Creates a new pizza order",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        },
        "method": "post",
        "path": "/api/place_order"
    },
    {
        "name": "list_orders",
        "description": "Returns a list of all orders (for demo purposes)",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        },
        "method": "post",
        "path": "/api/list_orders"
    },
    {
        "name": "track_order",
        "description": "Get the current status and details of an order",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "ID of the order to track"
                }
            },
            "required": [
                "order_id"
            ]
        },
        "method": "post",
        "path": "/api/track_order"
    },
    {
        "name": "update_order",
        "description": "Modify an existing order (if not yet in preparation)",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "ID of the order to update"
                }
            },
            "required": [
                "order_id"
            ]
        },
        "method": "post",
        "path": "/api/update_order"
    },
    {
        "name": "cancel_order",
        "description": "Cancel an order (if not yet in preparation)",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "ID of the order to cancel"
                }
            },
            "required": [
                "order_id"
            ]
        },
        "method": "post",
        "path": "/api/cancel_order"
    }
]

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools"""
    return [
        Tool(
            name=tool["name"],
            description=tool["description"],
            inputSchema=tool["input_schema"]
        )
        for tool in TOOLS
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Execute a tool by name"""
    logger.info(f"Calling tool: {name} with arguments: {arguments}")
    
    # Find the tool definition
    tool_def = next((t for t in TOOLS if t["name"] == name), None)
    if not tool_def:
        raise ValueError(f"Tool not found: {name}")
    
    # Make API call
    try:
        result = await execute_api_call(tool_def, arguments)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    except Exception as e:
        logger.error(f"Error executing tool {name}: {e}")
        raise

async def execute_api_call(tool_def: Dict, arguments: Dict) -> Any:
    """Execute the actual API call"""
    method = tool_def["method"]
    path = tool_def["path"]
    
    # Replace path parameters
    for key, value in arguments.items():
        path = path.replace(f"{{key}}", str(value))
    
    url = f"{BASE_URL}{path}"
    
    async with httpx.AsyncClient() as client:
        if method == "get":
            response = await client.get(url, params=arguments)
        elif method == "post":
            response = await client.post(url, json=arguments)
        elif method == "put":
            response = await client.put(url, json=arguments)
        elif method == "delete":
            response = await client.delete(url)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        response.raise_for_status()
        return response.json()

async def main():
    """Main entry point"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
