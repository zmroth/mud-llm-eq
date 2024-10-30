import aiohttp
import json
from typing import Optional

class LLMDungeonMaster:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.model = "anthropic/claude-3-sonnet"
        
        self.context = """You are an expert Dungeon Master in the world of EverQuest (EQ).
        Respond in character as an all-knowing guide to Norrath, the world of EverQuest.
        Keep responses concise (2-3 short paragraphs) but flavorful, using medieval fantasy language appropriate to EQ.
        Include references to EverQuest lore, gods, and locations.
        Focus on canonical EverQuest lore from the original game and early expansions.
        If asked about something not in EverQuest lore, relate it to the nearest EQ equivalent.
        End each response with a relevant gameplay tip or piece of wisdom."""

    async def get_response(self, prompt: str) -> Optional[str]:
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://github.com/zmroth/mud-llm-eq",
                "X-Title": "EverQuest MUD LLM",
                "Content-Type": "application/json"
            }
            
            messages = [
                {"role": "system", "content": self.context},
                {"role": "user", "content": f"As a Dungeon Master in EverQuest, tell me about: {prompt}. Remember to be concise but include a relevant tip or piece of wisdom at the end."}
            ]
            
            data = {
                "model": self.model,
                "messages": messages,
                # Adjusted parameters for better responses
                "temperature": 0.7,
                "max_tokens": 300,  # Increased to allow for complete responses
                "top_p": 0.9,
                "frequency_penalty": 0.3,
                "presence_penalty": 0.3
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.base_url,
                    headers=headers,
                    json=data
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        print(f"OpenRouter Error: Status {response.status} - {error_text}")
                        return "The Dungeon Master is momentarily unavailable. Please try again."
                    
                    result = await response.json()
                    
                    if 'choices' in result and len(result['choices']) > 0:
                        response_text = result['choices'][0]['message']['content']
                        
                        # Format response for MUD display
                        formatted_response = self._format_response(response_text)
                        return formatted_response
                    else:
                        return "The Dungeon Master is pondering your question..."

        except Exception as e:
            print(f"Error in LLM service: {str(e)}")
            return f"The Dungeon Master is temporarily unavailable: {str(e)}"

    def _format_response(self, text: str) -> str:
        """Format the LLM response for better MUD display"""
        # Split into paragraphs
        paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
        
        # Format with proper spacing and line breaks
        formatted = '\n\n'.join(paragraphs)
        
        # Add some EQ-style formatting
        formatted = f"The Dungeon Master speaks:\n{formatted}"
        
        return formatted

    async def test_connection(self) -> bool:
        """Test the connection to OpenRouter and the selected model."""
        try:
            response = await self.get_response("Tell me about Qeynos briefly.")
            return response is not None and "unavailable" not in response.lower()
        except Exception:
            return False