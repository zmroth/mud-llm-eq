# mud-llm-eq

A small text MUD set in EverQuest's Norrath, with an LLM Dungeon Master you can talk to. I built it as a two-day experiment in October 2024. For my later EverQuest project, see [eq-content-engine](https://github.com/zmroth/eq-content-engine).

It's a prototype: four zones, basic combat and no saved characters.

## What's in it

- WebSocket server that several players can join at once
- Classic EverQuest races and classes
- Qeynos, Qeynos Hills, Blackburrow and the Qeynos Catacombs
- Combat, loot, inventory and equipment
- `dm <question>` asks the Dungeon Master about the world, through [OpenRouter](https://openrouter.ai/)

## Run it

Needs Python 3.8+. Run everything from the repo root.

```bash
git clone https://github.com/zmroth/mud-llm-eq.git
cd mud-llm-eq
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start the server
python -m src.mud_llm_eq.server

# In a second terminal (activate the venv again), start playing
python examples/simple_client.py
```

The game runs without an API key, but the Dungeon Master needs one. Put it in a `.env` file in the repo root:

```
OPENROUTER_API_KEY=your-key
# Optional
OPENROUTER_MODEL=anthropic/claude-haiku-5.5
```

## Commands

| Command | What it does |
|---|---|
| `look` | Describe where you are |
| `n` `s` `e` `w` | Move |
| `attack <full name>`, `status`, `flee` | Combat, for example `attack a gnoll pup` |
| `inventory`, `equip <item>`, `unequip <slot>` | Gear |
| `stats`, `who`, `help` | Information |
| `say <message>` | Talk to players in the same place |
| `dm <question>` | Ask the Dungeon Master |

---

An unofficial fan project, not affiliated with or endorsed by the owners of EverQuest.
