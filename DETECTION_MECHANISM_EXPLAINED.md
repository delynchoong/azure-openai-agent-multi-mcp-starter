# Resource & Prompt Detection Mechanism Explained

## TL;DR Answer

**Resources and Prompts:** ❌ **NOT detected by LLM** - ✅ **Detected by KEYWORD matching**

**Tools:** ✅ **Detected by LLM** - The AI decides which tools to call based on reasoning

---

## How It Works: The Three Detection Methods

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER ASKS A QUESTION                         │
│        "Show me calculation history and solve 15 squared"       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  CLIENT-SIDE PREPROCESSING                      │
│                    (BEFORE LLM SEES IT)                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────┴─────────┐
                    │                   │
                    ▼                   ▼
        ┌───────────────────┐   ┌──────────────────┐
        │ KEYWORD DETECTION │   │ KEYWORD DETECTION│
        │   (Resources)     │   │    (Prompts)     │
        └───────────────────┘   └──────────────────┘
                    │                   │
                    ▼                   ▼
        "history" found?        "analyze" + "pattern"?
        YES! ✅                 NO ❌
                    │                   │
                    ▼                   │
        Fetch math://              Skip prompts
        calculation-history             │
                    │                   │
                    ▼                   │
        Inject into message             │
                    │                   │
                    └─────────┬─────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│               ENHANCED MESSAGE SENT TO LLM                      │
