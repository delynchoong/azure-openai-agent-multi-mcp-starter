# MCP Tool Flow Documentation

## Answer: **MCP Servers are DYNAMICALLY initiated** 

Here's the exact flow:

### In `client.py`:

```python
# ❌ At module load time (when Python imports client.py):
# Line 53: This ONLY creates a configuration object, NOT the servers!
client = MultiServerMCPClient(MCP_CLIENT_CONFIG)  # No servers started yet!

# ✅ At request time (when run_agent() is called):
# Line 73: THIS is when servers are actually spawned!
tools = await client.get_tools()  # Servers start HERE!
```

### The Complete Lifecycle:

#### **1. Module Import Time (Pre-configured, NOT initiated)**
```python
# When client.py is imported:
client = MultiServerMCPClient(MCP_CLIENT_CONFIG)
```
- ✅ Configuration is stored
- ❌ No subprocess spawned
- ❌ No connection established
- ❌ No tools loaded

#### **2. Request Time (Dynamically initiated)**
```python
# When run_agent() is called:
tools = await client.get_tools()
```

**What happens internally:**
1. `get_tools()` calls `load_mcp_tools()` for each server
2. `load_mcp_tools()` calls `create_session(connection)` 
3. `create_session()` spawns the server subprocess:
   ```python
   python math_server.py  # Server process starts NOW!
   ```
4. Connects via stdin/stdout
5. Sends MCP protocol message: "list_tools"
6. Math server responds with: `[Addition, Subtraction, Multiplication, Division, Square]`
7. Session ends, subprocess may terminate (depends on implementation)

#### **3. Tool Invocation Time (New session per tool call)**
```python
# When agent calls a tool (e.g., Addition):
```
- **A NEW session is created** 
- Server subprocess is spawned again (or reused if still running)
- Tool is called via MCP protocol
- Result is returned
- Session closes

### Visual Timeline:

```
📦 Application Start (python frontend_api.py)
  ├─ Import client.py
  ├─ client = MultiServerMCPClient(config)  ← Config stored, NO servers started
  └─ Ready to accept requests

🌐 User asks "What is 5 + 3?"
  ├─ run_agent() called
  ├─ tools = await client.get_tools()  ← 🔴 SERVERS START HERE!
  │   ├─ Spawn: python math_server.py
  │   ├─ Connect via stdio
  │   ├─ Send: list_tools
  │   └─ Receive: [Addition, Subtraction, ...]
  ├─ Agent decides to use "Addition"
  ├─ Tool call triggers NEW session  ← 🔴 SERVERS MAY RESTART!
  │   ├─ Spawn/reuse: python math_server.py
  │   ├─ Send: call_tool("Addition", {a: 5, b: 3})
  │   └─ Receive: 8
  └─ Return answer: "The answer is 8"
```

### Key Insight:

**The servers are "lazy-loaded" (on-demand):**
- Configuration happens at import time
- **Server spawning happens at request time**
- Each tool call may create a new session (and potentially a new subprocess)

This is why it's called **dynamic** - the servers only run when needed, not continuously in the background!

---

## How the Math MCP Server Gets Invoked

### 1. **Configuration** (client.py & frontend_api.py)
```python
MCP_CLIENT_CONFIG = {
    "math": {
        "command": "python",  # Command to run
        "args": [os.path.join(os.path.dirname(__file__), "math_server.py")],  # Script path
        "transport": "stdio",  # Communication method
    }
}
```

### 2. **Client Initialization**
```python
client = MultiServerMCPClient(MCP_CLIENT_CONFIG)
```
This creates a client that will **automatically spawn** the math_server.py process when needed.

### 3. **Getting Tools** 
```python
tools = await client.get_tools()
```
When you call `get_tools()`, the `MultiServerMCPClient`:
- Spawns `python math_server.py` as a subprocess
- Connects to it via stdin/stdout (stdio)
- Queries available tools (Addition, Subtraction, Multiplication, Division, Square)
- Returns them as LangChain tools

### 4. **Using Tools** (in run_agent)
```python
agent = create_react_agent(model, tools)
agent_response = await agent.ainvoke({"messages": message})
```
The agent decides which math tool to use based on the user's question.

## The Flow

```
User asks "What is 5 + 3?"
    ↓
frontend_api.py receives request
    ↓
client.run_agent() is called
    ↓
MultiServerMCPClient spawns math_server.py subprocess
    ↓
Agent gets tools: [Addition, Subtraction, ...]
    ↓
Agent chooses "Addition" tool
    ↓
Client sends request to math_server.py via stdio
    ↓
math_server.py executes add(5, 3)
    ↓
Returns 8 to client
    ↓
Agent returns "The answer is 8"
```

## MCP Server Configuration

### Math Server (Inline Configuration)
Located in `client.py` and `frontend_api.py`:
```python
"math": {
    "command": "python",
    "args": [os.path.join(os.path.dirname(__file__), "math_server.py")],
    "transport": "stdio",
}
```

### Azure AI Foundry Server (External Configuration)
Located in `.vscode/mcp.json`:
```json
{
  "servers": {
    "mcp_foundry_server": {
      "type": "stdio",
      "command": "uvx",
      "args": [
        "--prerelease=allow",
        "--from",
        "git+https://github.com/azure-ai-foundry/mcp-foundry.git",
        "run-azure-ai-foundry-mcp",
        "--envFile",
        "${workspaceFolder}/.env"
      ]
    }
  }
}
```

Both configurations are loaded and merged at runtime, making all tools available to the agent.
