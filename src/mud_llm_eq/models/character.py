from dataclasses import dataclass, field
from typing import List, Dict, Optional
from .combat import CombatStats
import uuid

@dataclass
class Character:
    name: str
    race: str
    class_type: str
    level: int = 1
    hp: int = 100
    max_hp: int = 100
    mana: int = 100
    max_mana: int = 100
    location: str = "Qeynos"
    inventory: List[str] = field(default_factory=list)
    equipment: Dict[str, str] = field(default_factory=dict)
    combat_stats: CombatStats = field(default_factory=lambda: CombatStats(
        attack=10,
        defense=10,
        accuracy=10,
        evasion=10,
        magic_resist=10,
        fire_resist=10,
        cold_resist=10,
        poison_resist=10,
        disease_resist=10
    ))
    combat_target: Optional[str] = None
    max_inventory_slots: int = 20
    id: str = field(default_factory=lambda: str(uuid.uuid4()))  # Add unique ID

    def __post_init__(self):
        if self.inventory is None:
            self.inventory = []
        if self.equipment is None:
            self.equipment = {}
        if not hasattr(self, 'combat_target'):
            self.combat_target = None

    def add_item(self, item_id: str) -> tuple[bool, str]:
        """Add an item to inventory"""
        if len(self.inventory) >= self.max_inventory_slots:
            return False, "Your inventory is full!"
        self.inventory.append(item_id)
        return True, f"Added {item_id} to your inventory."

    def remove_item(self, item_id: str) -> tuple[bool, str]:
        """Remove an item from inventory"""
        if item_id in self.inventory:
            self.inventory.remove(item_id)
            return True, f"Removed {item_id} from your inventory."
        return False, "You don't have that item."

    def equip_item(self, item_id: str, item_data: dict) -> tuple[bool, str]:
        """Equip an item to the appropriate slot"""
        if item_id not in self.inventory:
            return False, "You don't have that item."
            
        # Check requirements
        if item_data['level_req'] > self.level:
            return False, f"You must be level {item_data['level_req']} to equip this."
        if item_data['class_req'] and self.class_type not in item_data['class_req']:
            return False, "Your class cannot equip this item."
        if item_data['race_req'] and self.race not in item_data['race_req']:
            return False, "Your race cannot equip this item."

        slot = item_data['slot']
        # Unequip current item in that slot if any
        if slot in self.equipment:
            old_item = self.equipment[slot]
            self.inventory.append(old_item)

        # Equip new item
        self.equipment[slot] = item_id
        self.inventory.remove(item_id)
        return True, f"You equip {item_data['name']}."

    def unequip_item(self, slot: str) -> tuple[bool, str]:
        """Unequip an item from a slot"""
        if slot not in self.equipment:
            return False, "Nothing equipped in that slot."
        if len(self.inventory) >= self.max_inventory_slots:
            return False, "Your inventory is full!"
            
        item_id = self.equipment[slot]
        self.inventory.append(item_id)
        del self.equipment[slot]
        return True, f"You unequip {item_id}."

    def get_inventory_display(self, items_data: dict) -> str:
        """Get a formatted display of inventory"""
        if not self.inventory:
            return "Your inventory is empty."
            
        result = [f"Inventory ({len(self.inventory)}/{self.max_inventory_slots}):"]
        for item_id in self.inventory:
            item = items_data.get(item_id, {"name": item_id})
            result.append(f"- {item['name']}")
        return "\n".join(result)

    def get_equipment_display(self, items_data: dict) -> str:
        """Get a formatted display of equipped items"""
        if not self.equipment:
            return "You have nothing equipped."
            
        result = ["Equipped items:"]
        for slot, item_id in self.equipment.items():
            item = items_data.get(item_id, {"name": item_id})
            result.append(f"{slot}: {item['name']}")
        return "\n".join(result)

    def take_damage(self, amount: int) -> int:
        """Take damage and return actual damage taken"""
        mitigated = max(1, amount - (self.combat_stats.defense // 10))
        self.hp -= mitigated
        return mitigated

    def heal(self, amount: int) -> int:
        """Heal for amount and return actual healing done"""
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp
    
    def is_in_combat(self) -> bool:
        """Check if character is currently in combat"""
        return self.combat_target is not None

    def start_combat(self, target_id: str) -> None:
        """Enter combat with a target"""
        self.combat_target = target_id

    def end_combat(self) -> None:
        """End combat state"""
        self.combat_target = None

    def is_alive(self) -> bool:
        """Check if character is alive"""
        return self.hp > 0

    def take_damage(self, amount: int) -> int:
        """Take damage and return actual damage taken"""
        actual_damage = min(self.hp, amount)
        self.hp -= actual_damage
        return actual_damage

    def heal(self, amount: int) -> int:
        """Heal for amount and return actual healing done"""
        before_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - before_hp

    def get_combat_stats(self) -> str:
        """Get formatted combat stats string"""
        return (
            f"Combat Stats for {self.name}:\n"
            f"HP: {self.hp}/{self.max_hp}\n"
            f"Attack: {self.combat_stats.attack}\n"
            f"Defense: {self.combat_stats.defense}\n"
            f"Accuracy: {self.combat_stats.accuracy}\n"
            f"Evasion: {self.combat_stats.evasion}"
        )