│                                                                 │
│  "Show me calculation history and solve 15 squared"            │
│                                                                 │
│  [Resource Data from math://calculation-history]:              │
│  {                                                              │
│    "calculations": [                                            │
│      {"operation": "square", "input": 9, "result": 81},        │
│      ...                                                        │
│    ]                                                            │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LLM REASONING & DECISION                     │
│              (AI DECIDES WHICH TOOLS TO CALL)                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                "I need to call the Square tool"
                              │
                              ▼
        ┌─────────────────────────────────────┐
        │    LLM INVOKES TOOL: Square(15)     │
        └─────────────────────────────────────┘
                              │
                              ▼
                        Result: 225
```

---

## Detailed Breakdown

### 1️⃣ **RESOURCES: Keyword Detection (Client-Side)**

**File:** `client.py` lines 165-205

**How it works:**
```python
# Step 1: Check if message contains resource keywords
if any(keyword in message_lower for keyword in ["resource", "history", "metrics", "statistics", "stats", "challenge", "session"]):
    
    # Step 2: Map keywords to resource URIs
    resource_keywords = {
        "history": "math://calculation-history",
        "metrics": "math://server-metrics", 
        "challenge": "math://daily-math-challenge",
        "stats": "math://user-session-stats"
    }
    
    # Step 3: Fetch the matching resource
    for keyword, uri in resource_keywords.items():
        if keyword in message_lower:
            resources = await client.get_resources(server_name="math", uris=uri)
            resource_content = resources[0].as_string()
            
            # Step 4: INJECT resource data into message
            enhanced_message = f"{original_message}\n\n[Resource Data from {uri}]:\n{resource_content}"
            message = enhanced_message
            break
```

**Example:**
- User asks: `"Show me calculation history"`
- Keyword `"history"` detected ✅
- Client fetches `math://calculation-history`
- Resource data INJECTED into message
- LLM receives message WITH resource data already included

**✅ LLM involvement:** NONE - Pure keyword matching!

---

### 2️⃣ **PROMPTS: Keyword Detection (Client-Side)**

**File:** `client.py` lines 207-245

**How it works:**
```python
# Step 1: Check if message contains prompt keywords
if any(keyword in message_lower for keyword in ["analyze", "pattern", "report", "performance"]):
    
    # Step 2: Map keyword combinations to prompts
    prompt_mapping = {
        ("analyze", "pattern"): ("analyze_calculation_patterns", {}),
        ("report", "performance"): ("performance_report", {})
    }
    
    # Step 3: Get the matching prompt template
    for keywords, (prompt_name, args) in prompt_mapping.items():
        if any(kw in message_lower for kw in keywords):
            prompt_messages = await client.get_prompt(
                server_name="math", 
                prompt_name=prompt_name, 
                arguments=args
            )
            
            # Step 4: REPLACE message with template
            prompt_text = "\n".join([msg.content for msg in prompt_messages])
            message = f"{prompt_text}\n\nOriginal Question: {original_message}"
            break
```

**Example:**
- User asks: `"Analyze my calculation patterns"`
- Keywords `"analyze"` + `"pattern"` detected ✅
- Client fetches `analyze_calculation_patterns` prompt template
- Template REPLACES the user's message (with original appended)
- LLM receives the structured prompt template instead

**✅ LLM involvement:** NONE - Pure keyword matching!

---

### 3️⃣ **TOOLS: LLM Decision (AI-Driven)**

**How it works:**
```python
# Tools are ALWAYS sent to the LLM
# The LLM reads the tool descriptions and decides which to call

# Example tool definitions sent to LLM:
tools = [
    {
        "name": "Addition",
        "description": "Adds two integers",
        "parameters": {"a": "int", "b": "int"}
    },
    {
        "name": "Square", 
        "description": "Calculates the square of an integer",
        "parameters": {"a": "int"}
    },
    # ... 51 more tools
]

# LLM reasoning process:
# 1. User wants "15 squared"
# 2. I see a "Square" tool that calculates squares
# 3. I'll call Square(a=15)
# 4. Wait for result
# 5. Return "225" to user
```

**Example:**
- User asks: `"What is 15 squared?"`
- Client sends message + 53 tool definitions to LLM
- **LLM DECIDES:** "I need to call the Square tool with a=15"
- LLM invokes: `Square(a=15)`
- Tool returns: `225`
- LLM responds: "15 squared is 225"

**✅ LLM involvement:** FULL - AI reasoning determines tool calls!

---

## Why This Design?

### **Resources & Prompts = Keyword-Based**
**Reason:** These are **CLIENT-CONTROLLED** context injections
- **Fast:** No LLM call needed
- **Deterministic:** Same keywords = same resources/prompts
- **Efficient:** Happens before LLM sees the message
- **Cost-effective:** No extra API calls

### **Tools = LLM-Based**
**Reason:** These are **AI-CONTROLLED** function calls
- **Intelligent:** LLM decides which tools are needed
- **Dynamic:** Can call multiple tools in sequence
- **Contextual:** Based on full understanding of user intent
- **Flexible:** Can handle complex multi-step reasoning

---

## Code Location Reference

### Resource Detection
**File:** `client.py`
**Lines:** 165-205
**Trigger:** Any of these keywords in user message:
```python
["resource", "history", "metrics", "statistics", "stats", "challenge", "session"]
```

### Prompt Detection  
**File:** `client.py`
**Lines:** 207-245
**Trigger:** Any of these keyword combinations:
```python
("analyze", "pattern")  # → analyze_calculation_patterns
("report", "performance")  # → performance_report
```

### Tool Invocation
**File:** `client.py`
**Lines:** 260-330 (agent execution)
**Trigger:** LLM decides during reasoning
**Tools available:** 53 total (5 math + 48 Azure)

---

## Example Flows

### Example 1: Keywords Trigger Resources + Tools
**User:** `"Show me calculation history and solve 15 squared"`

```
1. Client checks keywords:
   - "history" found ✅
   
2. Client fetches resource:
   - GET math://calculation-history
   - Injects data into message
   
3. Enhanced message sent to LLM:
   "Show me calculation history and solve 15 squared
    
    [Resource Data from math://calculation-history]:
    {...previous calculations...}"
   
4. LLM reads enhanced message + 53 tools

5. LLM decides to call Square(15)

6. Tool returns 225

7. LLM responds with history + calculation result
```

**Detection:**
- Resource: ✅ Keyword-based (client)
- Tool: ✅ LLM-based (AI decision)

---

### Example 2: Keywords Trigger Prompts + Tools
**User:** `"Generate a performance report and calculate 15 squared"`

```
1. Client checks keywords:
   - "report" + "performance" found ✅
   
2. Client fetches prompt template:
   - GET performance_report prompt
   - Template includes server metrics + calculation history
   
3. Message REPLACED with template:
   "Generate a performance and usage report for the Math MCP Server.
    
    === Server Metrics ===
    {uptime, calculations, memory...}
    
    === Calculation History ===
    {...}
    
    Original Question: Generate a performance report and calculate 15 squared"
   
4. LLM reads template + 53 tools

5. LLM decides to call Square(15)

6. Tool returns 225

7. LLM responds with formatted report + calculation
```

**Detection:**
- Prompt: ✅ Keyword-based (client)
- Tool: ✅ LLM-based (AI decision)

---

### Example 3: No Keywords, Only Tools
**User:** `"What is 25 + 17?"`

```
1. Client checks keywords:
   - No resource keywords found ❌
   - No prompt keywords found ❌
   
2. Original message sent unchanged to LLM

3. LLM reads message + 53 tools

4. LLM decides to call Addition(25, 17)

5. Tool returns 42

6. LLM responds: "25 + 17 = 42"
```

**Detection:**
- Resource: ❌ No keywords
- Prompt: ❌ No keywords  
- Tool: ✅ LLM-based (AI decision)

---

## Key Insights

| Feature | Detection Method | Who Decides | When | Cost |
|---------|-----------------|-------------|------|------|
| **Resources** | Keyword matching | Client code | Before LLM | Free |
| **Prompts** | Keyword matching | Client code | Before LLM | Free |
| **Tools** | LLM reasoning | Azure OpenAI | During LLM call | API cost |

**Why this matters:**
1. **Resources/Prompts are predictable** - Same input = same behavior
2. **Tools are intelligent** - LLM adapts to context
3. **Hybrid approach** - Combines efficiency (keywords) with intelligence (LLM)

---

## How to Modify Detection

### Add a New Resource Keyword
**File:** `client.py` line 171

```python
resource_keywords = {
    "history": "math://calculation-history",
    "metrics": "math://server-metrics",
    # ADD YOUR NEW KEYWORD HERE:
    "formulas": "math://formulas",  # ← New keyword
}
```

### Add a New Prompt Keyword
**File:** `client.py` line 218

```python
prompt_mapping = {
    ("analyze", "pattern"): ("analyze_calculation_patterns", {}),
    ("report", "performance"): ("performance_report", {}),
    # ADD YOUR NEW KEYWORD COMBO HERE:
    ("solve", "equation"): ("solve_equation", {}),  # ← New combo
}
```

### Tools: No Code Changes Needed!
Tools are automatically available. The LLM will see all 53 tools and decide which to use based on their descriptions.

---

## Testing Detection

### Test Resource Detection
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Show me calculation history"}'
```

**Expected:** Resource `math://calculation-history` fetched ✅

### Test Prompt Detection
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Analyze my calculation patterns"}'
```

**Expected:** Prompt template `analyze_calculation_patterns` used ✅

### Test Tool Detection (No Keywords)
```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is 25 + 17?"}'
```

**Expected:** LLM calls `Addition` tool ✅

---

## Pros & Cons

### Keyword Detection (Resources & Prompts)

**Pros:**
✅ Instant - no LLM latency  
✅ Free - no API costs  
✅ Deterministic - predictable behavior  
✅ Simple - easy to debug  

**Cons:**
❌ Brittle - exact keyword match required  
❌ Limited - can't handle synonyms well  
❌ Manual - need to add keywords for new cases  

### LLM Detection (Tools)

**Pros:**
✅ Intelligent - understands intent  
✅ Flexible - handles variations  
✅ Contextual - considers full conversation  
✅ Scalable - works with any number of tools  

**Cons:**
❌ Slower - requires LLM reasoning  
❌ Costly - API calls for every decision  
❌ Non-deterministic - might vary slightly  
❌ Black box - harder to debug decisions  

---

## Could You Use LLM for Resources/Prompts?

**Yes! You could, but it would be slower and more expensive:**

```python
# Alternative: LLM-based resource detection (NOT RECOMMENDED)
async def detect_resources_with_llm(message):
    response = await llm.chat([
        {"role": "system", "content": "Decide which resources to fetch"},
        {"role": "user", "content": message}
    ])
    # Parse LLM decision...
    return resources_to_fetch
```

**Why we use keywords instead:**
- ⚡ Faster (instant vs 1-2 seconds)
- 💰 Cheaper (free vs API cost)
- 🎯 Sufficient (works well for known patterns)

---

## Summary

### The Answer in One Sentence:
**Resources and Prompts use simple KEYWORD MATCHING (client-side), while Tools use sophisticated LLM REASONING (AI-driven).**

### When Each Runs:
1. **Keywords checked** (client.py) → Resources & Prompts detected
2. **Message enhanced/replaced** → Context injected
3. **Sent to LLM** → AI receives enriched message
4. **LLM reasons** → Decides which tools to call
5. **Tools invoked** → Results returned
6. **Final answer** → User receives response

This hybrid approach gives you the **speed and efficiency of keyword matching** for context injection, combined with the **intelligence and flexibility of LLM reasoning** for tool selection! 🚀
