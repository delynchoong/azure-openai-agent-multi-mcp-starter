# MCP Flow: How Tools, Resources, and Prompts Reach the LLM

## 🎯 Quick Summary

| Component | LLM Sees? | LLM Controls? | Who Decides? |
|-----------|-----------|---------------|--------------|
| **Tools** | ✅ Yes (as functions) | ✅ Yes (can invoke) | **LLM decides** when to call |
| **Resources** | ❌ No (only content) | ❌ No | **Client code decides** when to fetch |
| **Prompts** | ❌ No (only result) | ❌ No | **Client code decides** when to apply |

---

## 📊 Flow Diagram

### TOOLS Flow (LLM has Agency)

```
┌─────────────────────────────────────────────────────────────────────┐
│ MCP Server (math_server.py)                                        │
│                                                                     │
│  @mcp.tool(name="Addition")                                        │
│  def add(a: int, b: int) -> int:                                   │
│      return a + b                                                   │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    1. Server spawned via stdio
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ Client (client.py)                                                  │
│                                                                     │
│  tools = await client.get_tools()                                  │
│  # Returns: [Addition(a, b), Subtraction(a, b), ...]               │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    2. Tools converted to LangChain format
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ ReAct Agent                                                         │
│                                                                     │
│  agent = create_react_agent(model, tools)                          │
│  # Agent has tools in its system prompt                            │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    3. Agent sends prompt with tool schemas
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ LLM (Azure OpenAI GPT-4)                                           │
│                                                                     │
│  System: You have these tools:                                     │
│    - Addition(a: int, b: int) -> int                               │
│    - Subtraction(a: int, b: int) -> int                            │
│                                                                     │
│  User: What is 5 + 3?                                              │
│                                                                     │
│  LLM Thinks: "I need to use Addition tool"                         │
│  LLM Returns: tool_call(name="Addition", args={a: 5, b: 3})       │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    4. LLM DECIDES to invoke tool
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ Tool Execution (via MCP)                                           │
│                                                                     │
│  LangChain → MCP Client → math_server.py.add(5, 3) → Returns 8    │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    5. Result returned to LLM
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ LLM (Azure OpenAI GPT-4)                                           │
│                                                                     │
│  Tool Result: 8                                                    │
│  LLM Thinks: "The answer is 8"                                     │
│  LLM Returns: "The answer is 8"                                    │
└─────────────────────────────────────────────────────────────────────┘
```

**Key Point:** LLM **sees and controls** tool invocation.

---

### RESOURCES Flow (Client Code has Agency)

```
┌─────────────────────────────────────────────────────────────────────┐
│ MCP Server (math_server.py)                                        │
│                                                                     │
│  @mcp.resource("math://calculation-history")                       │
│  def get_calculation_history() -> str:                             │
│      return "1. Addition: 5+3=8\n2. Multiplication: 4×7=28"        │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ User Input                                                          │
│                                                                     │
│  "Show me my calculation history"                                  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    1. User message arrives at client
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ Client Code (client.py line 80-110)                                │
│                                                                     │
│  if "history" in message_lower:  # ← CLIENT CODE DECIDES           │
│      resources = await client.get_resources(                       │
│          server_name="math",                                        │
│          uris="math://calculation-history"                          │
│      )                                                              │
│      resource_content = resources[0].as_string()                   │
│                                                                     │
│      # INJECT into message                                         │
│      enhanced_message = f"{message}\n\n[Resource Data]:\n          │
│                          {resource_content}"                        │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    2. Resource fetched from MCP server
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ Enhanced Message sent to LLM                                       │
│                                                                     │
│  "Show me my calculation history                                   │
│                                                                     │
│   [Resource Data from math://calculation-history]:                 │
│   1. Addition: 5+3=8                                               │
│   2. Multiplication: 4×7=28"                                       │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ LLM (Azure OpenAI GPT-4)                                           │
│                                                                     │
│  LLM sees: Full message with embedded data                         │
│  LLM does NOT know this came from a "resource"                     │
│  LLM does NOT have ability to fetch resources itself               │
│                                                                     │
│  LLM Returns: "You've performed 2 calculations:                    │
│                1. 5+3=8 (Addition)                                  │
│                2. 4×7=28 (Multiplication)"                         │
└─────────────────────────────────────────────────────────────────────┘
```

**Key Point:** LLM **only sees the content**, not the resource itself. Client code decides when to fetch.

---

### PROMPTS Flow (Client Code has Agency)

```
┌─────────────────────────────────────────────────────────────────────┐
│ MCP Server (math_server.py)                                        │
│                                                                     │
│  @mcp.prompt(name="analyze_calculation_patterns")                  │
│  def analyze_patterns_prompt() -> str:                             │
│      history = get_calculation_history()                           │
│      return f"Analyze this history: {history}..."                  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ User Input                                                          │
│                                                                     │
│  "Analyze my calculation patterns"                                 │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    1. User message arrives at client
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ Client Code (client.py line 112-135)                               │
│                                                                     │
│  if "analyze" in message_lower:  # ← CLIENT CODE DECIDES           │
│      prompt_messages = await client.get_prompt(                    │
│          server_name="math",                                        │
│          prompt_name="analyze_calculation_patterns"                 │
│      )                                                              │
│                                                                     │
│      # REPLACE original message with template                      │
│      prompt_text = "\n".join([msg.content for msg in prompts])    │
│      message = f"{prompt_text}\n\nOriginal: {original_message}"   │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    2. Prompt template fetched and expanded
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ Enhanced Message sent to LLM                                       │
│                                                                     │
│  "You are a math learning assistant. Analyze user's patterns:      │
│                                                                     │
│   [Calculation History]:                                           │
│   1. Addition: 5+3=8                                               │
│   2. Multiplication: 4×7=28                                        │
│                                                                     │
│   Based on this history:                                           │
│   1. What operations is user practicing most?                      │
│   2. Suggest practice problems...                                  │
│                                                                     │
│   Original Question: Analyze my calculation patterns"              │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ LLM (Azure OpenAI GPT-4)                                           │
│                                                                     │
│  LLM sees: Expanded prompt template with instructions              │
│  LLM does NOT know this came from a "prompt template"              │
│  LLM does NOT have ability to fetch prompts itself                 │
│                                                                     │
│  LLM Returns: "Based on your history, you're practicing:           │
│                - Basic arithmetic (Addition, Multiplication)        │
│                - Suggested practice: Try division and..."          │
└─────────────────────────────────────────────────────────────────────┘
```

