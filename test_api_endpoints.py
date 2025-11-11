"""
Test script to demonstrate all API endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def print_section(title):
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def test_endpoints():
    """Test all available endpoints"""
    
    print_section("1. GET /tools - List all available tools")
    response = requests.get(f"{BASE_URL}/tools")
    data = response.json()
    print(f"Found {len(data['tools'])} tools:")
    for tool in data['tools']:
        print(f"  ✓ {tool['name']}: {tool['description']}")
    
    print_section("2. GET /resources - List all available resources")
    response = requests.get(f"{BASE_URL}/resources")
    data = response.json()
    print(f"Found {len(data['resources'])} resources:")
    for resource in data['resources']:
        print(f"\n  📚 {resource['name']}")
        print(f"     URI: {resource['uri']}")
        print(f"     Type: {resource['type']}")
        print(f"     Description: {resource['description']}")
        print(f"     LLM Access: {resource['llm_accessible']}")
    
    print_section("3. GET /prompts - List all available prompt templates")
    response = requests.get(f"{BASE_URL}/prompts")
    data = response.json()
    print(f"Found {len(data['prompts'])} prompts:")
    for prompt in data['prompts']:
        print(f"\n  📝 {prompt['name']}")
        print(f"     Description: {prompt['description']}")
        print(f"     Parameters: {', '.join(prompt['parameters']) if prompt['parameters'] else 'None'}")
        print(f"     Usage: {prompt['usage']}")
        if 'requires_resources' in prompt:
            print(f"     Requires Resources: {', '.join(prompt['requires_resources'])}")
    
    print_section("4. GET /mcp-flow - Understanding the flow")
    response = requests.get(f"{BASE_URL}/mcp-flow")
    data = response.json()
    
    print("📊 Key Differences:")
    for component, decision in data['key_differences'].items():
        print(f"  • {component.upper()}: {decision}")
    
    print("\n🎯 Current Implementation:")
    for component, details in data['current_implementation'].items():
        print(f"\n  {component.upper()}:")
        print(f"    Where: {details['where']}")
        print(f"    Decision: {details['decision']}")
    
    print("\n💡 Why This Matters:")
    for component, reason in data['why_this_matters'].items():
        print(f"  • {component.upper()}: {reason}")
    
    print_section("5. POST /ask - Test a calculation (Tool)")
    response = requests.post(
        f"{BASE_URL}/ask",
        json={"message": "What is 15 + 27?"}
    )
    data = response.json()
    print(f"Question: What is 15 + 27?")
    print(f"Answer: {data['result']}")
    print(f"\n(Check server logs to see LLM deciding to use Addition tool)")
    
    print_section("6. POST /ask - Test a resource request")
    response = requests.post(
        f"{BASE_URL}/ask",
        json={"message": "Show me my calculation history"}
    )
    data = response.json()
    print(f"Question: Show me my calculation history")
    print(f"Answer: {data['result']}")
    print(f"\n(Check server logs to see client code fetching math://calculation-history)")
    
    print_section("7. POST /ask - Test a prompt template")
    response = requests.post(
        f"{BASE_URL}/ask",
        json={"message": "Analyze my calculation patterns"}
    )
    data = response.json()
    print(f"Question: Analyze my calculation patterns")
    print(f"Answer: {data['result']}")
    print(f"\n(Check server logs to see client code applying analyze_calculation_patterns prompt)")
    
    print_section("✅ All endpoint tests completed!")
    print("\nAvailable Endpoints:")
    print("  • GET  /           - Frontend UI")
    print("  • GET  /tools      - List all tools (LLM can invoke)")
    print("  • GET  /resources  - List all resources (Client fetches)")
    print("  • GET  /prompts    - List all prompt templates (Client applies)")
    print("  • GET  /mcp-flow   - Detailed flow explanation")
    print("  • POST /ask        - Ask a question to the agent")
    print()

if __name__ == "__main__":
    print("\n🚀 Starting API Endpoint Tests")
    print(f"Server: {BASE_URL}")
    print("Make sure the server is running: python frontend_api.py\n")
    
    try:
        test_endpoints()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to server")
        print("Please start the server first: python frontend_api.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")
