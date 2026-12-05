"""
just a simple test script for sending state through python client
"""
import copy
import random

SAMPLE_OBJECTS = [
    {"id": "Rogue",  "sprite": "Basic Humanoid Sprites 4x_1", "posX": 1.11,  "posY": 0.0,
     "width": 1.0, "height": 1.0, "rotation": 0.0, "flipX": True,  "flipY": False},
    {"id": "Bard",   "sprite": "Basic Humanoid Sprites 4x_4", "posX": 0.28,  "posY": 0.0,
     "width": 1.0, "height": 1.0, "rotation": 0.0, "flipX": True,  "flipY": False},
    {"id": "Wizard", "sprite": "Basic Humanoid Sprites 4x_0", "posX": -0.5,  "posY": 0.0,
     "width": 1.0, "height": 1.0, "rotation": 0.0, "flipX": False, "flipY": False},
    {"id": "Druid",  "sprite": "Basic Humanoid Sprites 4x_9", "posX": -1.42, "posY": 0.0,
     "width": 1.0, "height": 1.0, "rotation": 0.0, "flipX": False, "flipY": False},
]

# Current test state, so changes build on each other between commands
test_objects = {o["id"]: copy.deepcopy(o) for o in SAMPLE_OBJECTS}


def _find_id(name):
    """Case-insensitive lookup: 'rogue' -> 'Rogue'. Returns None if unknown."""
    for token_id in test_objects:
        if token_id.lower() == name.lower():
            return token_id
    return None


async def test_send_all(conn):
    """/state - randomise position, rotation and facing of ALL tokens, send all four."""
    for obj in test_objects.values():
        obj["posX"] = round(random.uniform(-3, 3), 2)
        obj["posY"] = round(random.uniform(-2, 2), 2)
        obj["rotation"] = float(random.choice([0, 90, 180, 270]))
        obj["flipX"] = random.choice([True, False])
    await conn.send_action("send_state", objects=list(test_objects.values()))
    print("Sent random state for:", ", ".join(test_objects))


async def test_move_one(conn, name=None):
    """/move [name] - nudge ONE token (random one if no name) and send only that token."""
    if name is None:
        token_id = random.choice(list(test_objects))
    else:
        token_id = _find_id(name)
        if token_id is None:
            print(f"Unknown token '{name}'. Choose from: {', '.join(test_objects)}")
            return
    obj = test_objects[token_id]
    obj["posX"] = round(obj["posX"] + random.uniform(-1, 1), 2)
    obj["posY"] = round(obj["posY"] + random.uniform(-1, 1), 2)
    await conn.send_action("send_state", objects=[obj])
    print(f"Moved {token_id} to ({obj['posX']}, {obj['posY']})")


async def test_reset(conn):
    """/reset - send the original positions back."""
    test_objects.clear()
    test_objects.update({o["id"]: copy.deepcopy(o) for o in SAMPLE_OBJECTS})
    await conn.send_action("send_state", objects=list(test_objects.values()))
    print("Sent original state")