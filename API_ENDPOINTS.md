# API Endpoints Summary

## 🌐 Available Endpoints

Start the server:
```bash
python frontend_api.py
```

Then access these endpoints:

### 1. **GET /** - Frontend UI
```
http://localhost:8000/
```
Web interface to interact with the agent.

### 2. **GET /tools** - List Available Tools
```
http://localhost:8000/tools
```

**Returns:** All tools that the LLM can directly invoke.

**Example Response:**
```json
{
  "tools": [
    {"name": "Addition", "description": "Adds two integers"},
    {"name": "Subtraction", "description": "Subtracts two integers"},
    {"name": "Multiplication", "description": "Multiplies two integers"},
    {"name": "Division", "description": "Divides two integers"},
    {"name": "Square", "description": "Calculates the square of an integer"}
  ]
}
```

**How it works:**
- Tools are fetched from MCP servers
- LLM **sees these as invokable functions**
- LLM **decides when to call them** (agentic behavior)

---

### 3. **GET /resources** - List Available Resources
```
http://localhost:8000/resources
```

**Returns:** All resources that client code can fetch (NOT directly accessible by LLM).

**Example Response:**
```json
{
  "resources": [
    {
      "uri": "math://calculation-history",
      "name": "Calculation History",
      "description": "Runtime session data - shows all calculations performed",
      "type": "dynamic",
      "llm_accessible": "Only via MCP - LLM cannot access this without the server"
    },
    {
      "uri": "math://server-metrics",
      "name": "Server Metrics",
      "description": "Real-time server performance metrics",
      "type": "dynamic",
      "llm_accessible": "Only via MCP - Real-time data unknown to LLM"
    }
  ]
}
```

**How it works:**
- Resources are defined in MCP server with `@mcp.resource`
- Client code **detects keywords** in user query
- Client code **fetches resource** and **injects content** into message
- LLM only sees the content, not the resource itself

---

### 4. **GET /prompts** - List Available Prompt Templates
```
http://localhost:8000/prompts
```

**Returns:** All prompt templates that client code can apply.

**Example Response:**
```json
{
  "prompts": [
    {
      "name": "analyze_calculation_patterns",
      "description": "Analyzes user's calculation patterns from session history",
      "parameters": [],
      "usage": "Requires calculation history resource - provides personalized insights",
      "requires_resources": ["math://calculation-history"]
    },
    {
      "name": "performance_report",
      "description": "Generates performance report using real-time metrics",
      "parameters": [],
      "requires_resources": ["math://server-metrics", "math://calculation-history"]
    }
  ]
}
```

**How it works:**
- Prompts are defined in MCP server with `@mcp.prompt`
- Client code **detects keywords** in user query
- Client code **fetches prompt template** and **expands it**
- Client code **replaces/enhances message** with template
- LLM only sees the expanded template, not the prompt definition

---

### 5. **GET /mcp-flow** - Flow Explanation
```
http://localhost:8000/mcp-flow
```

**Returns:** Detailed explanation of how tools, resources, and prompts flow to the LLM.

**Key sections:**
- Component flows (tools, resources, prompts)
- Current implementation details
- Decision-making logic
- Why each component works differently

---

### 6. **POST /ask** - Ask the Agent
```
http://localhost:8000/ask
```

**Request Body:**
```json
{
  "message": "What is 5 + 3?"
}
```

**Response:**
```json
{
  "result": "The answer is 8"
}
```

**Examples:**

**Tool usage:**
```bash
POST /ask
{"message": "What is 15 + 27?"}
# LLM decides to use Addition tool
```

**Resource usage:**
```bash
POST /ask
{"message": "Show me my calculation history"}
# Client detects "history" keyword, fetches math://calculation-history resource
```

**Prompt template usage:**
```bash
POST /ask
{"message": "Analyze my calculation patterns"}
# Client detects "analyze" keyword, applies analyze_calculation_patterns prompt
```

---

## 🧪 Testing All Endpoints

### Option 1: Web Browser
```bash
# Start server
python frontend_api.py

# Visit in browser:
http://localhost:8000/tools
http://localhost:8000/resources
http://localhost:8000/prompts
http://localhost:8000/mcp-flow
```

### Option 2: Test Script
```bash
# Start server in one terminal
python frontend_api.py

# Run test script in another terminal
python test_api_endpoints.py
```

### Option 3: curl
```bash
# Get tools
curl http://localhost:8000/tools

# Get resources
curl http://localhost:8000/resources

# Get prompts
curl http://localhost:8000/prompts

# Get flow explanation
curl http://localhost:8000/mcp-flow

# Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"message": "What is 5 + 3?"}'
```

---

## 📊 Quick Reference

| Endpoint | Method | Purpose | LLM Access |
|----------|--------|---------|------------|
| `/` | GET | Frontend UI | N/A |
| `/tools` | GET | List invokable tools | ✅ Direct |
| `/resources` | GET | List fetchable resources | ❌ Via client |
| `/prompts` | GET | List prompt templates | ❌ Via client |
| `/mcp-flow` | GET | Explain architecture | N/A |
| `/ask` | POST | Query the agent | N/A |

---

## 🎯 Key Takeaways

### Tools (LLM Controlled)
- ✅ LLM **sees** tool schemas
- ✅ LLM **decides** when to invoke
- ✅ **Agentic** behavior
- Example: "What is 5+3?" → LLM invokes Addition tool

### Resources (Client Controlled)
- ❌ LLM does **not see** resource URIs
- ❌ Client code **decides** when to fetch
- ❌ **Pre-programmed** keyword detection
- Example: "Show history" → Client fetches math://calculation-history

### Prompts (Client Controlled)
- ❌ LLM does **not see** prompt definitions
- ❌ Client code **decides** when to apply
- ❌ **Pre-programmed** keyword detection
- Example: "Analyze patterns" → Client applies analyze_calculation_patterns

---

## 🚀 Next Steps

1. **Explore endpoints**: Visit each URL to see what data is available
2. **Read MCP_FLOW_EXPLAINED.md**: Deep dive into how each component works
3. **Check logs**: Run server and watch detailed logging of each step
4. **Test prompts**: Try the example prompts in MCP_INTEGRATION_GUIDE.md

---

## 📚 Related Documentation

- `MCP_FLOW_EXPLAINED.md` - Detailed flow diagrams and explanations
- `MCP_INTEGRATION_GUIDE.md` - Usage guide with test prompts
- `Tool_Flow.md` - Technical details of MCP server lifecycle
- `README.md` - Main project documentation
