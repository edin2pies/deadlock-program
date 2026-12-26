"""Counter suggestions transcribed from the supplied November 2026 cheat sheet."""
from collections import defaultdict

SOURCE_URL = "https://deadlockitembuilder.com/"

COUNTERS = {
    "Abrams": ("Rebuttal", "Reactive Barrier", "Toxic Bullets", "Decay", "Healbane"),
    "Billy": ("Rebuttal", "Slowing Hex", "Dispel Magic", "Unstoppable", "Ethereal Shift"),
    "Drifter": ("Dispel Magic", "Disarming Hex", "Metal Skin", "Divine Barrier", "Plated Armor"),
    "Haze": ("Indomitable", "Plated Armor", "Metal Skin", "Dispel Magic", "Knockdown"),
    "Kelvin": ("Slowing Hex", "Knockdown", "Silence Wave", "Healbane", "Toxic Bullets"),
    "Mina": ("Slowing Hex", "Silence Wave", "Cursed Relic", "Spirit Resilience", "Spellbreaker"),
    "Paige": ("Dispel Magic", "Unstoppable", "Cursed Relic", "Silence Wave", "Reactive Barrier"),
    "Rem": ("Slowing Hex", "Counterspell", "Monster Rounds", "Healbane", "Toxic Bullets"),
    "Sinclair": ("Slowing Hex", "Spellbreaker", "Spirit Shielding", "Unstoppable", "Knockdown"),
    "Victor": ("Healbane", "Toxic Bullets", "Decay", "Spirit Burn", "Cursed Relic"),
    "Vyper": ("Dispel Magic", "Metal Skin", "Disarming Hex", "Return Fire", "Indomitable"),
    "Apollo": ("Slowing Hex", "Counterspell", "Spellbreaker", "Spirit Resilience", "Dispel Magic"),
    "Calico": ("Slowing Hex", "Silence Wave", "Cursed Relic", "Spirit Resilience", "Spellbreaker"),
    "Dynamo": ("Unstoppable", "Rescue Beam", "Knockdown", "Cursed Relic", "Ethereal Shift"),
    "Holliday": ("Indomitable", "Unstoppable", "Slowing Hex", "Spirit Resilience", "Rescue Beam"),
    "Lady Geist": ("Decay", "Silence Wave", "Cursed Relic", "Dispel Magic", "Healbane"),
    "Mirage": ("Dispel Magic", "Unstoppable", "Slowing Hex", "Metal Skin", "Reactive Barrier"),
    "Paradox": ("Dispel Magic", "Spellbreaker", "Indomitable", "Warp Stone", "Debuff Reducer"),
    "Seven": ("Dispel Magic", "Knockdown", "Cursed Relic", "Disarming Hex", "Spirit Resilience"),
    "Solomon": ("Reactive Barrier", "Spirit Shielding", "Spirit Resilience", "Slowing Hex", "Debuff Reducer"),
    "Vindicta": ("Knockdown", "Slowing Hex", "Phantom Strike", "Dispel Magic", "Metal Skin"),
    "Warden": ("Extra Stamina", "Dispel Magic", "Unstoppable", "Metal Skin", "Plated Armor"),
    "Baba": ("Dispel Magic", "Spirit Resilience", "Rebuttal", "Cursed Relic", "Knockdown"),
    "Celeste": ("Knockdown", "Slowing Hex", "Dispel Magic", "Disarming Hex", "Spellbreaker"),
    "Graves": ("Monster Rounds", "Ricochet", "Dispel Magic", "Spirit Burn", "Healbane"),
    "Infernus": ("Dispel Magic", "Debuff Reducer", "Slowing Hex", "Healbane", "Counterspell"),
    "Lash": ("Ethereal Shift", "Spirit Resilience", "Spellbreaker", "Slowing Hex", "Knockdown"),
    "Mo & Krill": ("Debuff Reducer", "Indomitable", "Slowing Hex", "Toxic Bullets", "Decay"),
    "Pocket": ("Slowing Hex", "Silence Wave", "Cursed Relic", "Divine Barrier", "Debuff Reducer"),
    "Rat King": ("Dispel Magic", "Siphon Bullets", "Decay", "Metal Skin", "Toxic Bullets"),
    "Shiv": ("Dispel Magic", "Spellbreaker", "Healbane", "Spirit Burn", "Debuff Reducer"),
    "The Doorman": ("Counterspell", "Warp Stone", "Unstoppable", "Silence Wave", "Cursed Relic"),
    "Violet": ("Reactive Barrier", "Spirit Shielding", "Debuff Reducer", "Dispel Magic", "Spirit Resilience"),
    "Bebop": ("Dispel Magic", "Counterspell", "Indomitable", "Unstoppable", "Reactive Barrier"),
    "Deadman Danny": ("Spirit Shielding", "Reactive Barrier", "Slowing Hex", "Knockdown", "Spirit Resilience"),
    "Grey Talon": ("Rusted Barrel", "Knockdown", "Slowing Hex", "Spellbreaker", "Spirit Resilience"),
    "Ivy": ("Counterspell", "Unstoppable", "Dispel Magic", "Metal Skin", "Knockdown"),
    "McGinnis": ("Monster Rounds", "Spirit Resilience", "Knockdown", "Warp Stone", "Metal Skin"),
    "Nurse Harrow": ("Healbane", "Knockdown", "Spirit Shielding", "Disarming Hex", "Unstoppable"),
    "Silver": ("Metal Skin", "Disarming Hex", "Slowing Hex", "Warp Stone", "Return Fire"),
    "Venator": ("Metal Skin", "Disarming Hex", "Rusted Barrel", "Plated Armor", "Suppressor"),
    "Viscous": ("Rebuttal", "Cursed Relic", "Knockdown", "Silence Wave", "Warp Stone"),
    "Wraith": ("Rusted Barrel", "Unstoppable", "Plated Armor", "Disarming Hex", "Metal Skin"),
    "Yamato": ("Dispel Magic", "Spirit Resilience", "Spellbreaker", "Silence Wave", "Cursed Relic"),
}


def recommendations(opponents):
    """Rank by number of opponents covered, then by position on the sheet."""
    matches = defaultdict(lambda: {"heroes": [], "rank_sum": 0})
    for hero in dict.fromkeys(opponents):
        for rank, item in enumerate(COUNTERS.get(hero, ()), start=1):
            matches[item]["heroes"].append(hero)
            matches[item]["rank_sum"] += rank
    for details in matches.values():
        details["count"] = len(details["heroes"])
    return sorted(matches.items(), key=lambda entry: (
        -entry[1]["count"], entry[1]["rank_sum"], entry[0]
    ))
