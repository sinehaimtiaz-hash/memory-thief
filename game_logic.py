"""Pure game logic for Memory Thief (no Streamlit code here)."""
import random

# name -> emoji. Add more here to make the game richer.
OBJECTS = {
    "Apple": "🍎", "Key": "🔑", "Book": "📖", "Clock": "⏰", "Camera": "📷",
    "Guitar": "🎸", "Umbrella": "☂️", "Glasses": "👓", "Rocket": "🚀",
    "Crown": "👑", "Bell": "🔔", "Diamond": "💎", "Candle": "🕯️",
    "Scissors": "✂️", "Lock": "🔒", "Hat": "🎩", "Trophy": "🏆",
    "Balloon": "🎈", "Bicycle": "🚲", "Lamp": "💡", "Phone": "📱",
    "Pizza": "🍕", "Cactus": "🌵", "Anchor": "⚓", "Compass": "🧭",
    "Gift": "🎁", "Magnet": "🧲", "Telescope": "🔭", "Feather": "🪶",
    "Teddy": "🧸",
}

MAX_LIVES = 3


def settings_for_level(level: int) -> dict:
    """Harder levels = less memorize time, and more objects every 3 levels."""
    count = min(5 + (level - 1) // 3, 9)               # 5,5,5,6,6,6,7 ... max 9
    seconds = max(1.5, round(8 - 0.6 * (level - 1), 1))  # 8.0, 7.4, 6.8 ... min 1.5
    return {"count": count, "seconds": seconds}


def new_round(level: int) -> dict:
    """Pick random objects and choose which one will be 'stolen'."""
    cfg = settings_for_level(level)
    names = random.sample(list(OBJECTS), cfg["count"])
    missing = random.choice(names)
    remaining = [n for n in names if n != missing]
    random.shuffle(remaining)          # remaining objects move to new positions
    options = names[:]
    random.shuffle(options)            # answer buttons in random order
    return {
        "objects": names,
        "missing": missing,
        "remaining": remaining,
        "options": options,
        "seconds": cfg["seconds"],
    }