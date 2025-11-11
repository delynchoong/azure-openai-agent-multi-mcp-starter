"""
Execution Tracer for capturing the complete AI ↔ MCP flow
Tracks every step: user query, LLM reasoning, tool calls, resources, prompts, and final response
"""

import time
from typing import Any, Dict, List, Optional
from datetime import datetime
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult
from langchain_core.agents import AgentAction, AgentFinish


class ExecutionTracer:
    """
    Captures and stores the complete execution trace of an agent request.
    
    Trace Structure:
    {
        "trace_id": "uuid",
        "query": "original user query",
        "start_time": "timestamp",
        "end_time": "timestamp", 
        "duration_ms": 1234,
        "steps": [
            {
                "step_id": 1,
                "type": "user_query",
                "timestamp": "...",
                "data": {...}
            },
            ...
        ],
        "summary": {
            "total_steps": 10,
            "llm_calls": 3,
            "tool_calls": 2,
            "resources_used": 1,
            "prompts_used": 0
        }
    }
    """
    
    def __init__(self, query: str):
        self.trace_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        self.query = query
        self.start_time = datetime.now()
        self.end_time = None
        self.steps: List[Dict[str, Any]] = []
        self.step_counter = 0
        
        # Counters for summary
        self.llm_call_count = 0
        self.tool_call_count = 0
        self.resource_count = 0
        self.prompt_count = 0
        
        # Add initial user query step
        self._add_step("user_query", {
            "query": query
        })
    
    def _add_step(self, step_type: str, data: Dict[str, Any], parallel_group: Optional[int] = None) -> int:
        """Add a step to the trace"""
        self.step_counter += 1
        step = {
            "step_id": self.step_counter,
            "type": step_type,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        
        # Add parallel group if specified (for parallel tool calls)
        if parallel_group is not None:
            step["parallel_group"] = parallel_group
            
        self.steps.append(step)
        return self.step_counter
    
    def add_resource_fetch(self, uri: str, content_preview: str, success: bool = True):
        """Record a resource fetch operation"""
        self.resource_count += 1
        self._add_step("resource_fetch", {
            "uri": uri,
            "content_preview": content_preview[:200] + "..." if len(content_preview) > 200 else content_preview,
            "content_length": len(content_preview),
            "success": success
        })
    
    def add_prompt_template(self, prompt_name: str, arguments: Dict[str, Any], template_preview: str):
        """Record a prompt template application"""
        self.prompt_count += 1
        self._add_step("prompt_template", {
            "prompt_name": prompt_name,
            "arguments": arguments,
            "template_preview": template_preview[:200] + "..." if len(template_preview) > 200 else template_preview,
            "template_length": len(template_preview)
        })
    
    def add_llm_thinking(self, thought: str = "Analyzing query and determining next action"):
        """Record AI agent thinking/reasoning step"""
        self._add_step("llm_thinking", {
            "thought": thought
        })
    
    def add_decision_tool_call(self, reasoning: str = "Need to use tools to gather information"):
        """Record AI decision to call tools"""
        self._add_step("decision_tool_call", {
            "reasoning": reasoning
        })
    
    def add_decision_final_answer(self, reasoning: str = "Have enough information to provide final answer"):
        """Record AI decision to provide final answer"""
        self._add_step("decision_final_answer", {
            "reasoning": reasoning
        })
    
    def add_llm_end(self, response: str, token_usage: Optional[Dict[str, int]] = None):
        """Record LLM response"""
        response_preview = response[:300] + "..." if len(response) > 300 else response
        
        data = {
            "response_preview": response_preview,
            "response_length": len(response),
            "full_response": response
        }
        
        if token_usage:
            data["token_usage"] = token_usage
            
        self._add_step("llm_end", data)
    
    def add_tool_calls_batch(self, tool_calls: List[Dict[str, Any]], parallel_group: int):
        """
        Record a batch of tool calls (potentially parallel)
        
        tool_calls format: [
            {"name": "Addition", "args": {"a": 5, "b": 3}, "server": "math_server"},
            ...
        ]
        """
        for tool_call in tool_calls:
            self.tool_call_count += 1
            self._add_step("tool_call_start", {
                "tool_name": tool_call["name"],
                "arguments": tool_call["args"],
                "server": tool_call.get("server", "unknown")
            }, parallel_group=parallel_group)
    
    def add_tool_result(self, tool_name: str, result: Any, duration_ms: Optional[float] = None, parallel_group: Optional[int] = None):
        """Record a tool execution result"""
        result_str = str(result)
        result_preview = result_str[:200] + "..." if len(result_str) > 200 else result_str
        
        data = {
            "tool_name": tool_name,
            "result_preview": result_preview,
            "result_length": len(result_str),
            "full_result": result_str
        }
        
        if duration_ms is not None:
            data["duration_ms"] = duration_ms
            
        self._add_step("tool_call_end", data, parallel_group=parallel_group)
    
    def add_final_response(self, response: str):
        """Record the final response to the user"""
        self._add_step("final_response", {
            "response": response,
            "response_length": len(response)
        })
    
    def finalize(self) -> Dict[str, Any]:
        """Finalize the trace and return complete trace object"""
        self.end_time = datetime.now()
        duration_ms = int((self.end_time - self.start_time).total_seconds() * 1000)
        
        return {
            "trace_id": self.trace_id,
            "query": self.query,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "duration_ms": duration_ms,
            "steps": self.steps,
            "summary": {
                "total_steps": len(self.steps),
                "llm_calls": self.llm_call_count,
                "tool_calls": self.tool_call_count,
                "resources_used": self.resource_count,
                "prompts_used": self.prompt_count
            }
        }


class TracingCallbackHandler(BaseCallbackHandler):
    """
    LangChain callback handler that captures execution events and feeds them to ExecutionTracer
    """
    
    def __init__(self, tracer: ExecutionTracer, tool_server_map: Optional[Dict[str, str]] = None):
        super().__init__()
        self.tracer = tracer
        self.tool_server_map = tool_server_map or {}  # Maps tool name to server name
        self.current_parallel_group = 0
        
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs) -> None:
        """Called when LLM starts processing"""
        llm_type = serialized.get("name", "unknown")
        self.tracer.add_llm_start(prompts, llm_type)
    
    def on_llm_end(self, response: LLMResult, **kwargs) -> None:
        """Called when LLM finishes"""
        # Extract the response text
        if response.generations and len(response.generations) > 0:
            generation = response.generations[0][0]
            response_text = generation.text if hasattr(generation, 'text') else str(generation)
            
            # Extract token usage if available
            token_usage = None
            if hasattr(response, 'llm_output') and response.llm_output:
                token_usage = response.llm_output.get('token_usage')
            
            self.tracer.add_llm_end(response_text, token_usage)
    
    def on_tool_start(self, serialized: Dict[str, Any], input_str: str, **kwargs) -> None:
        """Called when a tool starts executing"""
        tool_name = serialized.get("name", "unknown")
        server = self.tool_server_map.get(tool_name, "unknown")
        
        # Increment parallel group for each new batch of tool calls
        self.current_parallel_group += 1
        
        # Try to parse input as arguments
        try:
            import json
            args = json.loads(input_str) if input_str.startswith('{') else {"input": input_str}
        except:
            args = {"input": input_str}
        
        self.tracer.add_tool_calls_batch([{
            "name": tool_name,
            "args": args,
            "server": server
        }], self.current_parallel_group)
    
    def on_tool_end(self, output: str, **kwargs) -> None:
        """Called when a tool finishes executing"""
        # Get tool name from kwargs if available
        tool_name = kwargs.get('name', 'unknown')
        
        self.tracer.add_tool_result(
            tool_name=tool_name,
            result=output,
            parallel_group=self.current_parallel_group
        )
    
    def on_agent_action(self, action: AgentAction, **kwargs) -> None:
        """Called when agent decides to take an action"""
        # This captures the agent's decision to call a tool
        pass  # We capture this in on_tool_start
    
    def on_agent_finish(self, finish: AgentFinish, **kwargs) -> None:
        """Called when agent finishes"""
        pass  # We capture final response separately
