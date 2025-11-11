# MCP Primitives: Tools, Resources, and Prompts

## Overview: The 3 MCP Primitives

MCP provides three powerful primitives that work together:

| Primitive | **Who Invokes** | **When** | **Purpose** |
|-----------|----------------|----------|-------------|
| **🛠️ Tools** | **AI/LLM** | During agent reasoning | Execute actions, perform calculations |
| **📦 Resources** | **Client/App** | Before sending to LLM | Inject dynamic context data |
| **💬 Prompts** | **Client/App** | Before sending to LLM | Pre-formatted prompt templates |

---

## 1. 🛠️ **TOOLS** (AI-Invoked)

### How They Work
- **Discovered at startup**: `client.get_tools()` fetches all 53 tools
- **Sent to LLM**: LLM receives tool schemas (name, description, parameters)
- **LLM decides**: AI chooses which tools to call based on user question
- **Auto-executed**: Framework executes tool and returns result to LLM

### Sample Questions That Invoke Tools

```bash
# ✅ Math Tools (Addition, Subtraction, Multiplication, Division)
"What is 25 + 17?"
"Calculate 100 - 43"
"What's 12 times 8?"
"Divide 144 by 12"

# ✅ Square Tool (from Azure MCP)
"What is 15 squared?"
"Calculate the square of 25"

# ✅ Complex calculations using multiple tools
"What is (5 + 3) * 4?"
"Calculate a^2 + b^2 where a=3, b=4"
```

### Trace Example
```
[1] 🧠 AI THINKING & DECISION
    🎯 DECISION: Call 2 tool(s)
    🛠️  Tool #1: Square (Server: azure_mcp)
        Args: {'a': 5}
    🛠️  Tool #2: Square (Server: azure_mcp)
        Args: {'a': 6}

[2] ✅ TOOL RESULT: Square → 25
[3] ✅ TOOL RESULT: Square → 36
```

---

## 2. 📦 **RESOURCES** (Client-Invoked)

### How They Work
- **Client detects keywords** in user question
- **Before LLM call**: Client fetches resource data from MCP server
- **Injected into prompt**: Resource content added to user message
- **LLM sees enriched context**: AI can reference the data

### Available Resources

| URI | Keywords to Trigger | What It Provides |
|-----|---------------------|------------------|
| `math://calculation-history` | "history", "calculations" | Past calculations in this session |
| `math://server-metrics` | "metrics", "server", "performance" | Real-time server stats |
| `math://daily-math-challenge` | "challenge", "daily", "today" | Today's math problem |
| `math://user-session-stats` | "stats", "statistics", "session" | User session summary |

### Sample Questions That Invoke Resources

```bash
# ✅ Calculation History Resource
"Show me my calculation history"
"What calculations have I done?"
"List all my previous calculations"

# ✅ Server Metrics Resource
"What are the server metrics?"
"Show server performance stats"
"How many operations have been performed?"

# ✅ Daily Challenge Resource
"What's today's math challenge?"
"Show me the daily challenge"
"Give me today's problem"

# ✅ Session Stats Resource
"Show my session statistics"
"What's my session summary?"
"How many calculations did I do?"

# ✅ Combined (Resource + Tools)
"What is 15 squared? Show me calculation history"
"Calculate 5 + 3 and display my stats"
```

### Trace Example
```
🔍 RESOURCE DETECTION: Potential resource request detected
📦 RESOURCE INVOCATION: Fetching resource 'math://calculation-history'
✅ RESOURCE SUCCESS: Retrieved 256 characters
📄 Resource Preview: No calculations have been performed yet...
📌 Message enhanced with resource data
```

---

## 3. 💬 **PROMPTS** (Client-Invoked)

### How They Work
- **Client detects keywords** in user question
- **Before LLM call**: Client calls `get_prompt()` to get template
- **Replaces message**: Prompt template becomes the new message
- **Original question**: Appended as context

### Available Prompt Templates

| Name | Keywords to Trigger | What It Does |
|------|---------------------|--------------|
| `analyze_calculation_patterns` | "analyze", "pattern" | Analyzes user's calculation patterns |
| `performance_report` | "report", "performance" | Generates performance summary |
| `challenge_with_context` | (not auto-triggered) | Creates personalized challenge |

### Sample Questions That Invoke Prompts

```bash
# ✅ Pattern Analysis Prompt
"Analyze my calculation patterns"
"What patterns do you see in my work?"
"Show me my calculation analysis"

# ✅ Performance Report Prompt
"Generate a performance report"
"Show me the performance report"
"Create a report of my work"

# ⚠️ Note: Prompts in current implementation have limited keyword triggers
# You can expand the mapping in client.py lines 210-220
```

### Trace Example
```
🎯 PROMPT DETECTION: Potential prompt template request detected
💬 PROMPT INVOCATION: Using prompt template 'analyze_calculation_patterns'
✅ PROMPT SUCCESS: Template retrieved successfully
📄 Prompt Template Preview: You are a math learning assistant...
📌 Message replaced with prompt template + original context
```

---

## 🎯 **COMPLETE EXAMPLES**

