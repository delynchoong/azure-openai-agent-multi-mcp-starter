# MCP Inspector Testing Guide

## Overview
The **MCP Inspector** is the official tool for testing and debugging MCP (Model Context Protocol) servers. It provides an interactive UI to explore tools, resources, and prompts.

---

## Installation & Usage

### 1. Run MCP Inspector with npx (Recommended)
No installation needed - run directly:

```powershell
npx @modelcontextprotocol/inspector
```

This opens a browser UI at `http://localhost:5173`

---

## Testing Your MCP Servers

### Option A: Test Math Server (Python-based)

#### **Step 1: Start Math Server**
```powershell
# In terminal 1:
.\venv\Scripts\python.exe .\math_server.py
```

#### **Step 2: Launch Inspector**
```powershell
# In terminal 2:
npx @modelcontextprotocol/inspector
```

#### **Step 3: Connect in Browser**
1. Open http://localhost:5173
2. Select "**SSE (Server-Sent Events)**" transport
3. Enter URL: `http://localhost:8000/sse`
4. Click **Connect**

#### **Expected Results:**
- ✅ **5 Tools**: Addition, Subtraction, Multiplication, Division, Square
- ✅ **7 Resources**: calculation-history, server-metrics, daily-challenge, user-session-stats, formulas, operations, constants
- ✅ **6 Prompts**: solve_equation, word_problem, explain_operation, analyze_calculation_patterns, challenge_with_context, performance_report

---

### Option B: Test Azure AI Foundry MCP Server (uvx-based)

#### **Step 1: Create MCP Config File**
Create `inspector-config.json`:

```json
{
  "mcpServers": {
    "azure_foundry": {
      "command": "C:\\Users\\nag\\Documents\\OneGit\\MCP\\azure-openai-agent-multi-mcp-starter\\venv\\Scripts\\uvx.exe",
      "args": [
        "--prerelease=allow",
        "--from",
        "git+https://github.com/azure-ai-foundry/mcp-foundry.git",
        "run-azure-ai-foundry-mcp",
        "--envFile",
        "C:\\Users\\nag\\Documents\\OneGit\\MCP\\azure-openai-agent-multi-mcp-starter\\.env"
      ]
    }
  }
}
```

⚠️ **Replace paths** with your actual workspace path!

#### **Step 2: Launch Inspector with Config**
```powershell
npx @modelcontextprotocol/inspector inspector-config.json
```

#### **Step 3: Connect in Browser**
1. Open http://localhost:5173
2. Select "**azure_foundry**" from the dropdown
3. Click **Connect**

#### **Expected Results:**
- ✅ **48 Azure AI Tools**: list_models_from_model_catalog, list_agents, run_text_eval, list_finetuning_jobs, query_index, etc.

---

### Option C: Test Both Servers Together

#### **Step 1: Create Multi-Server Config**
Create `inspector-multi-config.json`:

```json
{
  "mcpServers": {
    "math_server": {
      "url": "http://localhost:8000/sse",
      "transport": "sse"
    },
    "azure_foundry": {
      "command": "C:\\Users\\nag\\Documents\\OneGit\\MCP\\azure-openai-agent-multi-mcp-starter\\venv\\Scripts\\uvx.exe",
      "args": [
        "--prerelease=allow",
        "--from",
        "git+https://github.com/azure-ai-foundry/mcp-foundry.git",
        "run-azure-ai-foundry-mcp",
        "--envFile",
        "C:\\Users\\nag\\Documents\\OneGit\\MCP\\azure-openai-agent-multi-mcp-starter\\.env"
      ]
    }
  }
}
```

#### **Step 2: Start Math Server**
```powershell
# Terminal 1:
.\venv\Scripts\python.exe .\math_server.py
```

#### **Step 3: Launch Inspector**
```powershell
# Terminal 2:
npx @modelcontextprotocol/inspector inspector-multi-config.json
```

#### **Step 4: Connect in Browser**
1. Open http://localhost:5173
2. Select "**math_server**" to test math tools
3. Switch to "**azure_foundry**" to test Azure AI tools

#### **Expected Results:**
- ✅ **Total 53 Tools** (5 math + 48 Azure)
- ✅ **7 Resources** (from math server)
- ✅ **6 Prompts** (from math server)

---

## What to Test in Inspector

### 🛠️ Testing Tools (AI-invoked)

1. **Navigate to "Tools" tab**
2. **Select a tool** (e.g., `Addition`)
3. **Fill in parameters**:
   - `a`: 25
   - `b`: 17
4. **Click "Call Tool"**
5. **Verify result**: `42`

**Test all math tools:**
- Addition: `25 + 17 = 42`
- Subtraction: `50 - 13 = 37`
- Multiplication: `12 * 8 = 96`
- Division: `100 / 5 = 20`
- Square: `15² = 225`

**Test Azure AI tools:**
- `list_models_from_model_catalog` (no params)
- `list_agents` (no params)
- `list_finetuning_jobs` (requires Azure config)

---

### 📦 Testing Resources (Client-invoked)