**Key Point:** LLM **only sees the expanded template**, not the prompt itself. Client code decides when to apply.

---

## 🔍 Where This Happens in Code

### Tools (Automatic - LLM Controlled)

**File:** `client.py` lines 73-79
```python
# Get tools - LLM will control these
tools = await client.get_tools()
agent = create_react_agent(model, tools)  # ← Tools given to agent
```

### Resources (Manual - Client Controlled)

**File:** `client.py` lines 88-110
```python
# Check if user is requesting a resource
if "history" in message_lower:
    resources = await client.get_resources(server_name="math", uris="math://calculation-history")
    resource_content = resources[0].as_string()
    message = f"{message}\n\n[Resource Data]:\n{resource_content}"  # ← Inject into message
```

### Prompts (Manual - Client Controlled)

**File:** `client.py` lines 112-135
```python
# Check if user is requesting a prompt template
if "analyze" in message_lower:
    prompt_messages = await client.get_prompt(server_name="math", prompt_name="analyze_calculation_patterns")
    prompt_text = "\n".join([msg.content for msg in prompt_messages])
    message = f"{prompt_text}\n\nOriginal: {original_message}"  # ← Replace message
```

---

## 🌐 API Endpoints

Visit these URLs when server is running:

### 1. `/tools` - List all tools
```bash
GET http://localhost:8000/tools
```
**Returns:** List of tools the LLM can directly invoke
```json
{
  "tools": [
    {"name": "Addition", "description": "Adds two integers"},
    {"name": "Subtraction", "description": "Subtracts two integers"},
    ...
  ]
}
```

### 2. `/resources` - List all resources
```bash
GET http://localhost:8000/resources
```
**Returns:** List of resources that client code can fetch
```json
{
  "resources": [
    {
      "uri": "math://calculation-history",
      "description": "Runtime session data",
      "llm_accessible": "Only via MCP - LLM cannot access this without the server"
    },
    ...
  ]
}
```

### 3. `/prompts` - List all prompt templates
```bash
GET http://localhost:8000/prompts
```
**Returns:** List of prompt templates that client code can apply
```json
{
  "prompts": [
    {
      "name": "analyze_calculation_patterns",
      "description": "Analyzes user's calculation patterns",
      "requires_resources": ["math://calculation-history"]
    },
    ...
  ]
}
```

### 4. `/mcp-flow` - Detailed flow explanation
```bash
GET http://localhost:8000/mcp-flow
```
**Returns:** Complete explanation of how each component flows to LLM

---

## 🎓 Key Insights

### Why Resources and Prompts Aren't Directly Exposed to LLM

1. **Performance:** Fetching resources on every LLM call would be expensive
2. **Control:** Client code can decide WHEN to fetch based on context
3. **Relevance:** Not all resources are relevant to every query
4. **Privacy:** Client can filter what data reaches the LLM

### Future Enhancement: Expose as Tools

You COULD expose resources and prompts as tools:

```python
@mcp.tool(name="GetCalculationHistory")
def get_history_tool() -> str:
    """Retrieves calculation history from current session"""
    return get_calculation_history()
```

Then LLM would have **agency** to decide when to fetch the resource!

**Trade-off:**
- ✅ LLM decides when resource is needed (smarter)
- ❌ More token usage (every tool call is expensive)
- ❌ LLM might fetch unnecessarily

---

## 🧪 Test the Flow

### Test Tools (LLM Controlled)
```
Visit: http://localhost:8000
Ask: "What is 5 + 3?"

Check logs: You'll see LLM DECIDED to use Addition tool
```

### Test Resources (Client Controlled)
```
Visit: http://localhost:8000
Ask: "Show my calculation history"

Check logs: You'll see CLIENT CODE detected "history" keyword and fetched resource
```

### Test Prompts (Client Controlled)
```
Visit: http://localhost:8000
Ask: "Analyze my calculation patterns"

Check logs: You'll see CLIENT CODE detected "analyze" keyword and applied prompt template
```

---

## 📊 Summary Table

| Aspect | Tools | Resources | Prompts |
|--------|-------|-----------|---------|
| **Defined in** | `@mcp.tool` | `@mcp.resource` | `@mcp.prompt` |
| **Fetched by** | `client.get_tools()` | `client.get_resources()` | `client.get_prompt()` |
| **LLM sees** | Function schema | Only content | Only expanded template |
| **LLM controls** | ✅ Yes | ❌ No | ❌ No |
| **Decision maker** | LLM | Client code | Client code |
| **When invoked** | LLM decides | Keyword detection | Keyword detection |
| **Agency** | Agentic | Pre-programmed | Pre-programmed |
| **Use case** | Calculations, actions | Dynamic data, context | Structured instructions |

