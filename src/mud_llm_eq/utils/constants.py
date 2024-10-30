# src/mud_llm_eq/utils/constants.py
RACES = [
    "Barbarian", "Dark Elf", "Dwarf", "Erudite", "Gnome", "Half Elf",
    "Halfling", "High Elf", "Human", "Ogre", "Troll", "Wood Elf"
]

CLASSES = [
    "Bard", "Cleric", "Druid", "Enchanter", "Magician", "Monk",
    "Necromancer", "Paladin", "Ranger", "Rogue", "Shadow Knight",
    "Warrior", "Wizard"
]

HELP_TEXT = """Available commands:
    - say <message>: Speak to others in your location
    - look: Examine your surroundings
    - n/north, s/south, e/east, w/west: Move in a direction
    - inventory (or i): View your inventory and equipment
    - equip <item>: Equip an item from your inventory
    - unequip <slot>: Unequip an item
    - attack <target>: Attack an NPC
    - status: Check your combat status
    - flee: Try to flee from combat
    - stats: View your character stats
    - help: Show this help message
    - who: List online players
    - dm <message>: Ask the Dungeon Master a question"""