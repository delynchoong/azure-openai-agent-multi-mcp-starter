import asyncio
import os
import json
import logging
from datetime import datetime
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from langchain_openai import AzureChatOpenAI
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_mcp_adapters.resources import load_mcp_resources
from langgraph.prebuilt import create_react_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from execution_tracer import ExecutionTracer, TracingCallbackHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

# Create the MultiServerMCPClient once and reuse it
MCP_CLIENT_CONFIG = {
    "math": {
        "command": "python",
        # Use absolute path to math_server.py
        "args": [os.path.join(os.path.dirname(__file__), "math_server.py")],
        "transport": "stdio",
    },
    #"fabric": {
    #    "command": "python",
    #    # make sure you start your fabric server on port 8001
    #    "args": ["fabric_server.py"],
    #    "transport": "stdio",
    #}
}

# Load mcp.json for additional MCP servers (e.g., Azure AI Foundry)
# Temporarily disabled to avoid uvx dependency issues
mcp_config_loaded = False
try:
    with open(os.path.join(".vscode", "mcp.json"), "r") as f:
        mcp_config = json.load(f)
    
    for name, cfg in mcp_config["servers"].items():
        # Replace ${workspaceFolder} in command path
        command = cfg["command"]
        if "${workspaceFolder}" in command:
            command = command.replace("${workspaceFolder}", os.getcwd())
            
        # Replace ${workspaceFolder} with current working directory in args
        args = [
            arg.replace("${workspaceFolder}", os.getcwd()) if isinstance(arg, str) else arg
            for arg in cfg["args"]
        ]
        MCP_CLIENT_CONFIG[name] = {
            "command": command,
            "args": args,
            "transport": cfg["type"]
        }
        mcp_config_loaded = True
        logger.info(f"✅ Loaded MCP server: {name}")
except FileNotFoundError:
    logger.warning("⚠️  No .vscode/mcp.json file found")
except Exception as e:
    logger.error(f"❌ Error loading mcp.json: {e}")

client = MultiServerMCPClient(MCP_CLIENT_CONFIG)

# Define the model
model = AzureChatOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    deployment_name="gpt-4o",
    api_version=os.getenv("AZURE_OPENAI_VERSION")
)

# Cache for tools, resources, and prompts (loaded once at first request)
_cached_tools = None
_cached_tool_server_map = None

async def _initialize_tools():
    """Initialize and cache tools from MCP servers (called once)"""
    global _cached_tools, _cached_tool_server_map
    
    if _cached_tools is not None:
        return _cached_tools, _cached_tool_server_map
    
    logger.info("\n🛠️  INITIALIZING: Fetching MCP tools (first time only)")
    tools = await client.get_tools()
    logger.info(f"✅ Cached {len(tools)} MCP tools for reuse")
    
    # Build tool-to-server mapping
    tool_server_map = {}
    for i, tool in enumerate(tools, 1):
        tool_name = tool.name
        tool_desc = getattr(tool, "description", "No description")
        
        # Determine server based on tool name patterns
        if tool_name in ["Addition", "Subtraction", "Multiplication", "Division"]:
            server_name = "math_server"
        else:
            server_name = "azure_mcp"
        
        tool_server_map[tool_name] = server_name
        logger.info(f"   {i}. {tool_name} ({server_name}) - {tool_desc}")
    
    _cached_tools = tools
    _cached_tool_server_map = tool_server_map
    
    return tools, tool_server_map

def clear_tool_cache():
    """Clear the cached tools (useful for testing or if servers restart)"""
    global _cached_tools, _cached_tool_server_map
    _cached_tools = None
    _cached_tool_server_map = None
    logger.info("🔄 Tool cache cleared")

