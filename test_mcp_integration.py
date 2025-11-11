"""
Test script to demonstrate MCP Resources and Prompts integration with ReAct Agent
"""

import asyncio
from client import run_agent

async def test_all_features():
    """Run comprehensive tests of tools, resources, and prompts"""
    
    print("\n" + "="*80)
    print("MCP INTEGRATION TEST SUITE")
    print("Testing Tools, Resources, and Prompts with ReAct Agent")
    print("="*80 + "\n")
    
    # Test 1: Basic Tool Usage
    print("\n📌 TEST 1: Basic Tool Usage")
    print("-" * 80)
    result = await run_agent("What is 5 + 3?")
    print(f"\n✅ Result: {result}\n")
    await asyncio.sleep(2)
    
    # Test 2: Multiple Tool Calls
    print("\n📌 TEST 2: Multiple Tool Calls")
    print("-" * 80)
    result = await run_agent("Calculate 12 squared, then multiply the result by 2")
    print(f"\n✅ Result: {result}\n")
    await asyncio.sleep(2)
    
    # Test 3: Resource - Calculation History
    print("\n📌 TEST 3: Resource - Calculation History")
    print("-" * 80)
    result = await run_agent("Show me my calculation history")
    print(f"\n✅ Result: {result}\n")
    await asyncio.sleep(2)
    
    # Test 4: Resource - Server Metrics
    print("\n📌 TEST 4: Resource - Server Metrics")
    print("-" * 80)
    result = await run_agent("What are the current server metrics?")
    print(f"\n✅ Result: {result}\n")
    await asyncio.sleep(2)
    
    # Test 5: Resource - Daily Challenge
    print("\n📌 TEST 5: Resource - Daily Math Challenge")
    print("-" * 80)
    result = await run_agent("What's today's math challenge?")
    print(f"\n✅ Result: {result}\n")
    await asyncio.sleep(2)
    
    # Test 6: Resource - Session Statistics
    print("\n📌 TEST 6: Resource - Session Statistics")
    print("-" * 80)
    result = await run_agent("Show my session statistics")
    print(f"\n✅ Result: {result}\n")
    await asyncio.sleep(2)
    
    # Test 7: Prompt Template - Pattern Analysis
    print("\n📌 TEST 7: Prompt Template - Analyze Patterns")
    print("-" * 80)
    result = await run_agent("Analyze my calculation patterns")
    print(f"\n✅ Result: {result}\n")
    await asyncio.sleep(2)
    
    # Test 8: Prompt Template - Performance Report
    print("\n📌 TEST 8: Prompt Template - Performance Report")
    print("-" * 80)
    result = await run_agent("Generate a performance report")
    print(f"\n✅ Result: {result}\n")
    await asyncio.sleep(2)
    
    # Test 9: Combined - Tools + Resources
    print("\n📌 TEST 9: Combined - Tools + Resources")
    print("-" * 80)
    result = await run_agent("Calculate 7 * 8, then show me the calculation history")
    print(f"\n✅ Result: {result}\n")
    
    print("\n" + "="*80)
    print("✅ ALL TESTS COMPLETED")
    print("="*80 + "\n")

if __name__ == "__main__":
    asyncio.run(test_all_features())
