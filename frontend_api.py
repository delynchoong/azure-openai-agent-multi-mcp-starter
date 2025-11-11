from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
import uvicorn
import asyncio
import os
import json
import logging
from langchain_mcp_adapters.client import MultiServerMCPClient
from client import run_agent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

app = FastAPI()

@app.post("/ask")
async def ask(request: Request):
    data = await request.json()
    message = data.get("message", "")
    
    logger.info("\n" + "🔵 " * 40)
    logger.info(f"📥 NEW REQUEST from frontend: {message}")
    logger.info("🔵 " * 40 + "\n")
    
    # run_agent now returns tuple: (result, trace_data)
    result, trace_data = await run_agent(message)
    
    logger.info("\n" + "🟢 " * 40)
    logger.info(f"📤 RESPONSE to frontend: {result}")
    logger.info(f"� Trace steps: {len(trace_data['steps'])}")
    logger.info("�🟢 " * 40 + "\n")
    
    return JSONResponse(content={
        "result": result,
        "trace": trace_data
    })

@app.get("/")
async def root():
    frontend_path = os.path.join(os.path.dirname(__file__), "frontend.html")
    return FileResponse(frontend_path, media_type="text/html")

@app.get("/tools")
async def get_tools():
    logger.info("\n📋 Fetching available tools from MCP servers...")
    
    # Load mcp.json for additional MCP servers (e.g., Azure AI Foundry)
    mcp_config = {}
    try:
        with open(os.path.join(".vscode", "mcp.json"), "r") as f:
            mcp_config = json.load(f)
        logger.info(f"✅ Loaded mcp.json with {len(mcp_config.get('servers', {}))} additional servers")
    except Exception as e:
        logger.warning(f"⚠️  Could not load mcp.json: {e}")
        pass
    
    # Build the config dict
    server_configs = {
        "math": {
            "command": "python",
            "args": [os.path.join(os.path.dirname(__file__), "math_server.py")],
            "transport": "stdio",
        },

        #"fabric": {
        #    "command": "python",
        #    "args": ["fabric_server.py"],
        #    "transport": "stdio",
        #}
    }
    
    logger.info(f"📦 Configured MCP servers: {list(server_configs.keys())}")
    
    # Add servers from mcp.json if present
    if "servers" in mcp_config:
        for name, cfg in mcp_config["servers"].items():
            # Replace ${workspaceFolder} in command path
            command = cfg["command"]
            if "${workspaceFolder}" in command:
                command = command.replace("${workspaceFolder}", os.getcwd())
            
            args = [
                arg.replace("${workspaceFolder}", os.getcwd()) if isinstance(arg, str) else arg
                for arg in cfg["args"]
            ]
            server_configs[name] = {
                "command": command,
                "args": args,
                "transport": cfg["type"]
            }
            logger.info(f"➕ Added server from mcp.json: {name}")
    
    client = MultiServerMCPClient(server_configs)
    logger.info("🔄 Initializing MCP client and fetching tools...")
    
    try:
        tools = await client.get_tools()
    except Exception as e:
        logger.error(f"❌ Error fetching tools: {e}")
        # Return empty list if tools fetch fails
        return {"tools": []}
    
    logger.info(f"✅ Retrieved {len(tools)} tools:")
    for tool in tools:
        logger.info(f"   - {tool.name}: {getattr(tool, 'description', 'No description')}")
    
    return {"tools": [
        {"name": t.name, "description": getattr(t, "description", "")}
        for t in tools
    ]}

@app.get("/resources")
async def get_resources():
    """Get all available MCP resources from math server"""
    logger.info("\n📚 Fetching available resources from MCP servers...")
    
    # Build server config
    server_configs = {
        "math": {
            "command": "python",
            "args": [os.path.join(os.path.dirname(__file__), "math_server.py")],
            "transport": "stdio",
        }
    }
    
    client = MultiServerMCPClient(server_configs)
    all_resources = []
    
    try:
        # Use session to get resources from math server
        async with client.session("math") as session:
            logger.info("🔄 Listing resources from math server...")
            result = await session.list_resources()
            
            logger.info(f"✅ Retrieved {len(result.resources)} resources")
            
            for resource in result.resources:
                resource_info = {
                    "uri": resource.uri,
                    "name": resource.name,
                    "description": getattr(resource, "description", "No description"),
                    "mimeType": getattr(resource, "mimeType", None)
                }
                all_resources.append(resource_info)
                logger.info(f"   - {resource.uri}: {resource.name}")
    
    except Exception as e:
        logger.error(f"❌ Error fetching resources: {e}")
        return {"error": str(e), "resources": []}
    
    return {"resources": all_resources}

