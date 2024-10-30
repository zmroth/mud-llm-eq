# src/mud_llm_eq/models/world.py
from typing import Dict
from src.mud_llm_eq.models.location import Location
from src.mud_llm_eq.models.character import Character

class EQWorld:
    def __init__(self):
        self.locations = self._initialize_world()
        self.characters: Dict = {}  # websocket: Character
        
    def _initialize_world(self) -> Dict[str, Location]:
        return {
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