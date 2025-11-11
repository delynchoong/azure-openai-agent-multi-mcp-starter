"""Quick test to see if the tracer callback is causing issues"""
import asyncio
from client import run_agent

async def test():
    print("Testing run_agent...")
    result, trace = await run_agent("what is 2+2?")
    print(f"\nResult: {result}")
    print(f"\nTrace summary: {trace['summary']}")
    print(f"\nTotal steps: {len(trace['steps'])}")

if __name__ == "__main__":
    asyncio.run(test())
