from mcp.server.fastmcp import FastMCP
import sys
import time
import random
from datetime import datetime
import json

# Initialize the server
mcp = FastMCP("Math")

# ============================================================================
# TOOLS - Functions that can be called by the agent
# ============================================================================

# Register the addition tool
@mcp.tool(name="Addition", description="Adds two integers")
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b

# Register the subtraction tool
@mcp.tool(name="Subtraction", description="Subtracts two integers")
def subtract(a: int, b: int) -> int:
    """Subtract two integers."""
    return a - b

# Register the multiplication tool
@mcp.tool(name="Multiplication", description="Multiplies two integers")
def multiply(a: int, b: int) -> int:
    print(f"Multiplying {a} and {b}", file=sys.stderr)
    """Multiply two integers."""
    return a * b

# Register the division tool
@mcp.tool(name="Division", description="Divides two integers")
def divide(a: int, b: int) -> float:
    """Divide two integers."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

# Register the square tool
@mcp.tool(name="Square", description="Calculates the square of an integer")
def square(a: int) -> int:
    """Calculate the square of an integer."""
    return a * a

# ============================================================================
# RESOURCES - Static or dynamic data that agents can read
# ============================================================================

@mcp.resource("math://formulas")
def get_math_formulas() -> str:
    """Returns common mathematical formulas."""
    return """
    Common Mathematical Formulas:
    
    1. Quadratic Formula: x = (-b ± √(b² - 4ac)) / 2a
    2. Area of Circle: A = πr²
    3. Pythagorean Theorem: a² + b² = c²
    4. Distance Formula: d = √((x₂-x₁)² + (y₂-y₁)²)
    5. Slope Formula: m = (y₂-y₁) / (x₂-x₁)
    """

@mcp.resource("math://operations")
def get_available_operations() -> str:
    """Returns list of available math operations."""
    return """
    Available Math Operations:
    
    - Addition: Add two numbers
    - Subtraction: Subtract one number from another
    - Multiplication: Multiply two numbers
    - Division: Divide one number by another (error if divisor is zero)
    - Square: Calculate the square of a number
    """

@mcp.resource("math://constants")
def get_math_constants() -> str:
    """Returns common mathematical constants."""
    return """
    Mathematical Constants:
    
    - π (Pi): 3.14159265359
    - e (Euler's number): 2.71828182846
    - φ (Golden ratio): 1.61803398875
    - √2 (Square root of 2): 1.41421356237
    """

# ============================================================================
# PROMPTS - Pre-defined prompt templates for common tasks
# ============================================================================

@mcp.prompt(name="solve_equation")
def solve_equation_prompt(equation: str) -> str:
    """Prompt template for solving mathematical equations."""
    return f"""
    You are a mathematical assistant. Please solve the following equation step by step:
    
    Equation: {equation}
    
    Steps to follow:
    1. Identify the type of equation
    2. Show each step of the solution
    3. Use the available math tools when needed
    4. Provide the final answer
    
    Available tools: Addition, Subtraction, Multiplication, Division, Square
    """

@mcp.prompt(name="word_problem")
def word_problem_prompt(problem: str) -> str:
    """Prompt template for solving word problems."""
    return f"""
    You are helping to solve a math word problem. Follow these steps:
    
    Problem: {problem}
    
    Steps:
    1. Read and understand the problem
    2. Identify what is being asked
    3. Extract the numbers and operations needed
    4. Use the math tools to calculate the answer
    5. Express the answer in the context of the problem
    
    Available tools: Addition, Subtraction, Multiplication, Division, Square
    """

@mcp.prompt(name="explain_operation")
def explain_operation_prompt(operation: str) -> str:
    """Prompt template for explaining mathematical operations."""
    return f"""
    Explain the mathematical operation: {operation}
    
    Include:
    1. Definition of the operation
    2. When to use it
    3. Examples with different numbers
    4. Common mistakes to avoid
    
    Keep the explanation clear and suitable for learners.
    """

# ============================================================================
# UNIQUE RESOURCES - Runtime/Dynamic data LLM cannot know
# ============================================================================

# Track calculation history (stateful - LLM can't know this!)
calculation_history = []

@mcp.resource("math://calculation-history")
def get_calculation_history() -> str:
    """Returns the history of calculations performed in this session.
    This is RUNTIME data that only exists in this server instance."""
    if not calculation_history:
        return "No calculations have been performed yet in this session."
    
    history_text = f"Calculation History (Session started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n\n"
    for i, calc in enumerate(calculation_history[-10:], 1):  # Last 10 calculations
        history_text += f"{i}. [{calc['timestamp']}] {calc['operation']}: {calc['expression']} = {calc['result']}\n"
    
    return history_text

@mcp.resource("math://server-metrics")
def get_server_metrics() -> str:
    """Returns real-time server performance metrics.
    This data is DYNAMIC and changes with each request."""
    try:
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        metrics = {
            "server_uptime_seconds": round(time.time() - server_start_time, 2),
            "total_calculations": len(calculation_history),
            "memory_usage_mb": round(memory_info.rss / 1024 / 1024, 2),
            "cpu_percent": process.cpu_percent(interval=0.1),
            "current_timestamp": datetime.now().isoformat(),
            "process_id": os.getpid()
        }
    except ImportError:
        # Fallback if psutil not installed
        metrics = {
            "server_uptime_seconds": round(time.time() - server_start_time, 2),
            "total_calculations": len(calculation_history),
            "memory_usage_mb": "N/A (psutil not installed)",
            "cpu_percent": "N/A (psutil not installed)",
            "current_timestamp": datetime.now().isoformat(),
            "process_id": "N/A"
        }
    
    return json.dumps(metrics, indent=2)

@mcp.resource("math://daily-math-challenge")
def get_daily_challenge() -> str:
    """Returns a unique daily math challenge based on current date.
    Changes every day - LLM cannot predict this!"""
    
    # Seed random with current date to get same challenge for the day
    today = datetime.now().strftime("%Y-%m-%d")
    random.seed(today)
    
    challenges = [
        ("Find the sum of all prime numbers between 10 and 30", 
         "Hint: Primes in this range are: 11, 13, 17, 19, 23, 29"),
        
        ("Calculate 15% of 240 and then add 50", 
         "Hint: Use multiplication and addition tools"),
        
        ("What is the result of (8 × 7) - (12 ÷ 4)?",
         "Hint: Follow order of operations - multiplication/division first"),
        
        ("Calculate the square of 9, then multiply by 2",
         "Hint: Use the Square tool, then Multiplication"),
        
        ("Find the value of 100 ÷ 5 + 3 × 4",
         "Hint: Division and multiplication before addition"),
    ]
    
    challenge, hint = random.choice(challenges)
    
    return f"""
    📅 Daily Math Challenge for {today}
    
    Challenge: {challenge}
    
    {hint}
    
    Reward: Solving this will demonstrate your mastery of the available math tools!
    """

@mcp.resource("math://user-session-stats")
def get_user_session_stats() -> str:
    """Returns statistics about the current user session.
    This is SESSION-SPECIFIC data that LLM has no access to."""
    
    if not calculation_history:
        return "No session data available yet. Start making calculations!"
    
    # Analyze calculation patterns
    operations_count = {}
    for calc in calculation_history:
        op = calc['operation']
        operations_count[op] = operations_count.get(op, 0) + 1
    
    most_used = max(operations_count.items(), key=lambda x: x[1]) if operations_count else ("None", 0)
    
    stats = f"""
    📊 Your Session Statistics:
    
    Session Duration: {round(time.time() - server_start_time, 2)} seconds
    Total Calculations: {len(calculation_history)}
    Most Used Operation: {most_used[0]} ({most_used[1]} times)
    
    Operations Breakdown:
    """
    for op, count in sorted(operations_count.items()):
        stats += f"  - {op}: {count} times\n"
    
    return stats

# ============================================================================
# UNIQUE PROMPTS - Context-aware templates LLM needs MCP to access
# ============================================================================

@mcp.prompt(name="analyze_calculation_patterns")
def analyze_patterns_prompt() -> str:
    """Prompt that analyzes user's calculation patterns from session history.
    LLM cannot access this without MCP!"""
    
    history_data = get_calculation_history()
    
    return f"""
    You are a math learning assistant. Analyze the user's calculation patterns and provide insights.
    
    {history_data}
    
    Based on this calculation history:
    1. What types of operations is the user practicing most?
    2. Are there any patterns in the numbers they're working with?
    3. What mathematical concepts might they be learning?
    4. Suggest 2-3 practice problems that would help reinforce their learning
    
    Keep your analysis encouraging and educational.
    """

@mcp.prompt(name="challenge_with_context")
def contextual_challenge_prompt(difficulty: str = "medium") -> str:
    """Creates a personalized challenge based on user's history and today's challenge.
    Combines multiple dynamic resources!"""
    
    daily = get_daily_challenge()
    stats = get_user_session_stats()
    
    return f"""
    You are creating a personalized math challenge for the user.
    
    === Today's Featured Challenge ===
    {daily}
    
    === User's Current Session ===
    {stats}
    
    Based on:
    - Their current skill level (shown by their calculation history)
    - Today's featured challenge
    - Requested difficulty: {difficulty}
    
    Create a NEW custom challenge that:
    1. Builds on operations they've already practiced
    2. Introduces a slight increase in complexity
    3. Relates to today's theme
    4. Can be solved using available tools: Addition, Subtraction, Multiplication, Division, Square
    
    Format your response as:
    - Problem statement
    - Which tools to use
    - Step-by-step hints (don't give the answer!)
    """

@mcp.prompt(name="performance_report")
def performance_report_prompt() -> str:
    """Generates a performance report using real-time metrics.
    This data is completely unavailable to base LLM!"""
    
    metrics = get_server_metrics()
    history = get_calculation_history()
    
    return f"""
    Generate a performance and usage report for the Math MCP Server.
    
    === Server Metrics ===
    {metrics}
    
    === Calculation History ===
    {history}
    
    Create a report that includes:
    1. Server health and performance summary
    2. Usage patterns and statistics
    3. Peak usage times (if applicable)
    4. Recommendations for optimization
    5. User engagement insights
    
    Format the report in a professional yet friendly manner.
    """

# ============================================================================
# Track server start time and enhance tools to log history
# ============================================================================

server_start_time = time.time()

# Enhance existing tools to track history
original_add = add
def add(a: int, b: int) -> int:
    result = original_add(a, b)
    calculation_history.append({
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "operation": "Addition",
        "expression": f"{a} + {b}",
        "result": result
    })
    return result

original_subtract = subtract
def subtract(a: int, b: int) -> int:
    result = original_subtract(a, b)
    calculation_history.append({
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "operation": "Subtraction",
        "expression": f"{a} - {b}",
        "result": result
    })
    return result

original_multiply = multiply
def multiply(a: int, b: int) -> int:
    result = original_multiply(a, b)
    calculation_history.append({
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "operation": "Multiplication",
        "expression": f"{a} × {b}",
        "result": result
    })
    return result

original_divide = divide
def divide(a: int, b: int) -> float:
    result = original_divide(a, b)
    calculation_history.append({
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "operation": "Division",
        "expression": f"{a} ÷ {b}",
        "result": result
    })
    return result

original_square = square
def square(a: int) -> int:
    result = original_square(a)
    calculation_history.append({
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "operation": "Square",
        "expression": f"{a}²",
        "result": result
    })
    return result

if __name__ == "__main__":
    mcp.run(transport="stdio")
    # This server will run and listen for requests on standard input/output. 
    # Change to SSE if required
