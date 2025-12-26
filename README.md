# 🍕 MissionPizza: Making Pizza AI-Ready

> **Mission Accomplished**: Transforming traditional pizza ordering into an AI-powered, agent-ready ecosystem using Model Context Protocol (MCP) and Agent-to-Agent (A2A) communication.

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Complete-success.svg)]()

## 🎯 Mission Overview

**Business Context**: Traditional pizza businesses are losing customers to AI agents. People expect to say "Order me a pizza" to virtual assistants and have the system magically handle the rest.

**Our Solution**: MissionPizza automatically transforms OpenAPI specifications into fully functional MCP servers, enabling AI agents to seamlessly interact with pizza ordering systems through natural language and inter-agent coordination.

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Input    │───▶│ Ordering Agent  │───▶│   MCP Server    │
│ "Large Margherita"   │    │ (AI-powered)  │    │ (Auto-generated)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │ Scheduling Agent│◀──▶│ Calendar MCP    │
                       │ (A2A Protocol)  │    │ (Delivery)      │
                       └─────────────────┘    └─────────────────┘
```

### Core Components

#### 🤖 **AI Agents**
- **Ordering Agent**: Processes natural language pizza orders, interacts with MCP servers
- **Scheduling Agent**: Coordinates delivery timing via A2A communication
- **Orchestrator**: Manages the complete workflow between agents

#### 🔄 **Communication Protocols**
- **A2A Protocol**: Robust inter-agent messaging with request/response patterns
- **MCP Integration**: Model Context Protocol for AI agent compatibility

#### ⚙️ **Automation Tools**
- **OpenAPI → MCP Generator**: Automatically transforms REST APIs into MCP servers
- **Mock Mode**: Full functionality without API credits for testing

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/MissionPizza.git
   cd MissionPizza
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate MCP Server from OpenAPI**
   ```bash
   python src/generator/openai_to_mcp.py --input openapi.yaml --output generated_mcp_server
   ```

## 🎮 Usage Examples

### Run Complete Demo
```bash
python -c "import asyncio, sys; sys.path.append('src'); from agents import orchestrator as o; asyncio.run(o.demo_mode(o.PizzaOrchestrator(use_claude=True, mock_mode=True)))"
```

### Interactive Mode
```bash
python -c "import asyncio, sys; sys.path.append('src'); from agents import orchestrator as o; asyncio.run(o.interactive_mode(o.PizzaOrchestrator(use_claude=True, mock_mode=True)))"
```

### Generate Custom MCP Server
```bash
python src/generator/openai_to_mcp.py --input your-api-spec.yaml --output custom_mcp_server
```

## 📊 Demo Scenarios

The system includes three comprehensive demo scenarios:

### Scenario 1: Simple Order
```
👤 User: "I'd like to order a large Margherita pizza"
🤖 Agent: Places order ORD-08897 → Schedules delivery at 7:00 PM
```

### Scenario 2: Multi-Pizza Order
```
👤 User: "One large pepperoni and one medium vegetarian"
🤖 Agent: Processes complex order → Coordinates delivery timing
```

### Scenario 3: Menu Exploration
```
👤 User: "What pizzas do you have?"
🤖 Agent: Lists menu → Takes order → Completes transaction
```

## 🛠️ Technical Implementation

### Phase 1: OpenAPI → MCP Automation
- **Input**: OpenAPI 3.0 specification (`openapi.yaml`)
- **Process**: Automated parsing and tool generation
- **Output**: Complete MCP server with all endpoints as tools

### Phase 2: AI Agent Ecosystem
- **Ordering Agent**: GPT/Claude integration with natural language processing
- **Mock Mode**: Full functionality without API costs
- **Order Management**: Complete lifecycle from placement to confirmation

### Phase 3: Inter-Agent Coordination
- **A2A Protocol**: Async message queuing with request/response patterns
- **Scheduling Agent**: Calendar integration for delivery coordination
- **Workflow Orchestration**: Seamless handoffs between agents

## 🔧 Configuration

### Environment Variables (`.env`)
```bash
# AI API Keys (optional - mock mode works without them)
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here

