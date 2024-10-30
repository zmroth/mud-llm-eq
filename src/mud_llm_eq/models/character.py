from dataclasses import dataclass
from typing import List

@dataclass
class Character:
    name: str
    race: str  # Barbarian, Dark Elf, Dwarf, Erudite, Gnome, Half Elf, Halfling, High Elf, Human, Ogre, Troll, Wood Elf
    class_type: str  # Bard, Cleric, Druid, Enchanter, Magician, Monk, Necromancer, Paladin, Ranger, Rogue, Shadow Knight, Warrior, Wizard
    level: int = 1
    hp: int = 100
    mana: int = 100
    location: str = "Qeynos"
    inventory: List[str] = None

    def __post_init__(self):
        if self.inventory is None:
            self.inventory = []