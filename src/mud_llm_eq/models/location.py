# src/mud_llm_eq/models/location.py
from typing import Dict, Set

class Location:
    def __init__(self, name: str, description: str, connections: Dict[str, str]):
        self.name = name
        self.description = description
        self.connections = connections  # direction: location_name
        self.characters: Set[str] = set()
        self.npcs: Set[str] = set()
        self.items: Set[str] = set()