@app.get("/prompts")
async def get_prompts():
    """Get all available MCP prompt templates from math server"""
    logger.info("\n📝 Fetching available prompt templates from MCP servers...")
    
    # Build server config
    server_configs = {
        "math": {
            "command": "python",
            "args": [os.path.join(os.path.dirname(__file__), "math_server.py")],
            "transport": "stdio",
        }
    }
    
    client = MultiServerMCPClient(server_configs)
    all_prompts = []
    
    try:
        # Use session to get prompts from math server
        async with client.session("math") as session:
            logger.info("🔄 Listing prompts from math server...")
            result = await session.list_prompts()
            
            logger.info(f"✅ Retrieved {len(result.prompts)} prompts")
            
            for prompt in result.prompts:
                prompt_info = {
                    "name": prompt.name,
                    "description": getattr(prompt, "description", "No description"),
                    "arguments": []
                }
                
                # Extract argument info if available
                if hasattr(prompt, "arguments") and prompt.arguments:
                    for arg in prompt.arguments:
                        prompt_info["arguments"].append({
                            "name": arg.name,
                            "description": getattr(arg, "description", ""),
                            "required": arg.required
                        })
                
                all_prompts.append(prompt_info)
                logger.info(f"   - {prompt.name}: {prompt.description}")
    
    except Exception as e:
        logger.error(f"❌ Error fetching prompts: {e}")
        return {"error": str(e), "prompts": []}
    
    return {"prompts": all_prompts}

@app.get("/mcp-flow")
async def get_mcp_flow():
    """Explains how tools, resources, and prompts flow to the LLM"""
    
    flow_explanation = {
        "overview": "How MCP Components Reach the LLM",
        "components": {
            "tools": {
                "exposure": "Directly exposed to LLM as function definitions",
                "llm_sees": "Function name, description, parameters, and can invoke them",
                "flow": [
                    "1. MCP Server defines tools with @mcp.tool decorator",
                    "2. Client calls client.get_tools() which spawns MCP server subprocess",
                    "3. Tools converted to LangChain BaseTool format",
                    "4. ReAct agent receives tools as invokable functions",
                    "5. LLM sees tool schemas in system prompt",
                    "6. LLM decides to invoke tool → sends tool call request",
                    "7. LangChain executes tool → sends request to MCP server via stdio",
                    "8. MCP server executes function → returns result",
                    "9. Result sent back to LLM as tool message",
                    "10. LLM uses result to formulate final answer"
                ],
                "example": "LLM sees: Addition(a: int, b: int) -> int. Can call it directly."
            },
            "resources": {
                "exposure": "NOT directly exposed to LLM - fetched on-demand by client code",
                "llm_sees": "Only the content after it's fetched and injected into the prompt",
                "flow": [
                    "1. MCP Server defines resources with @mcp.resource decorator",
                    "2. Client code (not LLM) detects keywords in user query",
                    "3. Client calls client.get_resources(uri='math://...') ",
                    "4. MCP server spawned, resource function executed",
                    "5. Resource content returned as string/blob",
                    "6. Client code INJECTS resource content into user message",
                    "7. Enhanced message sent to LLM",
                    "8. LLM sees resource content as part of context, not as callable resource"
                ],
                "example": "User: 'show history' → Client fetches resource → LLM sees: 'User asked: show history\\n\\n[Resource Data]: 1. Addition: 5+3=8...'"
            },
            "prompts": {
                "exposure": "NOT directly exposed to LLM - applied by client code",
                "llm_sees": "The expanded prompt template as a message",
                "flow": [
                    "1. MCP Server defines prompts with @mcp.prompt decorator",
                    "2. Client code detects keywords suggesting prompt usage",
                    "3. Client calls client.get_prompt(name='...', arguments={...})",
                    "4. MCP server spawned, prompt function executed with arguments",
                    "5. Prompt template expanded and returned as list of messages",
                    "6. Client REPLACES or ENHANCES original message with prompt template",
                    "7. Template-based message sent to LLM",
                    "8. LLM responds following the template's structure"
                ],
                "example": "User: 'analyze patterns' → Client gets prompt template → LLM sees: 'You are a math assistant. Analyze this history: [data]...'"
            }
        },
        "key_differences": {
            "tools": "LLM DECIDES when to call (agentic behavior)",
            "resources": "CLIENT CODE decides when to fetch (keyword-based)",
            "prompts": "CLIENT CODE decides when to apply (keyword-based)"
        },
        "current_implementation": {
            "tools": {
                "where": "Automatic - ReAct agent has direct access",
                "decision": "LLM autonomously decides based on task"
            },
            "resources": {
                "where": "client.py lines 80-110 (keyword detection)",
                "decision": "Hardcoded keywords: 'history', 'metrics', 'challenge', 'stats'"
            },
            "prompts": {
                "where": "client.py lines 112-135 (keyword detection)",
                "decision": "Hardcoded keywords: 'analyze', 'pattern', 'report', 'performance'"
            }
        },
        "why_this_matters": {
            "tools": "LLM has AGENCY - it chooses when to use tools",
            "resources": "LLM has NO AGENCY - client code must fetch and inject data",
            "prompts": "LLM has NO AGENCY - client code must apply templates"
        },
        "future_enhancement": "Could expose resources/prompts as special tools, giving LLM agency over when to fetch them"
    }
    
    return flow_explanation

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
