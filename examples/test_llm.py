import asyncio
import os
from dotenv import load_dotenv
from src.mud_llm_eq.services.llm_service import LLMDungeonMaster

async def test_llm():
    load_dotenv()
    api_key = os.getenv('OPENROUTER_API_KEY')
    
    if not api_key:
        print("Error: OPENROUTER_API_KEY not found in .env file")
        return
        
    dm = LLMDungeonMaster(api_key)
    
    print("Testing LLM connection...")
    test_prompts = [
        "Tell me about Qeynos",
        "What is the history of the Barbarians?",
        "Describe the Dark Elves of Neriak"
    ]
    
    for prompt in test_prompts:
        print(f"\nTesting prompt: {prompt}")
        response = await dm.get_response(prompt)
        print(f"Response: {response}")
        await asyncio.sleep(1)  # Brief pause between requests

if __name__ == "__main__":
    asyncio.run(test_llm())