from dataclasses import dataclass, field
from typing import List, Dict, Optional

@dataclass
class NPC:
    id: str
    name: str
    level: int
    hp: int
    max_hp: int
    faction: str
    aggro: bool
    description: str
    spawn_time: int
    loot_table: Dict[str, float] = field(default_factory=dict)
    dialog: Optional[List[str]] = None
    vendor_items: Optional[Dict[str, int]] = None
    
    def is_hostile(self, character) -> bool:
        if self.faction == "KOS":
            return True
        # Add more faction logic here
        return False

    def take_damage(self, amount: int) -> int:
        self.hp -= amount
        return amount

@dataclass
class CombatStats:
    attack: int
    defense: int
    accuracy: int
    evasion: int
    magic_resist: int
    fire_resist: int
    cold_resist: int
    poison_resist: int
    disease_resist: int

@dataclass
class Item:
    id: str
    name: str
    type: str  # weapon, armor, consumable, etc.
    slot: Optional[str]  # head, chest, legs, etc.
    level_req: int
    class_req: List[str]
    race_req: List[str]
    stats: Dict[str, int]  # str, sta, dex, etc.
    value: int
    weight: float
    description: str