import random
from typing import Optional, Tuple, Callable
import asyncio
import math
from dataclasses import dataclass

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

class CombatSystem:
    def __init__(self):
        self.active_battles = {}  # {battle_id: Battle}
        self.message_callback = None  # Will be set by the server
        
    def set_message_callback(self, callback: Callable):
        """Set the callback for sending messages to players"""
        self.message_callback = callback
        
    async def initiate_combat(self, attacker, defender) -> Tuple[bool, str]:
        """Start combat between two entities (player/NPC)"""
        try:
            if not self._can_attack(attacker, defender):
                return False, "You cannot attack that target."
                
            attacker_id = getattr(attacker, 'id', attacker.name)
            defender_id = getattr(defender, 'id', defender.name)
            battle_id = f"{attacker_id}_{defender_id}"
            
            if battle_id in self.active_battles:
                return False, "You are already in combat!"
                
            self.active_battles[battle_id] = Battle(attacker, defender)
            asyncio.create_task(self._run_combat(battle_id))
            return True, f"You attack {defender.name}!"
            
        except Exception as e:
            print(f"Combat initiation error: {str(e)}")
            return False, f"Combat error: {str(e)}"
        
    def _can_attack(self, attacker, defender) -> bool:
        # Check range, level difference, PvP rules, etc.
        return True
        
    async def _run_combat(self, battle_id):
        try:
            battle = self.active_battles[battle_id]
            while battle.is_active():
                await asyncio.sleep(2)  # Combat round every 2 seconds
                round_result = battle.process_round()
                await self._broadcast_combat_messages(battle_id, round_result)
                
                # Check for combat end
                if not battle.is_active():
                    await self._handle_combat_end(battle_id)
                    
        except Exception as e:
            print(f"Combat error in battle {battle_id}: {str(e)}")
            await self._handle_combat_end(battle_id)
            
    async def _broadcast_combat_messages(self, battle_id: str, round_result: dict):
        """Send combat messages to participants"""
        if self.message_callback and battle_id in self.active_battles:
            battle = self.active_battles[battle_id]
            messages = round_result.get("messages", [])
            
            for message in messages:
                # Send to attacker if it's a player
                if hasattr(battle.attacker, 'name'):
                    await self.message_callback(battle.attacker, {
                        "type": "combat",
                        "content": message
                    })
                    
    async def _handle_combat_end(self, battle_id: str):
        """Handle the end of combat"""
        if battle_id in self.active_battles:
            battle = self.active_battles[battle_id]
            
            # Determine winner and loser
            attacker_alive = battle.attacker.hp > 0
            defender_alive = battle.defender.hp > 0
            
            if attacker_alive and not defender_alive:
                winner, loser = battle.attacker, battle.defender
                message = f"{winner.name} has defeated {loser.name}!"
            elif defender_alive and not attacker_alive:
                winner, loser = battle.defender, battle.attacker
                message = f"{winner.name} has defeated {loser.name}!"
            else:
                message = "The battle has ended in a draw!"
                
            # Broadcast final message
            if self.message_callback:
                await self.message_callback(battle.attacker, {
                    "type": "combat",
                    "content": message
                })
                
            # Clear combat state
            if hasattr(battle.attacker, 'end_combat'):
                battle.attacker.end_combat()
            if hasattr(battle.defender, 'end_combat'):
                battle.defender.end_combat()
                
            # Remove battle from active battles
            del self.active_battles[battle_id]

class Battle:
    def __init__(self, attacker, defender):
        self.attacker = attacker
        self.defender = defender
        self.round = 0
        
    def process_round(self) -> dict:
        self.round += 1
        results = {"round": self.round, "messages": []}
        
        # Process attacker's turn
        damage = self._calculate_damage(self.attacker, self.defender)
        if damage > 0:
            self.defender.take_damage(damage)
            results["messages"].append(
                f"{self.attacker.name} hits {self.defender.name} for {damage} damage!"
            )
        else:
            results["messages"].append(
                f"{self.attacker.name}'s attack MISSES {self.defender.name}!"
            )
            
        # Process defender's turn if still alive
        if self.defender.hp > 0:
            damage = self._calculate_damage(self.defender, self.attacker)
            if damage > 0:
                self.attacker.take_damage(damage)
                results["messages"].append(
                    f"{self.defender.name} hits {self.attacker.name} for {damage} damage!"
                )
            else:
                results["messages"].append(
                    f"{self.defender.name}'s attack MISSES {self.attacker.name}!"
                )
                
        return results
        
    def _calculate_damage(self, attacker, defender) -> int:
        # Base damage calculation
        base_damage = attacker.level * 2
        
        # Apply weapon damage if equipped
        if hasattr(attacker, 'equipment') and attacker.equipment.get('weapon'):
            base_damage += attacker.equipment['weapon'].stats.get('damage', 0)
            
        # Apply armor mitigation
        if hasattr(defender, 'equipment'):
            armor = sum(item.stats.get('armor', 0) for item in defender.equipment.values())
            base_damage = max(1, base_damage - (armor * 0.5))
            
        # Add randomness
        damage_variance = random.uniform(0.8, 1.2)
        final_damage = math.floor(base_damage * damage_variance)
        
        # Check for miss
        if random.random() < 0.1:  # 10% miss chance
            return 0
            
        return max(1, final_damage)
        
    def is_active(self) -> bool:
        return self.attacker.hp > 0 and self.defender.hp > 0