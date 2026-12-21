"""Pet definitions and unlockables."""

PETS = {
    "dog": {"emoji": "\U0001F436", "lines": ["   /\\_/\\", "  ( o.o )", "   > ^ <"]},
    "cat": {"emoji": "\U0001F431", "lines": ["  /\\_/\\", " ( o.o )", "  > ^ <"]},
    "lizard": {"emoji": "\U0001F98E", "lines": ["  ~~~~~", " ( o.o )", "  \\___/"]},
}

HATS = {
    "none": {"min": 0, "art": ""},
    "beanie": {"min": 5, "art": "  (###)  "},
    "tophat": {"min": 15, "art": "  [===]  \n  |   |  "},
    "crown": {"min": 50, "art": "  \\^^^/  "},
}

BEDS = {
    "none": {"min": 0, "art": ""},
    "cardboard": {"min": 1, "art": "  [____]  "},
    "cushion": {"min": 10, "art": "  (~~~~)  "},
    "throne": {"min": 30, "art": "  [====]  "},
}

HAT_ORDER = ["none", "beanie", "tophat", "crown"]
BED_ORDER = ["none", "cardboard", "cushion", "throne"]


def unlocked_hats(commits):
    return [h for h in HAT_ORDER if commits >= HATS[h]["min"]]


def unlocked_beds(commits):
    return [b for b in BED_ORDER if commits >= BEDS[b]["min"]]


def render_pet(state):
    pet = PETS.get(state["pet"], PETS["dog"])
    hat = state["equipped"].get("hat", "none")
    bed = state["equipped"].get("bed", "none")
    lines = []
    hat_art = HATS.get(hat, HATS["none"])["art"]
    if hat_art:
        lines.extend(hat_art.split("\n"))
    lines.extend(pet["lines"])
    bed_art = BEDS.get(bed, BEDS["none"])["art"]
    if bed_art:
        lines.append(bed_art)
    name = state.get("name", "pet")
    commits = state.get("commits", 0)
    lines.append(f"  {name}  ({commits} commits)")
    return "\n".join(lines)


def mini(state):
    pet = PETS.get(state["pet"], PETS["dog"])
    name = state.get("name", "pet")
    commits = state.get("commits", 0)
    hat = state["equipped"].get("hat", "none")
    hat_str = "" if hat == "none" else " \U0001F3A9"
    return f"{pet['emoji']} {name}{hat_str} [{commits}]"
