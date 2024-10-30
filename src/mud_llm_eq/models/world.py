from typing import Dict, Tuple
import json
import asyncio
from .location import Location
from .character import Character
from .npc import NPC
from .combat import CombatSystem
from ..data.game_data import NPCS, ZONES, ITEMS

class EQWorld:
    def __init__(self):
        self.locations = self._initialize_world()
        self.characters: Dict = {}  # websocket: Character
        self.npcs: Dict[str, NPC] = {}  # npc_id: NPC
        self.items = ITEMS  # Static item data
        self.combat_system = CombatSystem()  # Initialize combat system
        self._spawn_npcs()

    async def initiate_combat(self, attacker, defender) -> Tuple[bool, str]:
        """Wrapper for combat system initiation"""
        try:
            # Add IDs if they don't exist
            if not hasattr(attacker, 'id'):
                attacker.id = attacker.name
            if not hasattr(defender, 'id'):
                defender.id = defender.name

            return await self.combat_system.initiate_combat(attacker, defender)
        except Exception as e:
            print(f"Combat initiation error: {str(e)}")
            return False, f"Combat error: {str(e)}"
        
    def _initialize_world(self) -> Dict[str, Location]:
        # Start with our base locations
        world = {
            "Qeynos": Location(
                "Qeynos",
                "The mighty human city of Qeynos stands as a beacon of hope in Antonica.",
                {"north": "Blackburrow", "east": "Qeynos Hills", "south": "Qeynos Catacombs"}
            ),
            "Blackburrow": Location(
                "Blackburrow",
                "A dangerous gnoll stronghold carved into the hills north of Qeynos.",
                {"south": "Qeynos"}
            ),
            "Qeynos Hills": Location(
                "Qeynos Hills",
                "Rolling hills stretch eastward from Qeynos, teeming with wildlife and bandits.",
                {"west": "Qeynos"}
            ),
            "Qeynos Catacombs": Location(
                "Qeynos Catacombs",
                "Dark tunnels snake beneath the city, home to rats and worse things.",
                {"north": "Qeynos"}
            )
        }
        
        # Add new zones from game_data
        for zone_id, zone_data in ZONES.items():
            world[zone_id] = Location(
                zone_data["name"],
                zone_data["description"],
                zone_data["connections"]
            )
            
        return world
        
    def _spawn_npcs(self):
        """Spawn initial NPCs in the world"""
        # Spawn guards in Qeynos
        guard = NPCS["qeynos_guard"]
        guard_npc = NPC(**guard)
        self.npcs[guard["id"]] = guard_npc
        self.locations["Qeynos"].npcs.add(guard["id"])
        
        # Spawn gnolls in Blackburrow
        gnoll = NPCS["gnoll_pup"]
        gnoll_npc = NPC(**gnoll)
        self.npcs[gnoll["id"]] = gnoll_npc
        self.locations["Blackburrow"].npcs.add(gnoll["id"])
        
    def get_npcs_in_location(self, location_name: str) -> list:
        """Get all NPCs in a given location"""
        location = self.locations.get(location_name)
        if not location:
            return []
            
        return [self.npcs[npc_id] for npc_id in location.npcs]

    async def handle_combat_death(self, character_id: str, location_name: str):
        """Handle death of a character or NPC"""
        location = self.locations.get(location_name)
        if not location:
            return

        if character_id in self.npcs:
            # NPC died
            npc = self.npcs[character_id]
            location.npcs.remove(character_id)
            # Schedule respawn
            import asyncio
            await asyncio.sleep(npc.spawn_time)
            await self.respawn_npc(character_id, location_name)
        else:
            # Player died - handle player death (respawn at bind point, etc.)
            for websocket, char in self.characters.items():
                if char.name == character_id:
                    char.hp = char.max_hp
                    char.location = "Qeynos"  # Respawn in Qeynos
                    char.combat_target = None
                    break
        
    def get_location_info(self, location_name: str) -> str:
        """Get detailed information about a location including NPCs"""
        location = self.locations.get(location_name)
        if not location:
            return "Location not found."
            
        info = [
            f"\n{location.name}",
            f"{location.description}"
        ]
        
        # Add exits
        exits = list(location.connections.keys())
        if exits:
            info.append(f"\nExits: {', '.join(exits)}")
            
        # Add NPCs
        npcs = self.get_npcs_in_location(location_name)
        if npcs:
            info.append("\nNPCs present:")
            for npc in npcs:
                info.append(f"- {npc.name} {'[Aggressive]' if npc.aggro else ''}")
                
        # Add players
        players = list(location.characters)
        if players:
            info.append("\nPlayers here:")
            info.append(f"- {', '.join(players)}")
            
        return "\n".join(info)
        
    async def respawn_npc(self, npc_id: str, location_name: str):
        """Respawn an NPC after death or on timer"""
        if npc_id in NPCS:
            npc_data = NPCS[npc_id.split('_')[0]]  # Get base NPC data
            new_npc = NPC(**npc_data)
            self.npcs[npc_id] = new_npc
            self.locations[location_name].npcs.add(npc_id)

    async def broadcast_to_combat(self, battle_id: str, message: str):
        """Broadcast combat messages to participants"""
        if battle_id in self.combat_system.active_battles:
            battle = self.combat_system.active_battles[battle_id]
            # Find websocket for attacker if it's a player
            for websocket, char in self.characters.items():
                if char == battle.attacker:
                    await websocket.send(json.dumps({
                        "type": "combat",
                        "content": message
                    }))
                    break