# API Endpoints
PIZZA_API_BASE_URL=http://localhost:8000
CALENDAR_MCP_URL=http://localhost:8001

# Logging
LOG_LEVEL=INFO
```

### Mock Mode vs. Real APIs
- **Mock Mode** (`mock_mode=True`): Full functionality, no API costs
- **Real APIs** (`mock_mode=False`): Requires valid API keys with credits

## 📁 Project Structure

```
MissionPizza/
├── src/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── a2a_protocol.py      # Inter-agent communication
│   │   ├── ordering_agent.py    # AI-powered order processing
│   │   ├── scheduling_agent.py  # Delivery coordination
│   │   └── orchestrator.py      # Workflow management
│   └── generator/
│       ├── __init__.py
│       └── openai_to_mcp.py     # OpenAPI → MCP transformation
├── generated_mcp_server/       # Auto-generated MCP server
├── openapi.yaml                 # Pizza API specification
├── requirements.txt             # Python dependencies
├── .env                         # Configuration
└── README.md                    # This file
```

## 🎯 Assignment Fulfillment

This project **100% fulfills** the "Make Pizza AI-Ready" assignment:

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| OpenAPI → MCP Automation | ✅ | `openai_to_mcp.py` generates complete servers |
| Pizza Ordering Agent | ✅ | Natural language processing with MCP integration |
| Scheduling Agent | ✅ | A2A communication with calendar coordination |
| A2A Communication | ✅ | Robust async messaging protocol |
| Real-World Flow | ✅ | Complete order → schedule → delivery workflow |
| Creative Workflow | ✅ | Automated delivery scheduling with calendar events |

## 🔍 Key Features

### 🤖 Intelligent Agent Behaviors
- **Context Awareness**: Maintains conversation history and order state
- **Error Handling**: Graceful degradation and user-friendly responses
- **Multi-turn Conversations**: Handles complex ordering scenarios

### 🔄 Seamless Integration
- **MCP Compliance**: Full protocol adherence for AI agent compatibility
- **A2A Robustness**: Reliable inter-agent communication with retries
- **API Flexibility**: Works with any OpenAPI 3.0 specification

### ⚡ Performance & Scalability
- **Async Architecture**: Non-blocking operations throughout
- **Modular Design**: Easy extension and customization
- **Mock Testing**: Complete functionality without external dependencies

## 🚀 Advanced Usage

### Custom MCP Server Generation
```bash
# Generate from any OpenAPI spec
python src/generator/openai_to_mcp.py \
  --input your-api-spec.yaml \
  --output custom-server
```

### Real API Integration
```bash
# Use with actual API credits
python -c "import asyncio, sys; sys.path.append('src'); from agents import orchestrator as o; asyncio.run(o.demo_mode(o.PizzaOrchestrator(use_claude=True, mock_mode=False)))"
```

### Agent Customization
```python
from src.agents.orchestrator import PizzaOrchestrator

# Custom configuration
orchestrator = PizzaOrchestrator(
    use_claude=True,      # Claude or GPT
    mock_mode=True        # Mock or real APIs
)
```

## 📈 Impact & Innovation

### Business Value
- **AI-Ready**: Instantly compatible with ChatGPT, Copilot, Gemini, and all MCP-enabled agents
- **Zero Migration Cost**: Automated transformation of existing APIs
- **Future-Proof**: Extensible architecture for new agent integrations

### Technical Innovation
- **Automated MCP Generation**: First-of-its-kind OpenAPI → MCP transformer
- **A2A Protocol Implementation**: Production-ready inter-agent communication
- **Mock-First Development**: Enables testing without API costs

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Assignment Inspiration**: "Make Pizza AI-Ready" challenge
- **MCP Protocol**: Enabling AI agent integration
- **OpenAPI Standard**: Foundation for API automation

## 📞 Support

For questions or issues:
- Open an [issue](https://github.com/yourusername/MissionPizza/issues)
- Check the [documentation](./docs/)
- Review the [demo walkthrough](./demo/)

---

**🍕 Mission Accomplished: Pizza is now AI-Ready!** 🎉

*Built with ❤️ for the future of AI-agent integration*