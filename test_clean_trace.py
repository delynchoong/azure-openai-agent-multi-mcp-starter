"""
Test script to verify clean execution trace
Shows only actual events that happened
"""

import asyncio
import json
from client import run_agent

async def test_clean_trace():
    """Test clean execution trace"""
    print("="*80)
    print("Testing Clean Execution Trace")
    print("="*80)
    
    # Test 1: Simple calculation (no resources/prompts)
    print("\n📝 Test 1: Simple calculation")
    answer, trace = await run_agent("what is 10 + 5?")
    print(f"\nAnswer: {answer}")
    print(f"\nTrace steps: {trace['summary']['total_steps']}")
    for step in trace['steps']:
        print(f"  {step['step_id']}. {step['type']}")
    
    # Test 2: With resource
    print("\n" + "="*80)
    print("\n📝 Test 2: Calculation with history resource")
    answer, trace = await run_agent("what is 20 + 10? show me history")
    print(f"\nAnswer: {answer}")
    print(f"\nTrace steps: {trace['summary']['total_steps']}")
    for step in trace['steps']:
        print(f"  {step['step_id']}. {step['type']}")
    
    print("\n" + "="*80)
    print("✅ Clean trace test complete!")
    print("="*80)

if __name__ == "__main__":
    asyncio.run(test_clean_trace())
