import asyncio
import websockets
import json
from typing import Dict
import os
from dotenv import load_dotenv
import random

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

                # Set up combat message callback
        self.world.combat_system.set_message_callback(self.send_combat_message)
        
    async def send_combat_message(self, target, message):
        """Send combat messages to a target"""
        # Find the websocket for the target if it's a player
        for websocket, char in self.world.characters.items():
            if char == target:
                await websocket.send(json.dumps(message))
                break
        
    async def handle_connection(self, websocket):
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
        try:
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
                
            elif command[0] == "status":
                if character.combat_target:
                    await self.send_combat_status(websocket, character)
                else:
                    await websocket.send(json.dumps({
                        "type": "info",
                        "content": f"Your HP: {character.hp}/{character.max_hp}\nYou are not in combat."
                    }))
                    
            elif command[0] == "flee" and character.combat_target:
                # 50% chance to flee successfully
                if random.random() > 0.5:
                    character.combat_target = None
                    await websocket.send(json.dumps({
                        "type": "combat",
                        "content": "You flee from combat!"
                    }))
                else:
                    await websocket.send(json.dumps({
                        "type": "combat",
                        "content": "You fail to flee!"
                    }))
                            
            elif command[0] == "look":
                await self.send_location_info(websocket, character.location)
                
            elif command[0] in ["n", "north", "s", "south", "e", "east", "w", "west"]:
                # Don't allow movement during combat
                if character.combat_target:
                    await websocket.send(json.dumps({
                        "type": "error",
                        "content": "You can't flee while in combat!"
                    }))
                    return
                await self.handle_movement(websocket, command[0])
                
            elif command[0] == "inventory" or command[0] == "i":
                inv_display = character.get_inventory_display(self.world.items)
                equip_display = character.get_equipment_display(self.world.items)
                await websocket.send(json.dumps({
                    "type": "info",
                    "content": f"\n{inv_display}\n\n{equip_display}"
                }))
                
            elif command[0] == "equip" and len(command) > 1:
                item_name = " ".join(command[1:])
                # Find item in inventory
                for item_id in character.inventory:
                    if self.world.items[item_id]["name"].lower() == item_name.lower():
                        success, msg = character.equip_item(item_id, self.world.items[item_id])
                        await websocket.send(json.dumps({
                            "type": "info" if success else "error",
                            "content": msg
                        }))
                        return
                await websocket.send(json.dumps({
                    "type": "error",
                    "content": "You don't have that item."
                }))
                
            elif command[0] == "unequip" and len(command) > 1:
                slot = command[1].lower()
                success, msg = character.unequip_item(slot)
                await websocket.send(json.dumps({
                    "type": "info" if success else "error",
                    "content": msg
                }))
                
            elif command[0] == "attack" and len(command) > 1:
                target_name = " ".join(command[1:]).lower()
                location = self.world.locations[character.location]
                found_target = False  # Initialize the variable here
                
                try:
                    # Check if already in combat
                    if character.combat_target:
                        await websocket.send(json.dumps({
                            "type": "error",
                            "content": "You are already in combat!"
                        }))
                        return
                    
                    # Look for target in current location
                    for npc_id in location.npcs:
                        npc = self.world.npcs[npc_id]
                        if npc.name.lower() == target_name:
                            print(f"Debug: Found matching NPC: {npc.name}")
                            
                            # Send immediate feedback to player
                            await websocket.send(json.dumps({
                                "type": "combat",
                                "content": f"You begin attacking {npc.name}!"
                            }))
                            
                            # Start combat
                            success, msg = await self.world.combat_system.initiate_combat(character, npc)
                            if success:
                                character.combat_target = npc_id
                                # Send combat status
                                await websocket.send(json.dumps({
                                    "type": "combat",
                                    "content": f"Combat Started!\nYour HP: {character.hp}/{character.max_hp}\n{npc.name} HP: {npc.hp}/{npc.max_hp}"
                                }))
                            else:
                                await websocket.send(json.dumps({
                                    "type": "error",
                                    "content": msg
                                }))
                            found_target = True
                            break

                    if not found_target:
                        print(f"Debug: No NPC found matching '{target_name}'")
                        print(f"Debug: Available NPCs: {[self.world.npcs[npc_id].name for npc_id in location.npcs]}")
                        await websocket.send(json.dumps({
                            "type": "error",
                            "content": f"You don't see '{target_name}' here."
                        }))
                        
                except Exception as e:
                    print(f"Error in attack command: {str(e)}")
                    await websocket.send(json.dumps({
                        "type": "error",
                        "content": "Error initiating combat."
                    }))
                    
            elif command[0] == "stats":
                stats = (
                    f"Name: {character.name} ({character.race} {character.class_type})\n"
                    f"Level: {character.level}\n"
                    f"HP: {character.hp}/{character.max_hp}\n"
                    f"Mana: {character.mana}/{character.max_mana}\n"
                    f"\nCombat Stats:\n"
                    f"Attack: {character.combat_stats.attack}\n"
                    f"Defense: {character.combat_stats.defense}\n"
                    f"Accuracy: {character.combat_stats.accuracy}\n"
                    f"Evasion: {character.combat_stats.evasion}"
                )
                await websocket.send(json.dumps({
                    "type": "info",
                    "content": stats
                }))
                
            elif command[0] == "help":
                help_text = """Available commands:
                - say <message>: Speak to others in your location
                - look: Examine your surroundings
                - n/north, s/south, e/east, w/west: Move in a direction
                - inventory (or i): View your inventory and equipment
                - equip <item>: Equip an item from your inventory
                - unequip <slot>: Unequip an item
                - attack <target>: Attack an NPC
                - status: Check combat status
                - flee: Try to flee from combat
                - stats: View your character stats
                - help: Show this help message
                - who: List online players
                - dm <message>: Ask the Dungeon Master a question"""
                await websocket.send(json.dumps({
                    "type": "system",
                    "content": help_text
                }))

            elif command[0] == "who":
                players = [
                    f"- {c.name} the {c.race} {c.class_type} ({c.location})"
                    for c in self.world.characters.values()
                ]
                await websocket.send(json.dumps({
                    "type": "info",
                    "content": "Players in Norrath:\n" + "\n".join(players)
                }))

            elif command[0] == "dm":
                if len(command) > 1:
                    # Use the original message, since command is lowercased
                    prompt = message.strip().split(maxsplit=1)[1]
                    response = await self.dm.get_response(prompt)
                    await self.broadcast_to_location(
                        character.location,
                        f"{character.name} asks the Dungeon Master: {prompt}\n{response}"
                    )
                else:
                    await websocket.send(json.dumps({
                        "type": "error",
                        "content": "What would you like to ask the Dungeon Master?"
                    }))

        except Exception as e:
            print(f"Error handling command: {str(e)}")
            import traceback
            traceback.print_exc()
            await websocket.send(json.dumps({
                "type": "error",
                "content": f"Error processing command: {str(e)}"
            }))

    async def send_combat_message(self, target, message):
        """Send combat messages to a target"""
        try:
            # Find the websocket for the target if it's a player
            for websocket, char in self.world.characters.items():
                if char == target:
                    print(f"Debug: Sending combat message: {message}")  # Debug print
                    await websocket.send(json.dumps(message))
                    break
        except Exception as e:
            print(f"Error sending combat message: {str(e)}")

    # Add a new method to check combat status
    async def send_combat_status(self, websocket, character):
        """Send current combat status to the player"""
        if character.combat_target:
            npc = self.world.npcs.get(character.combat_target)
            if npc:
                await websocket.send(json.dumps({
                    "type": "combat",
                    "content": f"Combat Status:\nYour HP: {character.hp}/{character.max_hp}\n{npc.name} HP: {npc.hp}/{npc.max_hp}"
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
            """Send detailed location information to the player"""
            character = self.world.characters[websocket]
            location_info = self.world.get_location_info(location_name)
            
            await websocket.send(json.dumps({
                "type": "location",
                "content": location_info
            }))
            
            # Send combat-ready NPCs separately
            npcs = self.world.get_npcs_in_location(location_name)
            hostile_npcs = [npc for npc in npcs if npc.is_hostile(character)]
            if hostile_npcs:
                await websocket.send(json.dumps({
                    "type": "warning",
                    "content": f"\nCAUTION: Hostile creatures nearby: {', '.join(npc.name for npc in hostile_npcs)}"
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
            # Remove the player first, so we don't broadcast to a closed connection
            character = self.world.characters.pop(websocket)
            location = self.world.locations[character.location]
            location.characters.remove(character.name)
            await self.broadcast_to_location(
                character.location,
                f"{character.name} has left Norrath."
            )

async def main(host: str = "localhost", port: int = 8765):
    print("Starting main server function...")  # Debug print 6
    server = MUDServer(host, port)
    async with websockets.serve(server.handle_connection, server.host, server.port):
        print(f"MUD server started on ws://{host}:{port}")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    print("Running server main...")  # Debug print 7
    asyncio.run(main())