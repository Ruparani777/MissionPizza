"""
OpenAPI to MCP Server Generator

This module automatically generates Model Context Protocol (MCP) compliant servers
from OpenAPI specifications. It parses the OpenAPI spec, extracts endpoints and
schemas, and generates a fully functional MCP server with tool definitions.

Usage:
    python openapi_to_mcp.py --input openapi.yaml --output mcp_server/
"""

import argparse
import json
import os
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Endpoint:
    """Represents a single API endpoint"""
    path: str
    method: str
    operation_id: str
    summary: str
    description: str
    parameters: List[Dict[str, Any]]
    request_body: Optional[Dict[str, Any]]
    responses: Dict[str, Any]


@dataclass
class MCPTool:
    """Represents an MCP tool definition"""
    name: str
    description: str
    input_schema: Dict[str, Any]


class OpenAPIParser:
    """Parses OpenAPI specifications"""
    
    def __init__(self, spec_path: str):
        self.spec_path = spec_path
        self.spec = self._load_spec()
        
    def _load_spec(self) -> Dict[str, Any]:
        """Load OpenAPI spec from YAML or JSON file"""
        with open(self.spec_path, 'r') as f:
            if self.spec_path.endswith('.yaml') or self.spec_path.endswith('.yml'):
                return yaml.safe_load(f)
            else:
                return json.load(f)
    
    def parse_endpoints(self) -> List[Endpoint]:
        """Extract all endpoints from OpenAPI spec"""
        endpoints = []
        paths = self.spec.get('paths', {})
        
        for path, path_item in paths.items():
            for method, operation in path_item.items():
                if method in ['get', 'post', 'put', 'delete', 'patch']:
                    endpoint = self._parse_operation(path, method, operation)
                    if endpoint:
                        endpoints.append(endpoint)
        
        logger.info(f"Parsed {len(endpoints)} endpoints from OpenAPI spec")
        return endpoints
    
    def _parse_operation(self, path: str, method: str, operation: Dict) -> Optional[Endpoint]:
        """Parse a single operation into an Endpoint object"""
        operation_id = operation.get('operationId', f"{method}_{path.replace('/', '_')}")
        summary = operation.get('summary', '')
        description = operation.get('description', summary)
        parameters = operation.get('parameters', [])
        request_body = operation.get('requestBody')
        responses = operation.get('responses', {})
        
        return Endpoint(
            path=path,
            method=method,
            operation_id=operation_id,
            summary=summary,
            description=description,
            parameters=parameters,
            request_body=request_body,
            responses=responses
        )
    
    def get_base_url(self) -> str:
        """Extract base URL from OpenAPI spec"""
        servers = self.spec.get('servers', [])
        if servers:
            return servers[0].get('url', 'http://localhost:8000')
        return 'http://localhost:8000'


class MCPToolBuilder:
    """Builds MCP tool definitions from endpoints"""
    
    def build_tool(self, endpoint: Endpoint) -> MCPTool:
        """Convert an endpoint to an MCP tool definition"""
        tool_name = endpoint.operation_id
        description = endpoint.description or endpoint.summary
        input_schema = self._build_input_schema(endpoint)
        
        return MCPTool(
            name=tool_name,
            description=description,
            input_schema=input_schema
        )
    
    def _build_input_schema(self, endpoint: Endpoint) -> Dict[str, Any]:
        """Build JSON Schema for tool inputs"""
        properties = {}
        required = []
        
        # Add path parameters
        for param in endpoint.parameters:
            if param.get('in') == 'path':
                param_name = param['name']
                properties[param_name] = self._convert_param_to_schema(param)
                if param.get('required', False):
                    required.append(param_name)
        
        # Add query parameters
        for param in endpoint.parameters:
            if param.get('in') == 'query':
                param_name = param['name']
                properties[param_name] = self._convert_param_to_schema(param)
                if param.get('required', False):
                    required.append(param_name)
        
        # Add request body
        if endpoint.request_body:
            content = endpoint.request_body.get('content', {})
            if 'application/json' in content:
                schema = content['application/json'].get('schema', {})
                # Merge request body schema into properties
                body_props = schema.get('properties', {})
                properties.update(body_props)
                body_required = schema.get('required', [])
                required.extend(body_required)
        
        return {
            "type": "object",
            "properties": properties,
            "required": required
        }
    
    def _convert_param_to_schema(self, param: Dict[str, Any]) -> Dict[str, Any]:
        """Convert OpenAPI parameter to JSON Schema"""
        schema = param.get('schema', {})
        result = {
            "type": schema.get('type', 'string'),
            "description": param.get('description', '')
        }
        
        if 'enum' in schema:
            result['enum'] = schema['enum']
        if 'default' in schema:
            result['default'] = schema['default']
        if 'format' in schema:
            result['format'] = schema['format']
        
        return result


