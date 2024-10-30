import aiohttp
import json
from typing import Optional

class LLMDungeonMaster:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        
        # Default model, but you could make this configurable
        self.model = "anthropic/claude-3-sonnet"  # or "anthropic/claude-3-opus" for more complex responses
        
        self.context = """You are an expert Dungeon Master in the world of EverQuest (EQ).
        Respond in character as an all-knowing guide to Norrath, the world of EverQuest.
        Keep responses brief but flavorful, using medieval fantasy language appropriate to EQ.
        Include references to EverQuest lore, gods, and locations.
        Focus on canonical EverQuest lore from the original game and early expansions.
        If asked about something not in EverQuest lore, relate it to the nearest EQ equivalent."""

    async def get_response(self, prompt: str) -> Optional[str]:
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://github.com/zmroth/mud-llm-eq",  # Required by OpenRouter
                "X-Title": "EverQuest MUD LLM",  # Required by OpenRouter
                "Content-Type": "application/json"
            }
            
            # Format the messages array as expected by OpenRouter
            messages = [
                {"role": "system", "content": self.context},
                {"role": "user", "content": f"As a Dungeon Master in EverQuest, tell me about: {prompt}"}
            ]
            
            data = {
                "model": self.model,
                "messages": messages,
                # Parameters to keep responses concise and appropriate for a MUD
                "temperature": 0.7,
                "max_tokens": 150,  # Keep responses brief
                "top_p": 0.9,
                "frequency_penalty": 0.3,  # Encourage varied language
                "presence_penalty": 0.3    # Encourage focused responses
            }

            print(f"Sending request to OpenRouter with model: {self.model}")  # Debug print
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.base_url,
                    headers=headers,
                    json=data
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        print(f"OpenRouter Error: Status {response.status} - {error_text}")  # Debug print
                        return "The Dungeon Master is momentarily unavailable. Please try again."
                    
                    result = await response.json()
                    print(f"OpenRouter Response: {json.dumps(result, indent=2)}")  # Debug print
                    
                    # Extract the response from the model
                    if 'choices' in result and len(result['choices']) > 0:
                        return result['choices'][0]['message']['content']
                    else:
                        return "The Dungeon Master is pondering your question..."

        except Exception as e:
            print(f"Error in LLM service: {str(e)}")  # Debug print
            return f"The Dungeon Master is temporarily unavailable: {str(e)}"

    async def test_connection(self) -> bool:
        """Test the connection to OpenRouter and the selected model."""
        try:
            response = await self.get_response("Tell me about Qeynos briefly.")
            return response is not None and "unavailable" not in response.lower()
        except Exception:
            return False