1. **Navigate to "Resources" tab**
2. **Select a resource** (e.g., `math://calculation-history`)
3. **Click "Read Resource"**
4. **Verify response**: Should show JSON with calculation history

**Test all resources:**
- `math://calculation-history` → Recent calculations
- `math://server-metrics` → Server stats (uptime, memory, etc.)
- `math://daily-math-challenge` → Today's challenge
- `math://user-session-stats` → Session statistics
- `math://formulas` → Mathematical formulas reference
- `math://operations` → Available operations list
- `math://constants` → Mathematical constants

---

### 💬 Testing Prompts (Client-invoked)

1. **Navigate to "Prompts" tab**
2. **Select a prompt** (e.g., `solve_equation`)
3. **Fill in arguments** (if required):
   - For `solve_equation`: `equation: "x + 5 = 12"`
4. **Click "Get Prompt"**
5. **Verify template**: Should show prompt with equation inserted

**Test all prompts:**
- `solve_equation` → Provides solving steps
- `word_problem` → Converts text to math
- `explain_operation` → Explains how operations work
- `analyze_calculation_patterns` → Pattern analysis template
- `challenge_with_context` → Personalized challenge
- `performance_report` → Usage report template

---

## Troubleshooting

### Issue: Inspector won't connect to math_server
**Solution:**
1. Ensure math_server is running: `.\venv\Scripts\python.exe .\math_server.py`
2. Check URL is correct: `http://localhost:8000/sse`
3. Verify transport type: **SSE (Server-Sent Events)**

### Issue: Azure MCP server fails to load
**Solution:**
1. Check uvx.exe path is correct in config file
2. Verify .env file exists and has Azure credentials
3. Test uvx manually:
   ```powershell
   .\venv\Scripts\uvx.exe --version
   ```

### Issue: "Connection refused" error
**Solution:**
1. Check firewall settings
2. Ensure no other process is using port 5173
3. Try restarting Inspector

### Issue: Tools show but fail to execute
**Solution:**
1. Check server logs for errors
2. Verify parameters match expected types
3. Ensure server has necessary permissions/credentials

---

## Comparison: Inspector vs Your Frontend

| Feature | MCP Inspector | Your Frontend |
|---------|---------------|---------------|
| **Purpose** | Test/debug MCP servers | Show AI execution flow |
| **Tools** | ✅ Interactive testing | ✅ AI automatically calls |
| **Resources** | ✅ Manual fetching | ✅ Auto-fetched by keywords |
| **Prompts** | ✅ Template preview | ✅ Auto-invoked by keywords |
| **Execution Trace** | ❌ No trace | ✅ Step-by-step visualization |
| **AI Integration** | ❌ No AI | ✅ Azure OpenAI gpt-4o |
| **Use Case** | Development/QA | Production demo |

---

## Quick Test Commands

### Test Math Server Connectivity
```powershell
# Check if server is running
curl http://localhost:8000/health

# Expected: {"status": "ok"}
```

### Test Tool Caching
```powershell
# First request (should take ~14 seconds)
Invoke-RestMethod -Uri "http://localhost:8000/tools" -Method Get

# Second request (should be <1ms)
Invoke-RestMethod -Uri "http://localhost:8000/tools" -Method Get
```

### Verify All 53 Tools Available
```powershell
$tools = Invoke-RestMethod -Uri "http://localhost:8000/tools" -Method Get
$tools.Count
# Expected: 53 (5 math + 48 Azure)
```

---

## Best Practices

1. **Start Simple**: Test math_server first (easier to debug)
2. **Test Incrementally**: Tools → Resources → Prompts
3. **Check Logs**: Watch terminal output for errors
4. **Verify All Primitives**: Ensure all 3 types work (tools, resources, prompts)
5. **Compare Results**: Inspector vs your frontend should match
6. **Use Config Files**: Easier to switch between server configurations
7. **Document Issues**: Note any failures for debugging

---

## Next Steps After Testing

Once Inspector confirms your servers work:

1. ✅ **Tools tested** → AI can call them automatically
2. ✅ **Resources tested** → Client fetches on keyword detection
3. ✅ **Prompts tested** → Client applies templates on keyword detection
4. ✅ **Multi-server tested** → Both math + Azure AI working together

Then test the full flow in your frontend:
- Ask questions that trigger tools: `"What is 25 + 17?"`
- Ask questions that fetch resources: `"Show me calculation history"`
- Ask questions that use prompts: `"Analyze my patterns"`
- Ask combined questions: `"Generate performance report and calculate 15 squared"`

Your execution tracer will show the complete AI ↔ MCP flow!

---

## Resources

- **MCP Inspector Repo**: https://github.com/modelcontextprotocol/inspector
- **MCP Documentation**: https://modelcontextprotocol.io
- **Your Guides**: 
  - `MCP_PRIMITIVES_GUIDE.md` - Explains tools, resources, prompts
  - `MCP_INTEGRATION_GUIDE.md` - Integration architecture
  - `Tool_Flow.md` - Tool execution flow

---

**Happy Testing! 🚀**
