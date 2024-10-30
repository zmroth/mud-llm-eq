import asyncio
import websockets
import json
from typing import Dict
import os
from dotenv import load_dotenv

print("Starting to load server...")  # Debug print 1

# Use absolute imports
from src.mud_llm_eq.models.world import EQWorld
from src.mud_llm_eq.models.character import Character
from src.mud_llm_eq.services.llm_service import LLMDungeonMaster
from src.mud_llm_eq.utils.constants import HELP_TEXT

print("Imports completed successfully...")  # Debug print 2

load_dotenv()
print(f"Environment loaded. API Key present: {'OPENROUTER_API_KEY' in os.environ}")  # Debug print 3

class MUDServer:
    def __init__(self, host: str = "localhost", port: int = 8765):
        print(f"Initializing server on {host}:{port}")  # Debug print 4
        self.host = host
        self.port = port
        self.world = EQWorld()
        self.dm = LLMDungeonMaster(os.getenv('OPENROUTER_API_KEY'))
        print("Server initialized successfully")  # Debug print 5
        
    async def handle_connection(self, websocket, path):
        try:
            # Initial character creation/login
            await self.handle_login(websocket)
            
            async for message in websocket:
                await self.handle_command(websocket, message)
                
        except websockets.exceptions.ConnectionClosed:
            await self.handle_disconnect(websocket)
    
    async def handle_login(self, websocket):
        # Send welcome message
        await websocket.send(json.dumps({
            "type": "system",
            "content": "Welcome to Norrath! Please create your character:\nName: "
        }))
        
        name = (await websocket.recv()).strip()
        
        # Get character details from constants
        await websocket.send(json.dumps({
            "type": "system",
            "content": f"Choose your race (Barbarian, Dark Elf, Dwarf, etc.): "
        }))
        
        race = (await websocket.recv()).strip()
        
        await websocket.send(json.dumps({
            "type": "system",
            "content": f"Choose your class (Warrior, Cleric, Wizard, etc.): "
        }))
        
        class_type = (await websocket.recv()).strip()
        
        # Create and store character
        from .models.character import Character
        character = Character(name=name, race=race, class_type=class_type)
        self.world.characters[websocket] = character
        
        # Add character to starting location
        starting_location = self.world.locations[character.location]
        starting_location.characters.add(character.name)
        
        # Send welcome message
        await self.broadcast_to_location(
            character.location,
            f"{character.name} the {character.race} {character.class_type} has entered Norrath!"
        )
        
        await self.send_location_info(websocket, character.location)

    async def handle_command(self, websocket, message):
        character = self.world.characters[websocket]
        command = message.lower().split()
        
        if not command:
            return
            
        if command[0] == "say":
            content = " ".join(command[1:])
            await self.broadcast_to_location(
                character.location,
                f"{character.name} says: {content}"
            )
            
        elif command[0] == "look":
            await self.send_location_info(websocket, character.location)
            
        elif command[0] in ["n", "north", "s", "south", "e", "east", "w", "west"]:
            await self.handle_movement(websocket, command[0])
            
        elif command[0] == "help":
            await websocket.send(json.dumps({
                "type": "system",
                "content": HELP_TEXT
            }))
            
        elif command[0] == "dm":
            if len(command) > 1:
                prompt = " ".join(command[1:])
                response = await self.dm.get_response(prompt)
                await self.broadcast_to_location(
                    character.location,
                    f"The Dungeon Master speaks to {character.name}: {response}"
                )
            else:
                await websocket.send(json.dumps({
                    "type": "error",
                    "content": "What would you like to ask the DM?"
                }))

    async def handle_movement(self, websocket, direction):
        character = self.world.characters[websocket]
        current_location = self.world.locations[character.location]
        
        direction_map = {
            "n": "north",
            "s": "south",
            "e": "east",
            "w": "west"
        }
        full_direction = direction_map.get(direction, direction)
        
        if full_direction in current_location.connections:
            current_location.characters.remove(character.name)
            await self.broadcast_to_location(
                character.location,
                f"{character.name} has left to the {full_direction}."
            )
            
            character.location = current_location.connections[full_direction]
            new_location = self.world.locations[character.location]
            new_location.characters.add(character.name)
            
            await self.broadcast_to_location(
                character.location,
                f"{character.name} has arrived."
            )
            
            await self.send_location_info(websocket, character.location)
        else:
            await websocket.send(json.dumps({
                "type": "error",
                "content": "You cannot go that way."
            }))

    async def send_location_info(self, websocket, location_name):
        location = self.world.locations[location_name]
        
        description = f"\n{location.name}\n"
        description += f"{location.description}\n"
        
        exits = list(location.connections.keys())
        if exits:
            description += f"\nExits: {', '.join(exits)}\n"
            
        others = [name for name in location.characters 
                 if name != self.world.characters[websocket].name]
        if others:
            description += f"\nPlayers here: {', '.join(others)}\n"
            
        await websocket.send(json.dumps({
            "type": "location",
            "content": description
        }))

    async def broadcast_to_location(self, location_name: str, message: str):
        """Send a message to all players in a location."""
        location = self.world.locations[location_name]
        for websocket, character in self.world.characters.items():
            if character.location == location_name:
                await websocket.send(json.dumps({
                    "type": "broadcast",
                    "content": message
                }))

    async def handle_disconnect(self, websocket):
        if websocket in self.world.characters:
            character = self.world.characters[websocket]
            location = self.world.locations[character.location]
            location.characters.remove(character.name)
            await self.broadcast_to_location(
                character.location,
                f"{character.name} has left Norrath."
            )
            del self.world.characters[websocket]

async def main(host: str = "localhost", port: int = 8765):
    print("Starting main server function...")  # Debug print 6
    server = MUDServer(host, port)
    async with websockets.serve(server.handle_connection, server.host, server.port):
        print(f"MUD server started on ws://{host}:{port}")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    print("Running server main...")  # Debug print 7
    asyncio.run(main())