async def run_agent(message = "what is 2+2?"):
    """
    Run the agent with execution tracing enabled.
    Returns tuple: (final_answer, trace_data)
    """
    
    # Initialize execution tracer
    tracer = ExecutionTracer(message)
    
    logger.info("="*80)
    logger.info("🚀 STEP 1: Starting new agent request")
    logger.info(f"📝 User Question: {message}")
    logger.info(f"🔍 Trace ID: {tracer.trace_id}")
    logger.info("="*80)
    
    # Get available tools (cached after first call)
    logger.info("\n🛠️  STEP 2: Retrieving MCP tools from cache")
    tools, tool_server_map = await _initialize_tools()
    logger.info(f"✅ Using {len(tools)} cached MCP tools")
    
    # Log available resources (informational)
    logger.info("\n📦 Available MCP Resources (client-controlled):")
    logger.info("   • math://calculation-history - Shows calculation history from this session")
    logger.info("   • math://server-metrics - Real-time server performance metrics")
    logger.info("   • math://daily-math-challenge - Today's unique math challenge")
    logger.info("   • math://user-session-stats - Your session statistics")
    
    # Log available prompts (informational)
    logger.info("\n💬 Available MCP Prompt Templates (client-controlled):")
    logger.info("   • analyze_calculation_patterns - Analyzes your calculation patterns")
    logger.info("   • challenge_with_context - Creates personalized challenges")
    logger.info("   • performance_report - Generates performance report")
    
    # Check if user is requesting a resource or prompt
    message_lower = message.lower()
    original_message = message
    resource_invoked = False
    prompt_invoked = False
    
    # Handle resource requests
    if any(keyword in message_lower for keyword in ["resource", "history", "metrics", "statistics", "stats", "challenge", "session"]):
        logger.info("\n" + "="*80)
        logger.info("🔍 RESOURCE DETECTION: Potential resource request detected")
        logger.info("="*80)
        
        # Try to match and fetch specific resources
        resource_keywords = {
            "history": "math://calculation-history",
            "metrics": "math://server-metrics", 
            "server": "math://server-metrics",
            "challenge": "math://daily-math-challenge",
            "daily": "math://daily-math-challenge",
            "statistics": "math://user-session-stats",
            "stats": "math://user-session-stats",
            "session": "math://user-session-stats"
        }
        
        for keyword, uri in resource_keywords.items():
            if keyword in message_lower:
                try:
                    logger.info(f"� RESOURCE INVOCATION: Fetching resource '{uri}'")
                    resources = await client.get_resources(server_name="math", uris=uri)
                    
                    if resources:
                        resource_content = resources[0].as_string()
                        resource_invoked = True
                        logger.info(f"✅ RESOURCE SUCCESS: Retrieved {len(resource_content)} characters")
                        logger.info(f"📄 Resource Preview: {resource_content[:200]}...")
                        
                        # Record in tracer
                        tracer.add_resource_fetch(uri, resource_content, success=True)
                        
                        # Add resource content to the message context
                        enhanced_message = f"{original_message}\n\n[Resource Data from {uri}]:\n{resource_content}"
                        message = enhanced_message
                        logger.info(f"� Message enhanced with resource data")
                        logger.info("="*80)
                    break
                except Exception as e:
                    logger.error(f"❌ RESOURCE ERROR: Failed to fetch {uri}: {e}")
                    tracer.add_resource_fetch(uri, f"Error: {str(e)}", success=False)
                    logger.info("="*80)
    
    # Handle prompt template requests  
    if any(keyword in message_lower for keyword in ["analyze", "pattern", "report", "performance"]):
        logger.info("\n" + "="*80)
        logger.info("🎯 PROMPT DETECTION: Potential prompt template request detected")
        logger.info("="*80)
        
        # Try to match and use specific prompts
        prompt_mapping = {
            ("analyze", "pattern"): ("analyze_calculation_patterns", {}),
            ("report", "performance"): ("performance_report", {}),
        }
        
        for keywords, (prompt_name, args) in prompt_mapping.items():
            if any(kw in message_lower for kw in keywords):
                try:
                    logger.info(f"� PROMPT INVOCATION: Using prompt template '{prompt_name}'")
                    prompt_messages = await client.get_prompt(
                        server_name="math", 
                        prompt_name=prompt_name, 
                        arguments=args
                    )
                    
                    if prompt_messages:
                        prompt_invoked = True
                        logger.info(f"✅ PROMPT SUCCESS: Template retrieved successfully")
                        # Convert prompt messages to string
                        prompt_text = "\n".join([msg.content for msg in prompt_messages])
                        logger.info(f"📄 Prompt Template Preview: {prompt_text[:200]}...")
                        
                        # Record in tracer
                        tracer.add_prompt_template(prompt_name, args, prompt_text)
                        
                        message = f"{prompt_text}\n\nOriginal Question: {original_message}"
                        logger.info(f"� Message replaced with prompt template + original context")
                        logger.info("="*80)
                    break
                except Exception as e:
                    logger.error(f"❌ PROMPT ERROR: Failed to use prompt {prompt_name}: {e}")
                    logger.info("="*80)
    
    # Create agent with tools
    logger.info("\n" + "="*80)
    logger.info("🤖 STEP 3: Creating ReAct agent")
    logger.info("="*80)
    logger.info(f"   Model Provider: Azure OpenAI")
    logger.info(f"   Endpoint: {os.getenv('AZURE_OPENAI_ENDPOINT')}")
    logger.info(f"   Deployment: gpt-4o")
    logger.info(f"   Tools Available: {len(tools)} MCP tools")
    if resource_invoked:
        logger.info(f"   📦 Resource Invoked: YES - Data injected into context")
    if prompt_invoked:
        logger.info(f"   💬 Prompt Invoked: YES - Template applied to message")
    
    agent = create_react_agent(model, tools)
    
    # Invoke agent (we'll parse the response messages for trace instead of using callbacks)
    logger.info("\n" + "="*80)
    logger.info("🧠 STEP 4: Agent Decision-Making Process")
    logger.info("="*80)
    logger.info("Sending message to agent for reasoning...\n")
    
    agent_response = await agent.ainvoke({"messages": message})
    
    # Log the agent's thought process
    logger.info("\n" + "="*80)
    logger.info("📊 STEP 5: Agent Execution Trace")
    logger.info("="*80)
    messages = agent_response["messages"]
    
    # Parse messages and build trace - showing AI decision process
    tool_call_count = 0
    current_parallel_group = 0
    
    for i, msg in enumerate(messages):
        msg_type = type(msg).__name__
        
        if msg_type == "HumanMessage":
            logger.info(f"\n  [{i}] 👤 USER INPUT:")
            content_preview = msg.content[:150] + "..." if len(msg.content) > 150 else msg.content
            logger.info(f"      {content_preview}")
            
        elif msg_type == "AIMessage":
            # Check if this AI message has tool calls or is final response
            has_tool_calls = hasattr(msg, 'tool_calls') and msg.tool_calls
            
            if has_tool_calls:
                # AI is thinking and deciding to use tools
                logger.info(f"\n  [{i}] 🧠 AI THINKING & DECISION")
                
                # Add thinking step
                tracer.add_llm_thinking("Analyzing the query and available tools")
                
                # Add decision step
                tool_call_count += len(msg.tool_calls)
                current_parallel_group += 1
                logger.info(f"      🎯 DECISION: Call {len(msg.tool_calls)} tool(s)")
                tracer.add_decision_tool_call(f"Decided to call {len(msg.tool_calls)} tool(s) to gather information")
                
                # Prepare tool calls batch for trace
                tool_calls_batch = []
                for idx, tc in enumerate(msg.tool_calls, 1):
                    tool_name = tc.get('name', 'unknown')
                    tool_args = tc.get('args', {})
                    
                    # Determine server
                    server = tool_server_map.get(tool_name, 'unknown')
                    
                    tool_calls_batch.append({
                        "name": tool_name,
                        "args": tool_args,
                        "server": server
                    })
                    
                    logger.info(f"      🛠️  Tool #{idx}: {tool_name} (Server: {server})")
                    logger.info(f"          Args: {tool_args}")
                
                # Add batch to trace
                tracer.add_tool_calls_batch(tool_calls_batch, current_parallel_group)
            
            else:
                # AI is providing final answer
                logger.info(f"\n  [{i}] 🧠 AI THINKING & FINAL RESPONSE")
                
                # Add thinking step
                tracer.add_llm_thinking("Processing tool results and formulating answer")
                
                # Add decision step
                tracer.add_decision_final_answer("Have sufficient information to provide final answer")
                
                if hasattr(msg, 'content') and msg.content:
                    response_preview = msg.content[:200] + "..." if len(msg.content) > 200 else msg.content
                    logger.info(f"      💭 Response: {response_preview}")
                    # Add AI response to trace
                    tracer.add_llm_end(msg.content)
                
        elif msg_type == "ToolMessage":
            logger.info(f"\n  [{i}] ✅ TOOL RESULT: {msg.name}")
            result_preview = str(msg.content)[:200] + "..." if len(str(msg.content)) > 200 else str(msg.content)
            logger.info(f"      {result_preview}")
            
            # Add tool result to trace
            tracer.add_tool_result(msg.name, msg.content, parallel_group=current_parallel_group)
    
    # Summary of MCP primitives used
    logger.info("\n" + "="*80)
    logger.info("📈 MCP PRIMITIVES USAGE SUMMARY")
    logger.info("="*80)
    logger.info(f"   🛠️  Tools Invoked by AI: {tool_call_count}")
    logger.info(f"   📦 Resources Invoked by Client: {1 if resource_invoked else 0}")
    logger.info(f"   💬 Prompts Invoked by Client: {1 if prompt_invoked else 0}")
    
    # Extract final answer
    final_answer = agent_response["messages"][-1].content
    
    # Add final response to tracer
    tracer.add_final_response(final_answer)
    
    # Finalize trace and get complete trace data
    trace_data = tracer.finalize()
    
    logger.info("\n" + "="*80)
    logger.info("✨ STEP 6: Final Answer")
    logger.info("="*80)
    logger.info(f"{final_answer}")
    logger.info("="*80)
    logger.info(f"\n📊 Trace Summary:")
    logger.info(f"   Total Steps: {trace_data['summary']['total_steps']}")
    logger.info(f"   LLM Calls: {trace_data['summary']['llm_calls']}")
    logger.info(f"   Tool Calls: {trace_data['summary']['tool_calls']}")
    logger.info(f"   Resources: {trace_data['summary']['resources_used']}")
    logger.info(f"   Prompts: {trace_data['summary']['prompts_used']}")
    logger.info(f"   Duration: {trace_data['duration_ms']}ms")
    logger.info("="*80 + "\n")
    
    return final_answer, trace_data

if __name__ == "__main__":
    result, trace = asyncio.run(run_agent())
    print(result)

