# Azure OpenAI Multi-MCP Agent Starter

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![Azure OpenAI](https://img.shields.io/badge/Azure-OpenAI-0078D4.svg)](https://azure.microsoft.com/en-us/products/ai-services/openai-service)

This project is a comprehensive starter template for building **Model Context Protocol (MCP)** agents using **Azure OpenAI** (not standard OpenAI). It demonstrates how to integrate multiple MCP servers, visualize AI execution flow, and leverage Azure's hosted models for advanced agentic AI applications.

---

## 🎥 Demo

See the MCP Agent Visualizer in action - watch how the AI processes questions, invokes tools, and generates answers step-by-step:

![MCP Agent Visualizer Demo](./demo.gif)

> **Note**: The visualizer shows real-time execution trace with AI reasoning, tool calls, and final answers. Upload your demo.gif file to this repository to see it here!

---

## 📚 Table of Contents

- [What is MCP?](#what-is-mcp)
- [Features](#features)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Configuration](#configuration)
  - [Running the Application](#running-the-application)
- [Documentation](#documentation)
- [MCP Primitives](#mcp-primitives)
- [Testing](#testing)
- [Sample Application](#sample-application)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

---

## What is MCP?

**Model Context Protocol (MCP)** is an open protocol that standardizes how language models interact with external tools, APIs, and environments. MCP enables models to:

- 🛠️ **Call functions** and execute actions
- 📦 **Access dynamic data** through resources
- 💬 **Use prompt templates** for structured interactions
- 🔗 **Integrate with multiple services** simultaneously

This makes AI agents more powerful, interactive, and useful in real-world applications beyond simple text generation.

### LangChain MCP Adapter

The **LangChain MCP adapter** bridges LangChain agents with MCP servers, enabling seamless integration of:
- Tool calling and function execution
- Multi-server orchestration
- Advanced agent behaviors and reasoning

---

## Features

✨ **Multi-Server MCP Integration**
- 🧮 Math Server with 5 custom tools
- ☁️ Azure AI Foundry MCP Server with 48+ tools
- Total: **53 tools** available to the AI agent

🎯 **Three MCP Primitives**
- **Tools** (AI-invoked): Functions the AI can call during reasoning
- **Resources** (Client-invoked): Dynamic data injection via keywords
- **Prompts** (Client-invoked): Structured templates via keywords

⚡ **Performance Optimizations**
- Tool caching (14s → <1ms on subsequent requests)
- Parallel resource fetching
- Efficient execution tracing

📊 **Execution Visualization**
- Step-by-step AI decision tracking
- Interactive flow diagram with navigation
- Complete trace from user query to final answer

🔍 **Comprehensive Documentation**
- Detailed guides for MCP primitives, integration, testing
- Detection mechanism explanations
- API endpoint references

---

## Architecture

```
┌──────────────┐
│    User      │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────────┐
│     Frontend (frontend.html)         │
│  - Interactive UI                    │
│  - Execution trace visualization     │
│  - Step navigation                   │
└──────────────┬───────────────────────┘
               │
               ▼
┌──────────────────────────────────────┐
│   FastAPI Server (frontend_api.py)   │
│  - /ask endpoint                     │
│  - /tools, /resources, /prompts      │
└──────────────┬───────────────────────┘
               │
               ▼
┌──────────────────────────────────────┐
│   Agent Client (client.py)           │
│  - Keyword detection (resources)     │
│  - Prompt template detection         │
│  - ExecutionTracer integration       │
│  - Tool caching                      │
└──────────────┬───────────────────────┘
               │
       ┌───────┴────────┐
       │                │
       ▼                ▼
┌─────────────┐  ┌──────────────────┐
│ Math Server │  │ Azure AI Foundry │
│  (5 tools)  │  │   (48 tools)     │
└─────────────┘  └──────────────────┘
```

**Learn more:** [MCP Integration Guide](MCP_INTEGRATION_GUIDE.md)

---

## Getting Started

### Prerequisites

- **Python 3.12+** installed
- **Azure OpenAI** account with API access
- **Git** for cloning the repository
- **Node.js/npm** (optional, for MCP Inspector testing)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/naveenneog/azure-openai-agent-multi-mcp-starter.git
   cd azure-openai-agent-multi-mcp-starter
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - **Windows (PowerShell):**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD):**
     ```cmd
     venv\Scripts\activate.bat
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Install uv/uvx** (for Azure AI Foundry MCP server)
   ```bash
   pip install uv
   ```

### Configuration

1. **Create a `.env` file** in the project root:
   ```bash
   cp .env.example .env  # Or create manually
   ```

2. **Add your Azure OpenAI credentials:**
   ```env
   AZURE_OPENAI_API_KEY=your-api-key-here
   AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
   AZURE_OPENAI_VERSION=2025-01-01-preview
   AZURE_OPENAI_DEPLOYMENT=gpt-4o
   ```

3. **Configure MCP servers** (optional - already configured):
   - Math server: `math_server.py`
   - Azure MCP: `.vscode/mcp.json`

### Running the Application

#### **Option 1: Start Everything (Recommended)**

```bash
# Make sure virtual environment is activated
python frontend_api.py
```

This starts:
- ✅ FastAPI server on http://127.0.0.1:8000
- ✅ Both MCP servers (math + Azure AI Foundry)
- ✅ Interactive frontend UI

**Access the application:**
- 🌐 **Frontend UI**: http://127.0.0.1:8000
- 📖 **API Docs**: http://127.0.0.1:8000/docs
- 🛠️ **Tools List**: http://127.0.0.1:8000/tools

#### **Option 2: Start Components Separately**

**Terminal 1 - Math Server:**
```bash
python math_server.py
```

**Terminal 2 - Frontend API:**
```bash
python frontend_api.py
```

#### **Option 3: CLI Testing** (No UI)

```bash
python -c "import asyncio; from client import run_agent; asyncio.run(run_agent('What is 25 + 17?'))"
```

---

## Documentation

This project includes comprehensive documentation covering all aspects of MCP integration:

### 📖 Core Documentation

| Document | Description | Key Topics |
|----------|-------------|------------|
| [**MCP Primitives Guide**](MCP_PRIMITIVES_GUIDE.md) | Complete guide to MCP's three primitives | [Tools](MCP_PRIMITIVES_GUIDE.md#1-tools-ai-invoked-functions), [Resources](MCP_PRIMITIVES_GUIDE.md#2-resources-client-invoked-data), [Prompts](MCP_PRIMITIVES_GUIDE.md#3-prompts-client-invoked-templates) |
| [**MCP Integration Guide**](MCP_INTEGRATION_GUIDE.md) | Architecture and multi-server setup | [Architecture](MCP_INTEGRATION_GUIDE.md#architecture-overview), [Components](MCP_INTEGRATION_GUIDE.md#component-breakdown), [Flow](MCP_INTEGRATION_GUIDE.md#execution-flow) |
| [**Detection Mechanism Explained**](DETECTION_MECHANISM_EXPLAINED.md) | How resources/prompts/tools are detected | [Keyword Detection](DETECTION_MECHANISM_EXPLAINED.md#1️⃣-resources-keyword-detection-client-side), [LLM Decisions](DETECTION_MECHANISM_EXPLAINED.md#3️⃣-tools-llm-decision-ai-driven) |
| [**MCP Inspector Testing Guide**](MCP_INSPECTOR_TESTING_GUIDE.md) | Testing MCP servers with official tools | [Quick Start](MCP_INSPECTOR_TESTING_GUIDE.md#installation--usage), [Testing Options](MCP_INSPECTOR_TESTING_GUIDE.md#testing-your-mcp-servers) |

### 📝 Additional Resources

| Document | Description |
|----------|-------------|
| [**Tool Flow**](Tool_Flow.md) | Detailed tool execution flow |
| [**MCP Flow Explained**](MCP_FLOW_EXPLAINED.md) | Request/response flow diagrams |
| [**API Endpoints**](API_ENDPOINTS.md) | FastAPI endpoint reference |

---

## MCP Primitives

This project demonstrates all three MCP primitives:

### 🛠️ **Tools** (AI-Invoked)

The AI agent decides which tools to call during reasoning.

**Available Tools (53 total):**

**Math Server (5 tools):**
- `Addition(a, b)` - Add two integers
- `Subtraction(a, b)` - Subtract two integers  
- `Multiplication(a, b)` - Multiply two integers
- `Division(a, b)` - Divide two integers
- `Square(a)` - Calculate square of an integer

**Azure AI Foundry (48 tools):**
- Model catalog operations
- Agent management
- Fine-tuning jobs
- Evaluation tools
- Search indexing
- And more...

**Example:**
```
User: "What is 25 + 17?"
AI: Calls Addition(25, 17) → Returns 42
```

[Learn more about Tools →](MCP_PRIMITIVES_GUIDE.md#1-tools-ai-invoked-functions)

### 📦 **Resources** (Client-Invoked)

Dynamic data fetched via **keyword detection** before LLM sees the message.

**Available Resources (7 total):**
- `math://calculation-history` - Recent calculations
- `math://server-metrics` - Server performance stats
- `math://daily-math-challenge` - Today's challenge
- `math://user-session-stats` - Session statistics
- `math://formulas` - Math formulas reference
- `math://operations` - Available operations
- `math://constants` - Mathematical constants

**Example:**
```
User: "Show me calculation history"
Client: Detects "history" keyword → Fetches resource → Injects into message
AI: Receives enriched message with history data
```

[Learn more about Resources →](MCP_PRIMITIVES_GUIDE.md#2-resources-client-invoked-data)

### 💬 **Prompts** (Client-Invoked)

Structured templates triggered via **keyword detection**.

**Available Prompts (6 total):**
- `solve_equation` - Equation solving steps
- `word_problem` - Convert text to math
- `explain_operation` - Explain how operations work
- `analyze_calculation_patterns` - Pattern analysis
- `challenge_with_context` - Personalized challenges
- `performance_report` - Usage report generation

**Example:**
```
User: "Analyze my calculation patterns"
Client: Detects "analyze" + "pattern" → Fetches template → Replaces message
AI: Receives structured prompt with context
```

[Learn more about Prompts →](MCP_PRIMITIVES_GUIDE.md#3-prompts-client-invoked-templates)

---

## Testing

### Testing with MCP Inspector

The official MCP Inspector provides an interactive UI to test your MCP servers:

```bash
# Install and run (no installation needed)
npx @modelcontextprotocol/inspector
```

[Full Testing Guide →](MCP_INSPECTOR_TESTING_GUIDE.md)

### Testing via API

```bash
# Test math operations
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is 25 + 17?"}'

# Test resource fetching
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Show me calculation history"}'

# Test prompt templates
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Analyze my calculation patterns"}'
```

### Testing via Python

```python
import asyncio
from client import run_agent

async def test():
    result, trace = await run_agent("What is 15 squared?")
    print(f"Result: {result}")
    print(f"Steps: {len(trace['steps'])}")

asyncio.run(test())
```

---

## Sample Application

![Application Screenshot](image.png)

The frontend provides:
- 📝 **Query input** with real-time processing
- 📊 **Execution trace visualization** with step-by-step navigation
- 🔍 **Detailed step information** in collapsible panels
- ⚡ **Performance metrics** (tool calls, resources, prompts)
- 🎨 **Markdown rendering** with syntax highlighting

**Try these sample questions:**
- `"What is 25 + 17?"` - Tool-only execution
- `"Show me calculation history"` - Resource fetching
- `"Analyze my patterns"` - Prompt template usage
- `"Generate performance report and calculate 15 squared"` - All three primitives

---

## Project Structure

```
azure-openai-agent-multi-mcp-starter/
├── .vscode/
│   └── mcp.json                    # MCP server configurations
├── venv/                           # Virtual environment (gitignored)
├── client.py                       # Agent client with MCP integration
├── execution_tracer.py             # Execution trace capture
├── frontend_api.py                 # FastAPI server
├── frontend.html                   # Interactive UI
├── math_server.py                  # Custom MCP server (5 tools)
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (gitignored)
├── .gitignore                      # Git ignore rules
├── README.md                       # This file
├── LICENSE                         # MIT License
│
├── 📚 Documentation/
│   ├── MCP_PRIMITIVES_GUIDE.md     # Complete MCP primitives guide
│   ├── MCP_INTEGRATION_GUIDE.md    # Architecture and integration
│   ├── DETECTION_MECHANISM_EXPLAINED.md  # Detection logic
│   ├── MCP_INSPECTOR_TESTING_GUIDE.md    # Testing guide
│   ├── MCP_FLOW_EXPLAINED.md       # Flow diagrams
│   ├── Tool_Flow.md                # Tool execution flow
│   └── API_ENDPOINTS.md            # API reference
│
└── 🧪 Tests/
    ├── test_api_endpoints.py       # API endpoint tests
    ├── test_mcp_integration.py     # MCP integration tests
    └── test_api_trace.py           # Trace functionality tests
```

---

## Key Differences from Standard OpenAI

This template is **specifically designed for Azure OpenAI** and includes:

✅ Azure-specific endpoint configuration  
✅ Azure API version handling  
✅ Azure deployment name support  
✅ Azure authentication patterns  
✅ Multi-region support ready  

**Not compatible with standard OpenAI without modifications.**

---

## Upcoming Features

🚀 **Planned Enhancements:**
- [ ] Additional Azure AI Foundry integrations
- [ ] Fabric MCP Server support
- [ ] Enhanced execution visualization
- [ ] Multi-agent orchestration examples
- [ ] Streaming response support
- [ ] Advanced caching strategies

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Resources

- 📖 [Model Context Protocol Documentation](https://modelcontextprotocol.io)
- 🦜 [LangChain Documentation](https://python.langchain.com/)
- ☁️ [Azure OpenAI Documentation](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- 🔧 [MCP Inspector](https://github.com/modelcontextprotocol/inspector)

---

## Support

For questions, issues, or suggestions:
- 🐛 [Open an issue](https://github.com/delynchoong/azure-openai-agent-multi-mcp-starter/issues)
- 💬 [Start a discussion](https://github.com/delynchoong/azure-openai-agent-multi-mcp-starter/discussions)

---

**Happy Building! 🚀**