### Example 1: Tool Only
```
USER: "What is 5 + 3?"

FLOW:
1. Client sends to LLM with tool schemas
2. LLM decides to call Addition tool
3. Tool executes: Addition(a=5, b=3)
4. Returns: 8
5. LLM responds: "5 + 3 = 8"

TRACE:
✅ Tools Invoked by AI: 1
📦 Resources Invoked by Client: 0
💬 Prompts Invoked by Client: 0
```

### Example 2: Resource + Tools
```
USER: "What is 15 squared? Show me calculation history"

FLOW:
1. Client detects "history" keyword
2. Fetches math://calculation-history resource
3. Enhances message with resource data
4. Sends to LLM with tools
5. LLM calls Square tool (a=15)
6. Returns: 225 + history data

TRACE:
✅ Tools Invoked by AI: 1
📦 Resources Invoked by Client: 1 (math://calculation-history)
💬 Prompts Invoked by Client: 0
```

### Example 3: Prompt + Resources
```
USER: "Analyze my calculation patterns"

FLOW:
1. Client detects "analyze" + "pattern" keywords
2. Calls get_prompt("analyze_calculation_patterns")
3. Prompt template fetches calculation history resource
4. Template creates structured prompt for LLM
5. LLM analyzes and provides insights

TRACE:
✅ Tools Invoked by AI: 0
📦 Resources Invoked by Client: 1 (embedded in prompt)
💬 Prompts Invoked by Client: 1 (analyze_calculation_patterns)
```

### Example 4: All Three Combined
```
USER: "Generate a performance report and calculate 5 squared"

FLOW:
1. Client detects "report" + "performance" keywords
2. Calls get_prompt("performance_report")
3. Prompt fetches server metrics + history resources
4. Enhanced prompt sent to LLM with tools
5. LLM calls Square tool (a=5)
6. LLM creates report with metrics + calculation

TRACE:
✅ Tools Invoked by AI: 1 (Square)
📦 Resources Invoked by Client: 2 (metrics, history via prompt)
💬 Prompts Invoked by Client: 1 (performance_report)
```

---

## 📝 **Testing Commands**

Open http://127.0.0.1:8000 and try these:

### Test Tools Only
```
What is 25 + 17?
Calculate 144 divided by 12
What's 15 squared?
```

### Test Resources Only
```
Show me my calculation history
What are the server metrics?
Display my session statistics
```

### Test Prompts Only
```
Analyze my calculation patterns
Generate a performance report
```

### Test Combinations
```
What is 10 + 5? Show me my calculation history
Calculate 8 squared and analyze my patterns
Generate a performance report and calculate 7 times 6
```

---

## 🔧 **Implementation Details**

### Where Keywords Are Detected

**Resources** (client.py lines 165-205):
```python
resource_keywords = {
    "history": "math://calculation-history",
    "metrics": "math://server-metrics",
    "challenge": "math://daily-math-challenge",
    "statistics": "math://user-session-stats"
}
```

**Prompts** (client.py lines 210-245):
```python
prompt_mapping = {
    ("analyze", "pattern"): ("analyze_calculation_patterns", {}),
    ("report", "performance"): ("performance_report", {}),
}
```

### Where Resources Are Defined

See `math_server.py` lines 150-263:
- `@mcp.resource("math://calculation-history")`
- `@mcp.resource("math://server-metrics")`
- `@mcp.resource("math://daily-math-challenge")`
- `@mcp.resource("math://user-session-stats")`

### Where Prompts Are Defined

See `math_server.py` lines 268-340:
- `@mcp.prompt("analyze_calculation_patterns")`
- `@mcp.prompt("challenge_with_context")`
- `@mcp.prompt("performance_report")`

---

## 💡 **Key Differences**

| Aspect | Tools | Resources | Prompts |
|--------|-------|-----------|---------|
| **Invoked By** | AI/LLM | Client | Client |
| **When** | During reasoning | Before LLM call | Before LLM call |
| **Purpose** | Execute actions | Inject context | Format prompts |
| **LLM Sees** | Tool schemas | Resource content | Prompt template |
| **Decision** | AI decides | Client decides | Client decides |
| **Dynamic** | Results vary | Content varies | Template + data |

---

## 🚀 **Extending the System**

### Add a New Tool
```python
@mcp.tool(name="Cube")
def cube(a: int) -> int:
    """Calculates the cube of an integer"""
    return a * a * a
```

### Add a New Resource
```python
@mcp.resource("math://recent-errors")
def get_recent_errors() -> str:
    """Returns recent calculation errors"""
    return "Error log data..."
```

### Add a New Prompt
```python
@mcp.prompt(name="tutoring_session")
def tutoring_prompt(topic: str) -> str:
    """Creates a personalized tutoring session"""
    return f"You are teaching {topic}..."
```

---

## 📊 **Best Practices**

1. **Tools**: Use for actions and computations
2. **Resources**: Use for dynamic context that LLM can't access
3. **Prompts**: Use for structured, repeatable prompt patterns
4. **Combine**: Resources in prompts create powerful context-aware templates
5. **Cache**: Tools are cached after first fetch (see `_initialize_tools()`)