class MCPServerGenerator:
    """Generates complete MCP server code"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
    
    def generate_server(self, tools: List[MCPTool], output_dir: str):
        """Generate complete MCP server files"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Generate server.py
        server_code = self._generate_server_code(tools)
        with open(output_path / 'server.py', 'w') as f:
            f.write(server_code)
        
        # Generate requirements.txt
        requirements = self._generate_requirements()
        with open(output_path / 'requirements.txt', 'w') as f:
            f.write(requirements)
        
        # Generate README
        readme = self._generate_readme(tools)
        with open(output_path / 'README.md', 'w') as f:
            f.write(readme)
        
        logger.info(f"MCP server generated successfully in {output_dir}")
    
    def _generate_server_code(self, tools: List[MCPTool]) -> str:
        """Generate server.py code"""
        tools_code = self._generate_tools_code(tools)
        
        return f'''"""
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
BASE_URL = "{self.base_url}"

# Create MCP server instance
app = Server("pizza-mcp-server")

# Tool definitions
TOOLS = {tools_code}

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
    logger.info(f"Calling tool: {{name}} with arguments: {{arguments}}")
    
    # Find the tool definition
    tool_def = next((t for t in TOOLS if t["name"] == name), None)
    if not tool_def:
        raise ValueError(f"Tool not found: {{name}}")
    
    # Make API call
    try:
        result = await execute_api_call(tool_def, arguments)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    except Exception as e:
        logger.error(f"Error executing tool {{name}}: {{e}}")
        raise

async def execute_api_call(tool_def: Dict, arguments: Dict) -> Any:
    """Execute the actual API call"""
    method = tool_def["method"]
    path = tool_def["path"]
    
    # Replace path parameters
    for key, value in arguments.items():
        path = path.replace(f"{{{{key}}}}", str(value))
    
    url = f"{{BASE_URL}}{{path}}"
    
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
            raise ValueError(f"Unsupported method: {{method}}")
        
        response.raise_for_status()
        return response.json()

async def main():
    """Main entry point"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
'''
    
    def _generate_tools_code(self, tools: List[MCPTool]) -> str:
        """Generate tools list code"""
        tools_list = []
        for tool in tools:
            tool_dict = {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.input_schema,
                "method": "post",  # Default to POST, customize as needed
                "path": f"/api/{tool.name}"
            }
            tools_list.append(tool_dict)
        
        return json.dumps(tools_list, indent=4)
    
    def _generate_requirements(self) -> str:
        """Generate requirements.txt"""
        return """mcp>=0.1.0
httpx>=0.25.0
pydantic>=2.0.0
"""
    
    def _generate_readme(self, tools: List[MCPTool]) -> str:
        """Generate README.md"""
        tools_list = "\n".join([f"- `{tool.name}`: {tool.description}" for tool in tools])
        
        return f"""# Auto-Generated MCP Server

This MCP server was automatically generated from an OpenAPI specification.

## Available Tools

{tools_list}

## Usage

```bash
python server.py
```

## Configuration

Set the BASE_URL environment variable to point to your API server:

```bash
export BASE_URL=http://localhost:8000
python server.py
```
"""


def main():
    parser = argparse.ArgumentParser(
        description='Generate MCP server from OpenAPI specification'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Path to OpenAPI specification file (YAML or JSON)'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Output directory for generated MCP server'
    )
    
    args = parser.parse_args()
    
    logger.info(f"Parsing OpenAPI spec: {args.input}")
    parser_obj = OpenAPIParser(args.input)
    endpoints = parser_obj.parse_endpoints()
    base_url = parser_obj.get_base_url()
    
    logger.info("Building MCP tools")
    builder = MCPToolBuilder()
    tools = [builder.build_tool(endpoint) for endpoint in endpoints]
    
    logger.info(f"Generating MCP server in: {args.output}")
    generator = MCPServerGenerator(base_url)
    generator.generate_server(tools, args.output)
    
    logger.info("✅ MCP server generation complete!")
    logger.info(f"Generated {len(tools)} tools from {len(endpoints)} endpoints")


if __name__ == '__main__':
    main()