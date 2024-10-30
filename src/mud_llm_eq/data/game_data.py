# NPCs for starting areas
NPCS = {
    "qeynos_guard": {
        "id": "qeynos_guard_01",
        "name": "Guard Helminth",
        "level": 20,
        "hp": 500,
        "max_hp": 500,
        "faction": "Ally",
        "aggro": False,
        "description": "A stalwart guard of Qeynos, clad in gleaming platemail.",
        "dialog": [
            "Hail, citizen! Keep to the law and we'll have no quarrel.",
            "Watch yourself in the hills - bandits have been spotted lately.",
            "Glory to Antonius Bayle!"
        ],
        "spawn_time": 300,
        "loot_table": {}  # Guards don't drop loot
    },
    "gnoll_pup": {
        "id": "gnoll_pup_01",
        "name": "a gnoll pup",
        "level": 1,
        "hp": 30,
        "max_hp": 30,
        "faction": "KOS",
        "aggro": True,
        "description": "A young gnoll, already showing signs of aggression.",
        "spawn_time": 120,
        "loot_table": {
            "gnoll_pup_fur": 0.75,
            "small_bone": 0.5,
            "copper_pieces": 1.0
        }
    }
}

# Additional zones
ZONES = {
    "qeynos_hills_bandit_camp": {
        "name": "Bandit Camp",
        "description": "A crude encampment hidden among the hills. Rough men eye you suspiciously.",
        "connections": {"west": "Qeynos Hills"},
        "level_range": (1, 5),
        "npcs": ["bandit_scout", "bandit_thug"],
        "spawns": 4
    },
    "blackburrow_entrance": {
        "name": "Blackburrow Entrance",
        "description": "The dark mouth of a cave marks the entrance to the gnoll stronghold.",
        "connections": {"north": "Blackburrow Den", "south": "Blackburrow"},
        "level_range": (3, 8),
        "npcs": ["gnoll_pup", "gnoll_scout"],
        "spawns": 3
    }
}

# Items
ITEMS = {
    "rusty_short_sword": {
        "id": "rusty_short_sword",
        "name": "Rusty Short Sword",
        "type": "weapon",
        "slot": "primary",
        "level_req": 1,
        "class_req": ["Warrior", "Ranger", "Rogue"],
        "race_req": [],
        "stats": {"damage": 3, "delay": 24},
        "value": 2,
        "weight": 2.5,
        "description": "A weathered short sword showing signs of rust and wear."
    },
    "gnoll_pup_fur": {
        "id": "gnoll_pup_fur",
        "name": "Gnoll Pup Fur",
        "type": "crafting",
        "slot": None,
        "level_req": 1,
        "class_req": [],
        "race_req": [],
        "stats": {},
        "value": 1,
        "weight": 0.2,
        "description": "A small patch of mangy fur from a young gnoll."
    },
    "small_bone": {
        "id": "small_bone",
        "name": "Small Bone",
        "type": "crafting",
        "slot": None,
        "level_req": 1,
        "class_req": [],
        "race_req": [],
        "stats": {},
        "value": 1,
        "weight": 0.1,
        "description": "A small, gnawed-upon bone."
    }
}

# Commands for new features
COMMANDS = {
    "attack": {
        "syntax": "attack <target>",
        "description": "Initiate combat with a target"
    },
    "consider": {
        "syntax": "consider <target>",
        "description": "Evaluate the difficulty of a potential target"
    },
    "inventory": {
        "syntax": "inventory",
        "description": "View your carried items"
    },
    "equip": {
        "syntax": "equip <item>",
        "description": "Equip an item from your inventory"
    },
    "stats": {
        "syntax": "stats",
        "description": "View your character statistics"
    }
}