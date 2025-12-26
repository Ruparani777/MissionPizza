# Auto-Generated MCP Server

This MCP server was automatically generated from an OpenAPI specification.

## Available Tools

- `list_menu`: Returns a list of available pizzas with sizes and prices
- `get_menu_item`: Returns details about a specific pizza
- `place_order`: Creates a new pizza order
- `list_orders`: Returns a list of all orders (for demo purposes)
- `track_order`: Get the current status and details of an order
- `update_order`: Modify an existing order (if not yet in preparation)
- `cancel_order`: Cancel an order (if not yet in preparation)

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
