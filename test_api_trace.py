"""Test that the frontend API returns trace data"""
import asyncio
import httpx

async def test_api():
    print("Starting API server check...")
    print("Make sure to run: python frontend_api.py in another terminal\n")
    
    async with httpx.AsyncClient() as client:
        try:
            # Test the /ask endpoint
            response = await client.post(
                "http://127.0.0.1:8000/ask",
                json={"message": "what is 5+3?"},
                timeout=60.0
            )
            
            data = response.json()
            
            print("✅ API Response received!")
            print(f"\n📝 Result: {data['result']}")
            print(f"\n📊 Trace Summary:")
            print(f"   - Trace ID: {data['trace']['trace_id']}")
            print(f"   - Total Steps: {data['trace']['summary']['total_steps']}")
            print(f"   - LLM Calls: {data['trace']['summary']['llm_calls']}")
            print(f"   - Tool Calls: {data['trace']['summary']['tool_calls']}")
            print(f"   - Resources: {data['trace']['summary']['resources_used']}")
            print(f"   - Prompts: {data['trace']['summary']['prompts_used']}")
            print(f"   - Duration: {data['trace']['duration_ms']}ms")
            
            print(f"\n🔍 Trace Steps ({len(data['trace']['steps'])} total):")
            for step in data['trace']['steps']:
                print(f"   [{step['step_id']}] {step['type']}")
                if step['type'] == 'tool_call_start':
                    print(f"       → {step['data']['server']}: {step['data']['tool_name']}")
                    print(f"       → Args: {step['data']['arguments']}")
                elif step['type'] == 'tool_call_end':
                    print(f"       → Result: {step['data']['result_preview']}")
            
            print("\n✅ Trace data is being returned correctly!")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            print("\nMake sure the API server is running:")
            print("  python frontend_api.py")

if __name__ == "__main__":
    asyncio.run(test_api())
