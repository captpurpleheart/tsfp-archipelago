"""
Game facts for TimeSplitters: Future Perfect (GameCube, NTSC-U "G3FE69", played through Dolphin).

Everything learned with Dolphin Memory Engine and the debugger goes in THIS file, so the world
(generation side) and the client (game side) always agree.

Scope: all 27 Arcade League missions and 21 Challenges (48 in total), the 13 story levels and
their objectives, all 150 characters, the 13 cheats and the 34 arcade weapons.

TROPHIES    One 4-byte value per mission, 0x18 apart, starting at 0x80502D34. The LAST byte of
            each value is read (0 = none, 1 = Bronze ... 4 = Platinum).

UNLOCKS     The game decides whether something is unlocked by evaluating a small "condition"
            (5 words) with the function at 0x801C1024. Word 0 is the condition's type:
                0 = always locked   1 = always unlocked   5 = one reward flag   8 = whole league ...
            Every mission has its own condition inside its mission definition (the two words just
            before it are always 2 and 0xBF800000). The client simply writes 1 (unlocked) or
            0 (locked) into word 0, so the save data and reward flags are never touched.
            These conditions are part of the game's own data and go back to normal whenever the
            game is restarted.
            Honorary and Elite League have their own conditions; the client sets them to 1 so both
            leagues are open from the start.
"""
from dataclasses import dataclass

GAME_NAME = "TimeSplitters Future Perfect"
WORLD_VERSION = "1.6.0"     # keep in step with archipelago.json

# The first 6 bytes of emulated memory (0x80000000) are the disc's game ID.
GAME_ID_ADDRESS = 0x80000000
GAME_ID: bytes | None = b"G3FE69"

# Archipelago item/location IDs must be unique within this game. IDs come from the
# position in GROUPS, so don't reorder it once seeds exist.
BASE_ID = 7_620_000

TIERS = ("Bronze", "Silver", "Gold", "Platinum")   # trophy byte values 1-4
TROPHY_BASE_ADDRESS = 0x80502D37   # last byte of the first challenge's 4-byte trophy value
TROPHY_STRIDE = 0x18

CONDITION_UNLOCKED = 1
CONDITION_LOCKED = 0
CONDITION_MARKER = (2, 0xBF800000)   # the two words just before every mission condition

# League conditions ("previous league complete"). Writing 1 opens the league from the start.
LEAGUE_CONDITIONS = {"HL": 0x8047629C, "EL": 0x804762B0}

# (prefix, group, ((mission, condition address), ...) in unlock order)
# Condition addresses were found in the game's mission definitions. Two openers could not be told
# apart from the data alone; they are marked CHECK. Test: write 0 to 0x80463D00 and see whether
# Vamping In Venice locks. If I Like Dead People locks instead, swap the two CHECK addresses.
GROUPS: tuple[tuple[str, str, tuple[tuple[str, int], ...]], ...] = (
    ("Challenge", "Behead The Undead", (("Brain Drain", 0x8045F728), ("Rare Or Well Done?", 0x8045F878), ("Boxing Clever", 0x8045F9E8))),
    ("Challenge", "Cut-Out Shoot-Out", (("Hart Attack", 0x8045FCE0), ("Come Hell Or High Water", 0x8045FB50), ("Balls Of Steel", 0x8045FE5C))),
    ("Challenge", "Cat Driving", (("The Cat's Out Of The Bag", 0x804601F8), ("Lap It Up", 0x80460354), ("The Cat's Pajamas", 0x804604B0))),
    ("Challenge", "Super Smashing Great", (("Avec Le Brique", 0x8046082C), ("Absolutely Potty", 0x804609FC), ("Don't Lose Your Bottle", 0x8046069C))),
    ("Challenge", "TimeSplitters 'Story' Classic", (("Queen Of Harts", 0x80460DDC), ("Sammy Hammy Namby Pamby", 0x80460E98), ("Glimpse Of Stocking", 0x80460F54))),
    ("Challenge", "Monkeying Around", (("Electro Chimp Discomatic", 0x804611BC), ("Melon Heist", 0x804613A4), ("Brass Monkeys", 0x804616B4))),
    ("Challenge", "Miscellaneous Challenges", (("Cortez Can't Jump!", 0x804619C4), ("TSUG: TimeSplitters Underground", 0x80461C48), ("Plainly Off His Rocker", 0x8046181C))),
    ("AL", "One Gun Fun", (("Rockets 101", 0x80463394), ("Big Game Hunt", 0x8046357C), ("Divine Immolation", 0x80463730))),
    ("AL", "Nightstick", (("Commuting Will Kill You", 0x80462E14), ("Toy Soldiers", 0x80462FE8), ("Dam Cold Out Here!", 0x804631D0))),
    ("AL", "On The Take", (("Vamping In Venice", 0x80463D00), ("Pirate Gold", 0x80463918), ("Virtual Brutality", 0x80464AF0))),  # CHECK opener
    ("HL", "Dead Weight", (("A Pox Of Mox", 0x8046226C), ("Rumble In The Jungle", 0x8046247C), ("Freak Unique", 0x80462644))),
    ("HL", "Fever Pitch", (("Outbreak Hotel", 0x80463EB4), ("Missile Bunker", 0x80464078), ("Bag Slag", 0x80464218))),
    ("HL", "Mode Madness", (("I Like Dead People", 0x804648FC), ("Zany Zeppelin", 0x80463B0C), ("Lip Up Fatty", 0x80464CD4))),  # CHECK opener
    ("EL", "Smash 'N Grab", (("Screw Loose", 0x8046280C), ("Oh Shoal-O-Mio", 0x804629F4), ("Astro Jocks", 0x80462C04))),
    ("EL", "Group Therapy", (("Zone Control", 0x80464400), ("Front Loaded", 0x80464578), ("Old Blaggers", 0x80464738))),
    ("EL", "Retro Chique", (("The Dead, The Bad And The Silly", 0x80464E6C), ("Ninja Garden", 0x80465030), ("Sock It To Them", 0x80465204))),
)


@dataclass(frozen=True)
class Mission:
    index: int                 # position in MISSIONS; IDs and trophy slots derive from it
    name: str
    prefix: str                # "AL", "HL", "EL" or "Challenge"
    group: str
    slot: int                  # 0 = group opener, 1 = second mission, 2 = third mission
    trophy_address: int
    condition_address: int     # word 0 = condition type: client writes 1 (unlocked) or 0 (locked)

    @property
    def item_name(self) -> str:
        return f"{self.prefix} - {self.group} - {self.name}"


MISSIONS: tuple[Mission, ...] = tuple(
    Mission(
        index=3 * g + slot, name=name, prefix=prefix, group=group, slot=slot,
        trophy_address=TROPHY_BASE_ADDRESS + TROPHY_STRIDE * (3 * g + slot),
        condition_address=condition,
    )
    for g, (prefix, group, missions) in enumerate(GROUPS)
    for slot, (name, condition) in enumerate(missions)
)

# ---- Characters ----
# The character roster is a table of 150 entries, 0x30 bytes apart from 0x80474690, and each
# entry starts with that character's unlock condition (same types as the missions).
# Every character (including the 67 that are normally open from the
# start) is an item named just after the character, and stays locked until received.
# Names from your corrected list. (name, condition address, roster entry, open by default).
# The comment is how the character normally unlocks.
CHARACTERS: tuple[tuple[str, int, int, bool], ...] = (
    ("Cortez", 0x80474690, 0, True),  # unlocked by default
    ("Henchman Cortez", 0x804746C0, 1, False),  # Story: The Russian Connection on Normal
    ("Dr. Cortez", 0x804746F0, 2, False),  # Story: You Genius, You Genix on Normal
    ("Time Assassin Cortez", 0x80474720, 3, False),  # Story: You Take the High Road on Normal
    ("Captain Ash", 0x80474750, 4, True),  # unlocked by default
    ("Harry Tipper", 0x80474780, 5, True),  # unlocked by default
    ("Swinging Tipper", 0x804747B0, 6, False),  # Story: The Russian Connection on Easy
    ("Jo-Beth Casey", 0x804747E0, 7, True),  # unlocked by default
    ("Amy Chen", 0x80474810, 8, True),  # unlocked by default
    ("Dr. Amy", 0x80474840, 9, False),  # Story: You Genius, You Genix on Easy
    ("R-110", 0x80474870, 10, True),  # unlocked by default
    ("Victorian Crow", 0x804748A0, 11, False),  # Story: Future Perfect (final level) on Normal
    ("Karma Crow", 0x804748D0, 12, False),  # Story: Future Perfect (final level) on Hard
    ("Jacob Crow", 0x80474900, 13, False),  # Story: Future Perfect (final level) on Easy
    ("Mad Old Crow", 0x80474930, 14, False),  # Story: Future Perfect (final level) on Easy
    ("Anya", 0x80474960, 15, False),  # Story: Time To Split on Normal
    ("Captain Fitzgerald", 0x80474990, 16, True),  # unlocked by default
    ("Nobby Peters", 0x804749C0, 17, False),  # Toy Soldiers earned (Bronze trophy)
    ("Sapper Johnson", 0x804749F0, 18, False),  # Sammy Hammy Namby Pamby earned (Bronze trophy)
    ("Tommy Jenkins", 0x80474A20, 19, False),  # every mission in Elite League with Bronze or better
    ("Ivor Baddic", 0x80474A50, 20, True),  # unlocked by default
    ("Pulov Yuran", 0x80474A80, 21, False),  # Plainly Off His Rocker earned (Bronze trophy)
    ("Comrade Papadov", 0x80474AB0, 22, False),  # Lap It Up earned (Bronze trophy)
    ("Warrant Officer Cain", 0x80474AE0, 23, False),  # Story: Scotland the Brave on Normal
    ("Warrant Officer Keely", 0x80474B10, 24, False),  # every mission in Honorary League with Silver or better
    ("Deep Diver", 0x80474B40, 25, False),  # Oh Shoal-O-Mio earned (Bronze trophy)
    ("The Jungle Queen", 0x80474B70, 26, False),  # Story: Scotland the Brave on Easy
    ("Robot Louis Stevenson", 0x80474BA0, 27, False),  # Story: You Take the High Road on Easy
    ("John Smith", 0x80474BD0, 28, True),  # unlocked by default
    ("Jim Smith", 0x80474C00, 29, False),  # Story: Future Perfect (final level) on Easy (co-op?)
    ("Fergal Stack", 0x80474C30, 30, False),  # every mission in Amateur League with Bronze or better
    ("Khallos", 0x80474C60, 31, True),  # unlocked by default
    ("Booty Guard", 0x80474C90, 32, False),  # Zany Zeppelin earned (Bronze trophy)
    ("Kitten Celeste", 0x80474CC0, 33, False),  # Story: The Khallos Express on Easy
    ("Henchwoman", 0x80474CF0, 34, True),  # unlocked by default
    ("Elite Henchwoman", 0x80474D20, 35, False),  # Story: The Khallos Express on Normal
    ("Henchman", 0x80474D50, 36, True),  # unlocked by default
    ("Elite Henchman", 0x80474D80, 37, False),  # Melon Heist earned (Bronze trophy)
    ("Vlad the Installer", 0x80474DB0, 38, False),  # Big Game Hunt earned (Bronze trophy)
    ("Leonid", 0x80474DE0, 39, False),  # Commuting Will Kill You earned (Bronze trophy)
    ("Oleg", 0x80474E10, 40, False),  # TSUG: TimeSplitters Underground earned (Bronze trophy)
    ("Dr. Peabody", 0x80474E40, 41, False),  # every mission in Amateur League with Gold or better
    ("Nurse Gulag", 0x80474E70, 42, True),  # unlocked by default
    ("The Deerhaunter", 0x80474EA0, 43, True),  # unlocked by default
    ("Carrion Carcass", 0x80474ED0, 44, False),  # Rare Or Well Done? earned (Bronze trophy)
    ("Headsprouter", 0x80474F00, 45, True),  # unlocked by default
    ("Mr. Fleshcage", 0x80474F30, 46, False),  # 7 challenge groups complete with Bronze or better
    ("Clip Clamp", 0x80474F60, 47, True),  # unlocked by default
    ("Crispin", 0x80474F90, 48, True),  # unlocked by default
    ("Gideon Gout", 0x80474FC0, 49, False),  # every mission in Amateur League with Silver or better
    ("Daisy Dismay", 0x80474FF0, 50, False),  # Story: Future Perfect (final level) on Easy (co-op?)
    ("Jed", 0x80475020, 51, False),  # 7 challenge groups complete with Gold or better
    ("Arthur Aching", 0x80475050, 52, False),  # Story: Mansion of Madness on Easy
    ("Gilbert Gastric", 0x80475080, 53, False),  # The Cat's Pajamas earned (Bronze trophy)
    ("Jo-Barf Creepy", 0x804750B0, 54, False),  # Story: What Lies Below on Normal
    ("Gladstone", 0x804750E0, 55, True),  # unlocked by default
    ("Blanche Deadwood", 0x80475110, 56, True),  # unlocked by default
    ("Gaston Boucher", 0x80475140, 57, False),  # Story: Mansion of Madness on Normal
    ("Dr. Lancet", 0x80475170, 58, False),  # Story: What Lies Below on Easy
    ("Dr. Pustule", 0x804751A0, 59, True),  # unlocked by default
    ("Nurse Tourniquet", 0x804751D0, 60, True),  # unlocked by default
    ("Nurse Sputum", 0x80475200, 61, False),  # Missile Bunker earned (Bronze trophy)
    ("Lenny Oldburn", 0x80475230, 62, True),  # unlocked by default
    ("Edwina", 0x80475260, 63, True),  # unlocked by default
    ("Deadwina", 0x80475290, 64, False),  # I Like Dead People earned (Bronze trophy)
    ("Brother Bartholomew", 0x804752C0, 65, True),  # unlocked by default
    ("Sister Faith", 0x804752F0, 66, False),  # every mission in Elite League with Silver or better
    ("Envirosuit", 0x80475320, 67, True),  # unlocked by default
    ("Neophyte Lucian", 0x80475350, 68, False),  # Zone Control earned (Bronze trophy)
    ("Neophyte Constance", 0x80475380, 69, False),  # every mission in Honorary League with Bronze or better
    ("Security", 0x804753B0, 70, True),  # unlocked by default
    ("Jack Sprocket", 0x804753E0, 71, False),  # Story: Breaking and Entering on Normal
    ("Inceptor", 0x80475410, 72, False),  # Story: Breaking and Entering on Easy
    ("Inceptress", 0x80475440, 73, True),  # unlocked by default
    ("The Freak", 0x80475470, 74, True),  # unlocked by default
    ("Tin-Legs Tommy", 0x804754A0, 75, False),  # Boxing Clever earned (Bronze trophy)
    ("SecuriDroid XP", 0x804754D0, 76, True),  # unlocked by default
    ("The General", 0x80475500, 77, False),  # Story: Time To Split on Easy
    ("Private Hicks", 0x80475530, 78, True),  # unlocked by default
    ("Private Jones", 0x80475560, 79, False),  # Story: Something to Crow About on Normal
    ("Lazarus Mumble", 0x80475590, 80, True),  # unlocked by default
    ("Mordecai Jones", 0x804755C0, 81, False),  # Story: Machine Wars on Easy
    ("Ghengis Kant", 0x804755F0, 82, False),  # Story: Machine Wars on Normal
    ("Angel Forge", 0x80475620, 83, True),  # unlocked by default
    ("Prison Officer", 0x80475650, 84, False),  # Screw Loose earned (Bronze trophy)
    ("Lt. Black", 0x80475680, 85, True),  # unlocked by default
    ("INSETICK SD/12", 0x804756B0, 86, True),  # unlocked by default
    ("INSETICK SK/10", 0x804756E0, 87, False),  # every mission in Elite League with Gold or better
    ("PROMETHEUS SD/7", 0x80475710, 88, True),  # unlocked by default
    ("PROMETHEUS SD/8", 0x80475740, 89, False),  # Virtual Brutality earned (Bronze trophy)
    ("GOLIATH SD/9", 0x80475770, 90, False),  # Story: Something to Crow About on Easy
    ("Med-Unit 6", 0x804757A0, 91, True),  # unlocked by default
    ("Time Assassin", 0x804757D0, 92, False),  # Story: The Hooded Man on Normal
    ("Berserker Splitter", 0x80475800, 93, False),  # Story: The Hooded Man on Easy
    ("Monkey", 0x80475830, 94, True),  # unlocked by default
    ("Cyborg Chimp", 0x80475860, 95, True),  # unlocked by default
    ("Brains", 0x80475890, 96, False),  # Brain Drain earned (Bronze trophy)
    ("Ninja Monkey", 0x804758C0, 97, True),  # unlocked by default
    ("Renzo", 0x804758F0, 98, True),  # unlocked by default
    ("Goddard", 0x80475920, 99, False),  # Come Hell Or High Water earned (Bronze trophy)
    ("Schmidt", 0x80475950, 100, True),  # unlocked by default
    ("Jacque De La Morte", 0x80475980, 101, False),  # Vamping In Venice earned (Bronze trophy)
    ("Viola", 0x804759B0, 102, False),  # Hart Attack earned (Bronze trophy)
    ("Mr. Underwood", 0x804759E0, 103, False),  # Glimpse Of Stocking earned (Bronze trophy)
    ("Sewer Zombie", 0x80475A10, 104, False),  # 7 challenge groups complete with Silver or better
    ("Undead Priest", 0x80475A40, 105, True),  # unlocked by default
    ("Crypt Zombie", 0x80475A70, 106, True),  # unlocked by default
    ("Maiden", 0x80475AA0, 107, True),  # unlocked by default
    ("Changeling", 0x80475AD0, 108, False),  # every mission in Honorary League with Gold or better
    ("The Cropolite", 0x80475B00, 109, True),  # unlocked by default
    ("Jared Slim", 0x80475B30, 110, False),  # The Dead, The Bad And The Silly earned (Bronze trophy)
    ("Venus", 0x80475B60, 111, False),  # Bag Slag earned (Bronze trophy)
    ("Chastity", 0x80475B90, 112, True),  # unlocked by default
    ("Ghost", 0x80475BC0, 113, True),  # unlocked by default
    ("The Master", 0x80475BF0, 114, False),  # Divine Immolation earned (Bronze trophy)
    ("Riot Officer", 0x80475C20, 115, True),  # unlocked by default
    ("Mischief", 0x80475C50, 116, False),  # Brass Monkeys earned (Bronze trophy)
    ("Mr. Giggles", 0x80475C80, 117, True),  # unlocked by default
    ("Leo Krupps", 0x80475CB0, 118, False),  # Rumble In The Jungle earned (Bronze trophy)
    ("Stumpy", 0x80475CE0, 119, False),  # Front Loaded earned (Bronze trophy)
    ("Bear", 0x80475D10, 120, True),  # unlocked by default
    ("Kypriss", 0x80475D40, 121, True),  # unlocked by default
    ("Stone Golem", 0x80475D70, 122, True),  # unlocked by default
    ("Aztec Warrior", 0x80475DA0, 123, False),  # Avec Le Brique earned (Bronze trophy)
    ("High Priest", 0x80475DD0, 124, True),  # unlocked by default
    ("Dinosaur", 0x80475E00, 125, True),  # unlocked by default
    ("Braces", 0x80475E30, 126, False),  # Old Blaggers earned (Bronze trophy)
    ("Handyman", 0x80475E60, 127, True),  # unlocked by default
    ("Candi Skyler", 0x80475E90, 128, False),  # Screw Loose earned (Bronze trophy)
    ("R One-Oh-Seven", 0x80475EC0, 129, True),  # unlocked by default
    ("Calamari", 0x80475EF0, 130, True),  # unlocked by default
    ("Corporal Hart", 0x80475F20, 131, False),  # Story: Future Perfect (final level) on Normal
    ("Badass Cyborg", 0x80475F50, 132, False),  # Balls Of Steel earned (Bronze trophy)
    ("Snowman", 0x80475F80, 133, False),  # Dam Cold Out Here! earned (Bronze trophy)
    ("Robofish", 0x80475FB0, 134, True),  # unlocked by default
    ("Chinese Chef", 0x80475FE0, 135, False),  # Ninja Garden earned (Bronze trophy)
    ("Gingerbread Man", 0x80476010, 136, True),  # unlocked by default
    ("Duckman Drake", 0x80476040, 137, True),  # unlocked by default
    ("Koozer Mox", 0x80476070, 138, False),  # A Pox Of Mox earned (Bronze trophy)
    ("Teeth Mummy", 0x804760A0, 139, True),  # unlocked by default
    ("Captain Ed Shivers", 0x804760D0, 140, False),  # Pirate Gold earned (Bronze trophy)
    ("Gretel", 0x80476100, 141, True),  # unlocked by default
    ("Arial DaVinci", 0x80476130, 142, True),  # unlocked by default
    ("Dozer", 0x80476160, 143, False),  # Lip Up Fatty earned (Bronze trophy)
    ("Sheriff Skullface", 0x80476190, 144, True),  # unlocked by default
    ("The Shoal", 0x804761C0, 145, True),  # unlocked by default
    ("Hans", 0x804761F0, 146, False),  # Freak Unique earned (Bronze trophy)
    ("Mr. Socky", 0x80476220, 147, False),  # Sock It To Them earned (Bronze trophy)
    ("Lt. Christine Malone", 0x80476250, 148, True),  # unlocked by default
    ("Eli Scrubs", 0x80476280, 149, True),  # unlocked by default
)


def character_item_name(name: str) -> str:
    return name


CHARACTER_ITEM_NAMES: tuple[str, ...] = tuple(character_item_name(c[0]) for c in CHARACTERS)

# ---- Cheats ----
# 16 cheat entries, 0x1C bytes apart from 0x8044EE14, each with its unlock condition 8 bytes in
# (same condition types as the missions). Only the 13 cheats used in the normal game are items;
# the 3 unused ones (Infinite Ammo, Skating and one that isn't in the menu) are never touched.
# Names from your corrected list. (name, condition address, cheat entry). The comment is how the
# cheat normally unlocks; in Archipelago only the item ("<name> Unlock") unlocks it.
CHEATS: tuple[tuple[str, int, int], ...] = (
    ("Big Heads", 0x8044EE1C, 0),  # Outbreak Hotel with Bronze or better
    ("Small Heads", 0x8044EE38, 1),  # A Pox Of Mox with Bronze or better
    ("Human Gun Sounds", 0x8044EE54, 2),  # The Cat's Out Of The Bag with Bronze or better
    ("Big Hands", 0x8044EE70, 3),  # Cortez Can't Jump! with Bronze or better
    ("Paintball", 0x8044EEA8, 5),  # Absolutely Potty with Bronze or better
    ("Fat Characters", 0x8044EEC4, 6),  # Commuting Will Kill You with Bronze or better
    ("All Characters Cloaked", 0x8044EEFC, 8),  # Queen Of Harts with Bronze or better
    ("Slow Motion Deaths", 0x8044EF18, 9),  # Rockets 101 with Bronze or better
    ("Cardboard Characters", 0x8044EF34, 10),  # Hart Attack with Bronze or better
    ("Rotating Heads", 0x8044EF50, 11),  # Brain Drain with Bronze or better
    ("Old Film", 0x8044EF88, 13),  # I Like Dead People with Bronze or better
    ("8-Bit", 0x8044EFA4, 14),  # Screw Loose with Bronze or better
    ("Cascade", 0x8044EFC0, 15),  # Zone Control with Bronze or better
)

# ---- Story Mode ----
# The 13 story levels in order, as (year, name). Bit k of each progress word below is
# "level k completed".
STORY_LEVEL_DATA: tuple[tuple[int, str], ...] = (
    (2401, "Time To Split"), (1924, "Scotland the Brave"), (1969, "The Russian Connection"),
    (1969, "The Khallos Express"), (1994, "Mansion of Madness"), (1994, "What Lies Below"),
    (2052, "Breaking and Entering"), (2052, "You Genius, U Genix"), (2243, "Machine Wars"),
    (2243, "Something to Crow About"), (1924, "You Take The High Road"), (2401, "The Hooded Man"),
    (1924, "Future Perfect"),
)
STORY_LEVELS: tuple[str, ...] = tuple(f"{year} {name}" for year, name in STORY_LEVEL_DATA)
FINAL_STORY_LEVEL = len(STORY_LEVELS) - 1      # 1924 Future Perfect
STORY_DIFFICULTIES = ("Easy", "Normal", "Hard")
# Single-player completion words in the save data, one per difficulty (finishing on Hard also
# sets Normal and Easy). Only ever READ by the client: they are the story locations.
STORY_PROGRESS_WORDS = (0x8050348C, 0x80503490, 0x80503494)

# The game's setup for whatever is being played right now.
SETUP_MAP_ID = 0x805015BC          # 101 and 102 are the menus
SETUP_GAME_MODE = 0x805015BD       # 10 = story
SETUP_DIFFICULTY = 0x805015BF      # 0 Easy, 1 Normal, 2 Hard
# Map ID of each story level, in order (the game's own table at 0x803F2918, used by its
# "which story level is this map" function at 0x8002F130).
STORY_MAP_IDS = (2, 4, 18, 11, 1, 17, 6, 22, 5, 14, 9, 26, 81)
GAME_MODE_STORY = 10

# ---- Story objectives ----
# While a story level runs, 0x806128AC points at the game's list of 45 objective records, 0x4C
# bytes each: +0x00 slot number (2 bytes), +0x02 text ID (2 bytes), +0x08 type, +0x0B state.
# States: 0 unused, 1 not given yet, 2 active, 3 completing, 4 failed, 5 completed (the game's
# own "is it complete" test at 0x80220F30 is state == 5).
OBJECTIVES_POINTER = 0x806128AC
OBJECTIVE_RECORD_SIZE = 0x4C
OBJECTIVE_RECORD_COUNT = 45
OBJECTIVE_STATE_OFFSET = 0x0B
OBJECTIVE_COMPLETED = 5
RAM_START, RAM_END = 0x80000000, 0x81800000

# level -> ((slot, name, hidden), ...). Slots and names recorded by playing through every level.
# "hidden" objectives never appear on screen; you named them after what completes them. They are
# the ones to remove first if any turn out to misbehave.
STORY_OBJECTIVES: dict[int, tuple[tuple[int, str, bool], ...]] = {
    0: ((0, "Reach the Rebel Base", False),
        (1, "Use the Gun Emplacement to Defend against the TimeSplitter Attack", False),
        (2, "Help Defend the Rebel Base", False),
        (3, "Eliminate the Time Assassins in the Battlements", True),
        (4, "Reach the Bridge", True)),
    1: ((1, "Infiltrate the Castle", False),
        (2, "Locate the Time Crystal Mining Site", False),
        (3, "Gain Entry to the Meeting Hall", False),
        (4, "Access the Underground areas of the Island", False),
        (5, "Destroy the Enemy Tank", False),
        (6, "Protect Captain Ash", False),
        (7, "Help Captain Ash rescue his assistant", False),
        (10, "Escape the Trap", False),
        (12, "Eliminate Mounted Gunner at Castle Entrance", True),
        (14, "Disable the Ship Turret", True)),
    2: ((0, "Find Time Traveler", False),
        (1, "Deactivate the Electricity", False),
        (2, "Protect Harry Tipper", False),
        (3, "Gain access to Sector 3", False),
        (4, "Restore Main Power", False),
        (5, "Activate Starter Motor", False),
        (6, "Restore Water Pressure", False),
        (7, "Locate Khallos' Train", False),
        (9, "Rendezvous at the Water Tower", False),
        (10, "Destroy the Blast Door", True)),
    3: ((0, "Destroy the Helicopter", False),
        (1, "Find Khallos", False),
        (2, "Deactivate the Gas Trap", False),
        (3, "Prevent the Missile Launch", False),
        (4, "Defeat Khallos", False),
        (5, "Stop the Train", False),
        (6, "Protect Future Cortez from Henchmen", True),
        (24, "Use SAM to take out the Helicopter", True),
        (26, "Play the Slot Machine", True),
        (30, "Reach the Second Train", True)),
    4: ((0, "Investigate the Mansion", False),
        (1, "Rescue the Scientist", False),
        (2, "Locate the Lab Entrance", False),
        (3, "Defeat the Creature", False),
        (4, "Investigate the Attic", False),
        (9, "Eliminate the Bugs", True),
        (10, "Clear out the Zombies in the Dining Hall", True),
        (11, "Eliminate the Ghosts", True)),
    5: ((0, "Uncover the Identity of the Mystery Time Traveler", False),
        (1, "Protect Jo-Beth from the Zombie Horde", False),
        (2, "Eliminate Princess", False),
        (3, "Escape from the Catacombs", False),
        (10, "Unlock Security Door A", True)),
    6: ((0, "Locate Crow's Office", False),
        (1, "Penetrate Rooftop Security", False),
        (2, "Protect the Intruder", False),
        (3, "Activate Fire Suppression System", False),
        (4, "Help Amy Gain Access to Crow's Floor", False),
        (5, "Access Crow's Terminal", False),
        (6, "Return to the Lift", False)),
    7: ((0, "Find Jacob Crow", False),
        (1, "Obtain an Employee's ID Card", False),
        (2, "Pass through the Security Area with Amy", False),
        (3, "Pass through the Sterilization Sensors", False),
        (5, "Destroy Crow's Security Droids", False),
        (6, "Clear the Area of Hostiles", False),
        (14, "Decode first Security Terminal", False),
        (15, "Decode Phase Two of First Security Terminal", False),
        (16, "Destroy the Railbots", False),
        (18, "Decode Second Security Terminal", False),
        (19, "Destroy the Spiderbots", False)),
    8: ((0, "Reach the Battle Tank", False),
        (1, "Gain Access to the Processing Facility", False),
        (2, "Obtain a Cybernetic Security Implant", False),
        (3, "Locate the UltraNet Secret Laboratory", False),
        (4, "Destroy the Fighters with the GOLIATH", True),
        (5, "Activate the GOLIATH", True),
        (7, "Reach the GOLIATH", True)),
    9: ((0, "Terminate Crow", False),
        (1, "Deactivate the Central Power Core", False),
        (2, "Defeat the Battle Mech", False),
        (3, "Destroy the TimeSplitters Life Support System", False),
        (4, "Eliminate the Creature", False),
        (5, "Destroy First Security Droid", True),
        (6, "Destroy Second Security Droid", True),
        (8, "Activate the Power Node", True),
        (10, "Destroy the Electric Wall", True),
        (11, "Learn about Crow's TimeSplitter Army", True)),
    10: ((0, "Activate the Drilling Machine", False),),
    11: ((0, "Protect your Past Self from the Time Assassins", False),
         (1, "Destroy the TimeSplitter Mothership", False)),
}

# The game asks the function at 0x801C0C30 "is story level N available?" (from the level select
# and the difficulty select). It normally answers "level 0 always, otherwise if level N-1 was
# completed on Easy". The client replaces its first five instructions with:
#     lis   r4, 0x801C
#     lwz   r4, 0x0C44(r4)      # read a 32-bit mask the client keeps up to date
#     srw   r4, r4, r3          # shift by the level number
#     rlwinm r3, r4, 0, 31, 31  # keep bit 0: 1 = available
#     blr
# and stores the mask (bit N = you have that level's item) at 0x801C0C44, inside the old body.
STORY_FUNCTION = 0x801C0C30
STORY_ORIGINAL = (0x9421FFD0, 0x7C0802A6, 0x90010034, 0x93E1002C, 0x7CBF2B78, 0x93C10028)
STORY_PATCH = (0x3C80801C, 0x80840C44, 0x7C841C30, 0x548307FE, 0x4E800020)
STORY_MASK_ADDRESS = 0x801C0C44


# After a story level is beaten, the game's story flow (function at 0x80031FE8) moves on to the
# next level by itself. A second, tiny patch stops that when you don't have the next level:
# the instruction at 0x80032284 (where the flow is about to start a level) jumps to a few
# instructions placed in the now-unused rest of the 0x801C0C30 function:
#     lwz   r0, 0x30(r31)       # the instruction we replaced (story flow state)
#     cmpwi r0, 0 / bne back    # only act when a level is about to start
#     lwz   r3, 0x28(r31)       # the level it's about to start
#     check the same mask       # owned -> back, start it as normal
#     li r4, 101 / stb r4, 0x4c(r30) / b end   # not owned -> load the front end (menus) instead,
#                                              # exactly as the game does when you quit a level
#     back: b 0x80032288
STORY_FLOW_HOOK = 0x80032284
STORY_FLOW_ORIGINAL = 0x801F0030
STORY_FLOW_HOOK_WORD = 0x4818E9C4            # b 0x801C0C48
STORY_FLOW_CAVE = 0x801C0C48
STORY_FLOW_CAVE_CODE = (
    0x801F0030, 0x2C000000, 0x40820028, 0x807F0028, 0x3C80801C, 0x80840C44, 0x7C841C30,
    0x548407FF, 0x40820010, 0x38800065, 0x989E004C, 0x4BE717B8, 0x4BE71610,
)

# Three levels have no ending cutscene (The Russian Connection, Mansion of Madness, Machine Wars).
# For those the flow moves to the next level straight from the save screen, at 0x8003209C,
# and sending the game to the menus from the hook above froze it (see below).
# So a third patch catches that case earlier: the instruction at 0x8003209C (level + 1) jumps to
#     addi r4, r3, 1            # the next level
#     check the same mask       # owned -> do the replaced instruction and carry on as normal
#     li r0, 0 / stw r0, 0x4c(r30) / stw r0, 0x50(r30) / stb r0, 0x93(r30)
#     b 0x8003203C              # not owned -> the game's own "back to the menus" branch
# The three stores matter: here the flow is called by the save screen with a setup that still
# holds what the level's intro cutscene was launched with (flags 0x20000000 = "cutscene"), and
# loading the menus with that flag froze the game. A level or cutscene launch overwrites those
# fields itself; the menus branch does not, so the patch clears them.
STORY_SKIP_HOOK = 0x8003209C
STORY_SKIP_ORIGINAL = 0x38030001
STORY_SKIP_HOOK_WORD = 0x4818EBE0            # b 0x801C0C7C
STORY_SKIP_CAVE = 0x801C0C7C
STORY_SKIP_CAVE_CODE = (
    0x38830001, 0x3CC0801C, 0x80C60C44, 0x7CC62430, 0x54C607FF, 0x4182000C, 0x38030001,
    0x4BE71408, 0x38000000, 0x901E004C, 0x901E0050, 0x981E0093, 0x4BE71390,
)
# (hook address, original instruction, jump, cave address, cave code)
STORY_HOOKS = (
    (STORY_FLOW_HOOK, STORY_FLOW_ORIGINAL, STORY_FLOW_HOOK_WORD, STORY_FLOW_CAVE, STORY_FLOW_CAVE_CODE),
    (STORY_SKIP_HOOK, STORY_SKIP_ORIGINAL, STORY_SKIP_HOOK_WORD, STORY_SKIP_CAVE, STORY_SKIP_CAVE_CODE),
)

def story_item_name(level: int) -> str:
    return STORY_LEVELS[level]


def story_location_name(level: int, difficulty: int) -> str:
    return f"{STORY_LEVELS[level]} Completed ({STORY_DIFFICULTIES[difficulty]})"


def story_location_id(level: int, difficulty: int) -> int:
    return BASE_ID + 500 + level * len(STORY_DIFFICULTIES) + difficulty


def objective_location_name(level: int, name: str) -> str:
    return f"{STORY_LEVELS[level]} - {name}"


def objective_location_id(level: int, slot: int) -> int:
    return BASE_ID + 600 + level * OBJECTIVE_RECORD_COUNT + slot


STORY_ITEM_NAMES: tuple[str, ...] = tuple(story_item_name(k) for k in range(len(STORY_LEVELS)))
PROGRESSIVE_STORY_ITEM_NAME = "Progressive Story Level"


def cheat_item_name(name: str) -> str:
    return f"{name} Unlock"


CHEAT_ITEM_NAMES: tuple[str, ...] = tuple(cheat_item_name(c[0]) for c in CHEATS)
MISSION_ITEM_NAMES: tuple[str, ...] = tuple(m.item_name for m in MISSIONS)
ARCADE_ITEM_NAMES: tuple[str, ...] = tuple(m.item_name for m in MISSIONS if m.prefix != "Challenge")
CHALLENGE_ITEM_NAMES: tuple[str, ...] = tuple(m.item_name for m in MISSIONS if m.prefix == "Challenge")
MISSION_NAMES: tuple[str, ...] = tuple(m.name for m in MISSIONS)

# ---- Arcade weapons ----
# The weapon table has 70 entries, 0x3C bytes apart from 0x8043E22C, each with its unlock
# condition 0x1C bytes in (same condition types as the missions). The custom weapon set menu
# lists the weapons whose condition passes. Each weapon below is one item ("<name> Unlock");
# owning it also unlocks its dual-wield (x2) version where there is one.
# Left alone: Unarmed (always available) and the weapons the game never offers (Temporal Uplink,
# Monkey Gun (x2), TNT, Time Disrupter Grenades).
# (name, weapon id, condition address, (x2) condition address or None)
WEAPONS: tuple[tuple[str, int, int, int | None], ...] = (
    ("Baseball Bat", 54, 0x8043EEF0, None),
    ("Brick", 55, 0x8043EF2C, None),            # normally a reward (flag 11)
    ("Pistol 9mm", 2, 0x8043E2C0, 0x8043E338),
    ("Kruger 9mm", 5, 0x8043E374, 0x8043E3EC),
    ("LX-18", 8, 0x8043E428, 0x8043E4A0),
    ("Scifi Handgun", 25, 0x8043E824, 0x8043E89C),
    ("Revolver", 11, 0x8043E4DC, None),
    ("Injector", 58, 0x8043EFE0, None),
    ("Mag-Charger", 36, 0x8043EAB8, None),
    ("Flamethrower", 20, 0x8043E6F8, None),
    ("Machine Gun", 51, 0x8043EE3C, 0x8043EE78),
    ("K-SMG", 48, 0x8043ED88, 0x8043EE00),
    ("Shotgun", 53, 0x8043EEB4, None),
    ("Dispersion Gun", 15, 0x8043E5CC, None),
    ("Tactical 12-Gauge", 14, 0x8043E590, None),
    ("Soviet Rifle", 22, 0x8043E770, None),
    ("Harpoon Gun", 21, 0x8043E734, None),
    ("ElectroTool", 23, 0x8043E7AC, None),
    ("Plasma Autorifle", 35, 0x8043EA7C, None),
    ("SBP500", 59, 0x8043F01C, None),
    ("Monkey Gun", 38, 0x8043EB30, None),       # normally a reward (flag 15)
    ("Minigun", 16, 0x8043E608, None),
    ("Rocket Launcher", 30, 0x8043E950, None),
    ("Heatseeker", 29, 0x8043E914, None),
    ("Ghost Gun", 34, 0x8043EA40, None),
    ("Scifi Sniper", 32, 0x8043E9C8, None),
    ("Vintage Rifle", 19, 0x8043E6BC, None),
    ("Sniper Rifle", 18, 0x8043E680, None),
    ("Flare Gun", 12, 0x8043E518, 0x8043E554),
    ("Proximity Mines", 43, 0x8043EC5C, None),
    ("Remote Mines", 44, 0x8043EC98, None),
    ("Timed Mines", 46, 0x8043ED10, None),
    ("Grenades", 40, 0x8043EBA8, None),
    ("Plasma Grenades", 42, 0x8043EC20, None),
)


def weapon_item_name(name: str) -> str:
    return f"{name} Unlock"


WEAPON_ITEM_NAMES: tuple[str, ...] = tuple(weapon_item_name(w[0]) for w in WEAPONS)

# ---- Weapons Start with Full Reserve Ammo ----
# Player 1's reserve ammo: one halfword per ammo type from player 1's state + 0x61E (found in the
# game with tools/tsfp_reserve_watch.py: the LX-18 at +0x624, type 3; Grenades at +0x64A, type 22;
# the Flare Gun at +0x668, type 37; player 1's state was 0x80BA0EE0). The most of
# each type you can carry is the first word of its 0xE0-byte record from AMMO_TABLE (what the
# Reserve Ammo buffs raise).
RESERVE_AMMO_OFFSET = 0x61E
AMMO_TABLE = 0x8042E238
AMMO_RECORD_SIZE = 0xE0
AMMO_TYPE_COUNT = 44

# ---- Weapon buffs ----
# Whole-number weapon stats the client can raise: clip size and bullets per shot in the weapon
# table (0x29C bytes per weapon from 0x80432D7C; found with Ralf's weapon modifier codes on
# GC-Forever), and the most ammo you can carry (0xE0 bytes per ammo type from 0x8042E318).
# These are plain data: a change applies on the next reload, survives loading a level and resets
# when the game restarts. The dual-wield (x2) weapons use the same records, so they get the
# same buffs. Fire rate, accuracy and damage are left out on purpose: they would apply to
# enemies carrying the weapon as well.
# Each row is one progressive item: every copy adds `change` of the normal value, up to `copies`.
# The table comes from TSFP_Weapon_Buffs.xlsx (see docs/). The position of a row decides its item
# ID, so only ever add rows at the end.
# (weapon, stat, address, normal value, change per copy, copies, always in the pool)
WEAPON_BUFFS: tuple[tuple[str, str, int, int, float, int, bool], ...] = (
    ("Pistol 9mm", "Clip Size", 0x80432D7C, 8, 0.25, 3, False),
    ("Kruger 9mm", "Clip Size", 0x80433018, 8, 0.25, 3, False),
    ("LX-18", "Clip Size", 0x804332B4, 18, 0.25, 3, False),
    ("Revolver", "Clip Size", 0x80433550, 6, 0.25, 3, False),
    ("Tactical 12-Gauge", "Clip Size", 0x80433A88, 8, 0.25, 3, False),
    ("Dispersion Gun", "Bullets Per Shot", 0x80433D7C, 3, 0.25, 2, True),
    ("Sniper Rifle", "Clip Size", 0x8043425C, 5, 0.25, 3, False),
    ("Vintage Rifle", "Clip Size", 0x804344F8, 8, 0.25, 3, False),
    ("Harpoon Gun", "Clip Size", 0x80434A30, 12, 0.25, 3, False),
    ("Soviet Rifle", "Clip Size", 0x80434CCC, 30, 0.25, 3, False),
    ("Scifi Handgun", "Clip Size", 0x80435204, 16, 0.25, 3, False),
    ("Rocket Launcher", "Clip Size", 0x8043573C, 6, 0.25, 3, False),
    ("Scifi Sniper", "Clip Size", 0x804359D8, 8, 0.25, 3, False),
    ("Mag-Charger", "Clip Size", 0x804361AC, 12, 0.25, 3, False),
    ("Monkey Gun", "Clip Size", 0x80436448, 64, 0.25, 3, False),
    ("K-SMG", "Clip Size", 0x80437BC4, 32, 0.25, 3, False),
    ("Machine Gun", "Clip Size", 0x80437E60, 32, 0.25, 3, False),
    ("Injector", "Clip Size", 0x804390A4, 8, 0.25, 3, True),
    ("SBP500", "Clip Size", 0x80439340, 64, 0.25, 3, False),
    ("Pistol 9mm", "Reserve Ammo", 0x8042E318, 60, 0.25, 3, False),        # ammo type 1
    ("Kruger 9mm", "Reserve Ammo", 0x8042E3F8, 60, 0.25, 3, False),
    ("LX-18", "Reserve Ammo", 0x8042E4D8, 60, 0.25, 3, False),
    ("Minigun", "Reserve Ammo", 0x8042E5B8, 400, 0.25, 3, False),
    ("Sniper Rifle", "Reserve Ammo", 0x8042E698, 40, 0.25, 3, False),
    ("Vintage Rifle", "Reserve Ammo", 0x8042E778, 40, 0.25, 3, False),
    ("Scifi Sniper", "Reserve Ammo", 0x8042E858, 40, 0.25, 3, False),
    ("Soviet Rifle", "Reserve Ammo", 0x8042E938, 200, 0.25, 3, False),
    ("Shotgun", "Reserve Ammo", 0x8042EA18, 40, 0.25, 3, False),
    ("Tactical 12-Gauge", "Reserve Ammo", 0x8042EAF8, 40, 0.25, 3, False),
    ("Dispersion Gun", "Reserve Ammo", 0x8042EBD8, 40, 0.25, 3, False),
    ("Revolver", "Reserve Ammo", 0x8042ECB8, 80, 0.25, 3, False),
    ("Machine Gun", "Reserve Ammo", 0x8042ED98, 256, 0.25, 3, False),
    ("SBP500", "Reserve Ammo", 0x8042EE78, 256, 0.25, 3, False),
    ("K-SMG", "Reserve Ammo", 0x8042EF58, 200, 0.25, 3, False),
    ("K-SMG", "Reserve Grenades", 0x8042F038, 5, 0.25, 3, False),
    ("Plasma Autorifle", "Reserve Ammo", 0x8042F118, 400, 0.25, 3, False),
    ("Scifi Handgun", "Reserve Ammo", 0x8042F1F8, 200, 0.25, 3, False),
    ("Rocket Launcher", "Reserve Ammo", 0x8042F2D8, 12, 0.25, 3, False),
    ("Heatseeker", "Reserve Ammo", 0x8042F3B8, 6, 0.25, 3, False),
    ("Grenades", "Reserve Ammo", 0x8042F578, 5, 0.25, 3, False),
    ("Time Disrupter Grenades", "Reserve Ammo", 0x8042F658, 5, 0.25, 3, False),
    ("Brick", "Reserve Ammo", 0x8042F738, 40, 0.25, 3, False),
    ("Remote Mines", "Reserve Ammo", 0x8042F818, 10, 0.25, 3, False),
    ("Timed Mines", "Reserve Ammo", 0x8042F8F8, 10, 0.25, 3, False),
    ("Proximity Mines", "Reserve Ammo", 0x8042F9D8, 10, 0.25, 3, False),
    ("ElectroTool", "Reserve Ammo", 0x8042FB98, 1800, 0.25, 3, False),
    ("Ghost Gun", "Reserve Ammo", 0x8042FC78, 960, 0.25, 3, False),
    ("Flamethrower", "Reserve Ammo", 0x8042FD58, 1500, 0.25, 3, False),
    ("Harpoon Gun", "Reserve Ammo", 0x8042FE38, 48, 0.25, 3, False),
    ("Injector", "Reserve Ammo", 0x8042FF18, 48, 0.25, 3, True),
    ("Plasma Grenades", "Reserve Ammo", 0x8042FFF8, 5, 0.25, 3, False),
    ("Flare Gun", "Reserve Ammo", 0x80430298, 10, 0.25, 3, False),
    ("Mag-Charger", "Reserve Ammo", 0x80430618, 40, 0.25, 3, False),
    ("Monkey Gun", "Reserve Ammo", 0x804307D8, 256, 0.25, 3, False),
)


def weapon_buff_item_name(weapon: str, stat: str, change: float) -> str:
    return f"{weapon} +{round(change * 100)}% {stat}"


def weapon_buff_value(normal: int, change: float, copies: int) -> int:
    """The stat's value with this many copies (halves round up, so 3.75 -> 4 and 4.5 -> 5)."""
    return int(normal * (1 + change * copies) + 0.5)


WEAPON_BUFF_ITEM_NAMES: tuple[str, ...] = tuple(weapon_buff_item_name(b[0], b[1], b[4]) for b in WEAPON_BUFFS)

# ---- Which mission is running ----
# For Arcade League missions and Challenges the game's setup holds a "this is a set mission" flag
# and the mission's number, which is the same numbering as MISSIONS (0 = Brain Drain ... 47).
# A custom Arcade match leaves the old number behind but has the flag clear. (Found by comparing
# the setup in twelve different missions.)
SETUP_FLAGS_54 = 0x805015C4
SETUP_MISSION_FLAG = 0x4000
SETUP_MISSION_INDEX = 0x805015D8

# ---- Progressive Starting Armour ----
# 0x80611D90 points at the player's state for the current level (0 when there is none). Armour is
# the decimal number 0x78 bytes in, and the number after it is the size of a full bar: 11 in Story and Behead The Undead, 20 in TimeSplitters 'Story' Classic, 1.6 in Arcade.
STARTING_ARMOUR_ITEM_NAME = "Progressive Starting Armour"
STARTING_ARMOUR_COPIES = 4                   # 25%, 50%, 75%, 100%
PLAYER_STATE_POINTER = 0x80611D90
PLAYER_LIFE_OFFSET = 0x24          # 1 while alive, 8 once dead (until the respawn or restart)
PLAYER_ALIVE, PLAYER_DEAD = 1, 8
PLAYER_ARMOUR_OFFSET = 0x78
PLAYER_FULL_BAR_OFFSET = 0x7C      # what a full armour bar is in this mode
# The game's overall state: 7 while playing, 12 while a level is loading (a mission start, or a
# restart from a checkpoint or the pause menu), 8 once the level is over.
GAME_STATE = 0x80611934
GAME_STATE_PLAYING, GAME_STATE_LOADING = 7, 12
# Where starting armour applies: Story, Arcade League, and these two Challenge groups.
STARTING_ARMOUR_CHALLENGE_GROUPS = ("Behead The Undead", "TimeSplitters 'Story' Classic")
# ---- Easier trophy requirements ----
# Each mission record points (at +0x1C) at a list of rules, 5 words each, the last word being the
# number a trophy needs. The game reads them
# when the mission loads. Per option: (address, normal value, easier value), in seconds or points.
EASIER_TROPHIES: dict[str, tuple[tuple[int, int, int], ...]] = {
    # Astro Jocks: finish in this time or less. Silver, Gold, Platinum.
    "easier_astro_jocks": ((0x80462B1C, 150, 180), (0x80462B30, 135, 165), (0x80462B44, 120, 150)),
    # Rumble In The Jungle: finish in this time or less. Silver and Gold keep their normal times.
    "easier_rumble_in_the_jungle": ((0x80462394, 240, 240), (0x804623A8, 210, 210), (0x804623BC, 170, 195)),
    # Cut-Out Shoot-Out: Platinum scores for Hart Attack, Come Hell Or High Water, Balls Of Steel.
    "easier_cut_out_shoot_out": ((0x8045FBEC, 1800, 1775), (0x8045FA70, 1800, 1700), (0x8045FD68, 1250, 1200)),
    # Electro Chimp Discomatic: last this long or more. Bronze, Silver, Gold, Platinum.
    "quicker_electro_chimp_discomatic": ((0x80460FB0, 180, 60), (0x80460FC4, 240, 120),
                                         (0x80460FD8, 270, 180), (0x80460FEC, 360, 240)),
}
EASIER_TROPHY_NAMES = {
    "easier_astro_jocks": "Astro Jocks",
    "easier_rumble_in_the_jungle": "Rumble In The Jungle",
    "easier_cut_out_shoot_out": "Cut-Out Shoot-Out",
    "quicker_electro_chimp_discomatic": "Electro Chimp Discomatic",
}

# ---- Streamer Mode ----
# The game has a list of 201 music tracks at 0x80488D58: one address per track, pointing at the
# track's file name. The Disco map and the credits both play track 185, a licensed song. Streamer
# Mode points that entry at another track's file name, so that track plays in its place.
MUSIC_TABLE = 0x80488D58
MUSIC_DISCO_TRACK = 185
MUSIC_DISCO_ENTRY = MUSIC_TABLE + 4 * MUSIC_DISCO_TRACK
MUSIC_DISCO_NAME = 0x80488B8C          # "music/ts3_disco44fx.ogg"
MUSIC_REPLACEMENT_NAME = 0x80488C84    # "music/ts3_like_a_monkey32fx.ogg" (track 195)

# ---- Death Link ----
# The game fails a mission by setting this bit in the setup flags and calling its "end the level"
# routine. Every failure goes through it: dying in Story, a failed objective, a failed Challenge.
SETUP_FAILED_FLAG = 0x10000
# To fail the mission from outside, the game's own once-a-frame routine (0x8003286C) is used: it
# picks what to do from a table of addresses, one per game state. The entry for "playing" is
# pointed at a few new instructions that fail the mission when DEATH_TRIGGER is not zero and
# otherwise carry on as normal. Only data the game re-reads every frame is changed, so it works
# no matter how long the game has been running.
STATE_TABLE_PLAYING = 0x803F37AC + 4 * 7     # table entry for game state 7
STATE_PLAYING_HANDLER = 0x8003305C           # what that entry normally holds
STATE_HANDLER_EXIT = 0x80033374
END_LEVEL_ROUTINE = 0x80030160
DEATH_TRIGGER = 0x80002EFC
DEATH_CAVE = 0x80002F00


KILL_CHARACTER_ROUTINE = 0x8008EA74         # the game's "this character dies" (e.g. out of oxygen)
PLAYER_DEAD_FLAG = 0x8                      # bit in the player state's +0x24 word


def _build_death_cave() -> tuple[int, ...]:
    """When the trigger is set: kill player 1 through the game's own routine (so the game fails the
    mission, or respawns you in Arcade League, exactly as for any death), then normal play."""
    def branch(index: int, target: int, link: int = 0) -> int:
        return 0x48000000 | ((target - (DEATH_CAVE + 4 * index)) & 0x03FFFFFC) | link

    def beq(index: int, target_index: int) -> int:
        return 0x41820000 | ((4 * (target_index - index)) & 0xFFFC)

    def bne(index: int, target_index: int) -> int:
        return 0x40820000 | ((4 * (target_index - index)) & 0xFFFC)

    low = DEATH_TRIGGER & 0xFFFF
    normal = 17
    return (
        0x3D800000 | (DEATH_TRIGGER >> 16),             # 0  lis r12, 0x8000
        0x800C0000 | low,                               # 1  lwz r0, trigger(r12)
        0x2C000000,                                     # 2  cmpwi r0, 0
        beq(3, normal),                                 # 3  beq normal
        0x38000000,                                     # 4  li r0, 0
        0x900C0000 | low,                               # 5  stw r0, trigger(r12)
        0x3C600000 | ((PLAYER_STATE_POINTER + 0x8000) >> 16),   # 6  lis r3, state@ha
        0x80630000 | (PLAYER_STATE_POINTER & 0xFFFF),   # 7  lwz r3, state@l(r3)
        0x28030000,                                     # 8  cmplwi r3, 0
        beq(9, normal),                                 # 9  beq normal
        0x80030000 | PLAYER_LIFE_OFFSET,                # 10 lwz r0, 0x24(r3)
        0x70000000 | PLAYER_DEAD_FLAG,                  # 11 andi. r0, r0, 8
        bne(12, normal),                                # 12 bne normal         (already dead)
        0x80630000,                                     # 13 lwz r3, 0(r3)      (the character)
        0x28030000,                                     # 14 cmplwi r3, 0
        beq(15, normal),                                # 15 beq normal
        branch(16, KILL_CHARACTER_ROUTINE, 1),          # 16 bl kill it
        branch(17, STATE_PLAYING_HANDLER),              # 17 normal: b the game's own handler
    )


DEATH_CAVE_CODE = _build_death_cave()

# ---- In-game announcements ----
# Every on-screen message goes through 0x80105D5C(player, style, text, delay): style 2 is the
# line at the bottom of the screen (item messages), style 3 the big text in the middle. The
# client puts the text at MESSAGE_TEXT and the style at MESSAGE_STYLE; a few instructions run from
# the same once-a-frame table entry as Death Link (before it) pass them to the game and clear the
# style word. Confirmed in game in Story, Arcade League and Challenges.
# The game shows one line at a time: a new one replaces the one fading out. So after passing a
# message on, the code waits MESSAGE_GAP frames before taking the next. It only counts (and takes
# messages) on normal play frames: the game's own handler (0x8003305C) checks two flag bits in the
# word at GAME_MODE_FLAGS first, and runs normal play only when neither is set.
SHOW_MESSAGE_ROUTINE = 0x80105D5C
MESSAGE_CAVE = 0x80002D80                    # up to 0x80002E00, where the score patches start
OLD_MESSAGE_CAVE = 0x80002F40                # where 1.2.0 test builds put it
MESSAGE_STYLE = 0x80002F80                   # 0 = nothing waiting
MESSAGE_DELAY = 0x80002F84                   # float seconds before it shows: always 0
MESSAGE_COOLDOWN = 0x80002F88                # frames left before the next message may be taken
MESSAGE_GAP = 30                             # half a second: the client also waits (below)
# The game's message queue for player 1: 16 entries of 0x16C bytes. Each holds the style (+0), the
# text (+4), a timer in seconds (+0x144, starting at minus the delay and counting up while the game
# runs) and the style's timings (+0x148, +0x150: for the bottom line 1.5 and 2.5, so it is on screen
# for about 4 seconds). The client only passes the next message on once no message of the same
# style is still on screen, so a new line never cuts the last one short.
MESSAGE_QUEUE = 0x80578680 + 0x38
MESSAGE_QUEUE_ENTRIES = 16
MESSAGE_ENTRY_SIZE = 0x16C
MESSAGE_ENTRY_TIMER, MESSAGE_ENTRY_STAGE_1, MESSAGE_ENTRY_STAGE_2 = 0x144, 0x148, 0x150
MESSAGE_SPARE_SECONDS = 0.25
GAME_MODE_FLAGS = 0x805015C0
MESSAGE_TEXT = 0x80002F90                    # up to 0x80003000
MESSAGE_TEXT_MAX = 0x80003000 - MESSAGE_TEXT - 1
MESSAGE_STYLE_LINE, MESSAGE_STYLE_BIG = 2, 3


def _build_message_cave() -> tuple[int, ...]:
    def branch(index: int, target: int, link: int = 0) -> int:
        return 0x48000000 | ((target - (MESSAGE_CAVE + 4 * index)) & 0x03FFFFFC) | link

    def cond(index: int, bo: int, bi: int, target_index: int) -> int:
        return (16 << 26) | (bo << 21) | (bi << 16) | ((4 * (target_index - index)) & 0xFFFC)

    low = lambda address: address & 0xFFFF
    out = 22
    code = (
        0x3D808000,                                    # 0  lis r12, 0x8000
        0x3C600000 | (GAME_MODE_FLAGS >> 16),          # 1  lis r3, flags@ha
        0x80630000 | low(GAME_MODE_FLAGS),             # 2  lwz r3, flags@l(r3)
        0x74636000,                                    # 3  andis. r3, r3, 0x6000
        cond(4, 4, 2, out),                            # 4  bne out             (not normal play)
        0x808C0000 | low(MESSAGE_COOLDOWN),            # 5  lwz r4, cooldown(r12)
        0x3484FFFF,                                    # 6  addic. r4, r4, -1
        cond(7, 12, 0, 10),                            # 7  blt take            (cooldown was 0)
        0x908C0000 | low(MESSAGE_COOLDOWN),            # 8  stw r4, cooldown(r12)
        branch(9, MESSAGE_CAVE + 4 * out),             # 9  b out
        0x80AC0000 | low(MESSAGE_STYLE),               # 10 take: lwz r5, style(r12)
        0x2C050000,                                    # 11 cmpwi r5, 0
        cond(12, 12, 2, out),                          # 12 beq out             (nothing waiting)
        0x38000000,                                    # 13 li r0, 0
        0x900C0000 | low(MESSAGE_STYLE),               # 14 stw r0, style(r12)
        0x38000000 | MESSAGE_GAP,                      # 15 li r0, gap
        0x900C0000 | low(MESSAGE_COOLDOWN),            # 16 stw r0, cooldown(r12)
        0x7CA42B78,                                    # 17 mr r4, r5
        0xC02C0000 | low(MESSAGE_DELAY),               # 18 lfs f1, delay(r12)
        0x38AC0000 | low(MESSAGE_TEXT),                # 19 addi r5, r12, text
        0x38600000,                                    # 20 li r3, 0 (player 1)
        branch(21, SHOW_MESSAGE_ROUTINE, 1),           # 21 bl show the message
        branch(22, DEATH_CAVE),                        # 22 out: b Death Link's check (then normal play)
    )
    assert MESSAGE_CAVE + 4 * len(code) <= 0x80002E00
    return code


MESSAGE_CAVE_CODE = _build_message_cave()

# ---- Award screen ("New Feature Unlocked") ----
# After a mission the game lists what became available: 0x802D9F68 calls eight steps in turn
# (arcade levels, bot sets, characters, challenge sets, two empty ones, cheats, weapons). Each takes
# the list length so far in r3, adds entries and returns how many it added, so their order can be
# changed freely. The list holds 10 entries: heading text IDs at 0x805CE7BC and name text IDs 0x28
# after, shown 3 to a page.
# The client calls the game's steps in the order characters, weapons, cheats, arcade levels, bot
# sets, challenge sets, and makes the last step AWARD_CAVE. That moves the game's entries down,
# puts the client's first entries (story levels, missions, challenges) at the top, and adds the
# client's other entries at the end. (Adding entries from the FIRST step did not show in game.)
# Every line is a text ID: IDs from 3372 up are looked up at (text table) + 4 * id - 0x34B0 with no
# upper limit, so an ID can be chosen that makes the game read a text pointer kept in
# AWARD_POINTERS. The game's own text is never touched.
# AWARD_SHOWN is set whenever the game builds the list (that is, after every mission).
AWARD_LIST = 0x805CE7BC
AWARD_TEXT_TABLE = 0x806115A8              # r13 - 0x6398: the text table for IDs 3372 and up
AWARD_CAVE = 0x80002800                    # code, up to 0x80002900
AWARD_FRONT_COUNT = 0x80002900             # the first FRONT_COUNT entries go at the top
AWARD_COUNT = 0x80002904
AWARD_SHOWN = 0x80002908
AWARD_ENTRIES = 0x80002910                 # 10 x (heading text ID, name text ID)
AWARD_POINTERS = 0x80002960                # 10 x (heading text pointer, name text pointer)
AWARD_HEADING_TEXT = 0x800029C0            # 10 x 32 bytes
AWARD_NAME_TEXT = 0x80002B00               # 10 x 64 bytes
AWARD_END = AWARD_NAME_TEXT + 10 * 64      # 0x80002D80 (the score patches start at 0x80002E00)
AWARD_MAX = 10
AWARD_HEADING_MAX, AWARD_NAME_MAX = 31, 63

_AWARD_ARCADE_LEVELS, _AWARD_BOT_SETS, _AWARD_CHARACTERS = 0x802D9B30, 0x802D9BE0, 0x802D9C90
_AWARD_CHALLENGE_SETS, _AWARD_CHEATS, _AWARD_WEAPONS = 0x802D9D50, 0x802D9E08, 0x802D9EB8
_AWARD_EMPTY = 0x802D9DF8
_AWARD_CALL_SITES = (0x802D9F7C, 0x802D9F84, 0x802D9F90, 0x802D9F9C,
                     0x802D9FA8, 0x802D9FB4, 0x802D9FC0, 0x802D9FCC)
_AWARD_ORIGINAL_ORDER = (_AWARD_ARCADE_LEVELS, _AWARD_BOT_SETS, _AWARD_CHARACTERS, _AWARD_CHALLENGE_SETS,
                         _AWARD_EMPTY, 0x802D9E00, _AWARD_CHEATS, _AWARD_WEAPONS)
_AWARD_NEW_ORDER = (_AWARD_CHARACTERS, _AWARD_WEAPONS, _AWARD_CHEATS, _AWARD_ARCADE_LEVELS,
                    _AWARD_BOT_SETS, _AWARD_CHALLENGE_SETS, _AWARD_EMPTY, AWARD_CAVE)

AWARD_STORY = "NEW STORY LEVEL AVAILABLE!"
AWARD_MISSION = "NEW MISSION AVAILABLE!"
AWARD_CHALLENGE = "NEW CHALLENGE AVAILABLE!"
AWARD_ITEM = "ARCHIPELAGO ITEM FOUND!"
AWARD_BUFF = "{stat} BUFF FOUND!"               # RESERVE AMMO / CLIP SIZE / ... (upper case)
AWARD_SCORE = "SCORE MULTIPLIER FOUND!"
AWARD_RESISTANCE = "DAMAGE RESISTANCE FOUND!"
AWARD_OTHER_PLAYER = "{player}'S ITEM!"


def _branch(source: int, target: int, link: bool) -> int:
    return 0x48000000 | ((target - source) & 0x03FFFFFC) | int(link)


# (call site, the game's word, the client's word)
AWARD_HOOKS: tuple[tuple[int, int, int], ...] = tuple(
    (site, _branch(site, old, True), _branch(site, new, True))
    for site, old, new in zip(_AWARD_CALL_SITES, _AWARD_ORIGINAL_ORDER, _AWARD_NEW_ORDER))


def _build_award_cave() -> tuple[int, ...]:
    """r3 = the game's list length; returns how many entries were added (front and back)."""
    def d(op, rt, ra, imm): return (op << 26) | (rt << 21) | (ra << 16) | (imm & 0xFFFF)
    def x(rt, ra, rb, xo): return (31 << 26) | (rt << 21) | (ra << 16) | (rb << 11) | (xo << 1)
    def slwi(ra, rs, n): return (21 << 26) | (rs << 21) | (ra << 16) | (n << 11) | (0 << 6) | ((31 - n) << 1)
    def cmpwi(ra, imm): return d(11, 0, ra, imm)
    def cmpw(ra, rb): return x(0, ra, rb, 0)
    low = lambda address: address - 0x80000000
    labels: dict[str, int] = {}
    code: list = []
    def label(name): labels[name] = len(code)
    def bc(kind, name): code.append((kind, name))          # resolved below
    code += [d(15, 12, 0, 0x8000),                       # lis r12, 0x8000
             d(36, 12, 12, low(AWARD_SHOWN)),            # stw r12, SHOWN(r12)
             d(32, 5, 12, low(AWARD_FRONT_COUNT)),       # lwz r5, FRONT_COUNT(r12)   F
             d(32, 4, 12, low(AWARD_COUNT)),             # lwz r4, COUNT(r12)         all entries
             d(15, 6, 0, 0x805D),                        # lis r6, 0x805D
             d(14, 6, 6, AWARD_LIST - 0x805D0000),       # addi r6, r6, list
             x(3, 8, 3, 444),                            # mr r8, r3                  game's length
             d(14, 7, 3, -1)]                            # addi r7, r3, -1            i = last entry
    label("shift")                                       # move the game's entries down by F
    code.append(cmpwi(7, 0)); bc("blt", "front")
    code += [x(10, 7, 5, 266),                           # add r10, r7, r5
             cmpwi(10, AWARD_MAX)]
    bc("bge", "next")
    code += [slwi(11, 7, 2), slwi(10, 10, 2),
             x(0, 6, 11, 23), x(0, 6, 10, 151),          # lwzx r0,r6,r11 / stwx r0,r6,r10
             d(14, 11, 11, 0x28), d(14, 10, 10, 0x28),
             x(0, 6, 11, 23), x(0, 6, 10, 151)]
    label("next")
    code.append(d(14, 7, 7, -1)); bc("b", "shift")
    label("front")                                       # the client's first F entries at the top
    code += [d(14, 7, 0, 0), d(14, 9, 12, low(AWARD_ENTRIES))]
    label("front_loop")
    code.append(cmpw(7, 5)); bc("bge", "front_done")
    code += [slwi(10, 7, 2), d(32, 0, 9, 0), x(0, 6, 10, 151), d(14, 10, 10, 0x28),
             d(32, 0, 9, 4), x(0, 6, 10, 151), d(14, 9, 9, 8), d(14, 7, 7, 1)]
    bc("b", "front_loop")
    label("front_done")
    code += [x(3, 3, 5, 266), cmpwi(3, AWARD_MAX)]       # length = min(length + F, 10)
    bc("ble", "back")
    code.append(d(14, 3, 0, AWARD_MAX))
    label("back")                                        # the client's other entries at the end
    code.append(cmpw(7, 4)); bc("bge", "done")
    code.append(cmpwi(3, AWARD_MAX)); bc("bge", "done")
    code += [slwi(10, 3, 2), d(32, 0, 9, 0), x(0, 6, 10, 151), d(14, 10, 10, 0x28),
             d(32, 0, 9, 4), x(0, 6, 10, 151), d(14, 9, 9, 8), d(14, 7, 7, 1), d(14, 3, 3, 1)]
    bc("b", "back")
    label("done")
    code += [x(3, 8, 3, 40),                             # subf r3, r8, r3: entries added
             0x4E800020]                                 # blr
    conditions = {"blt": (12, 0), "bge": (4, 0), "ble": (4, 1)}
    words = []
    for k, item in enumerate(code):
        if isinstance(item, tuple):
            kind, name = item
            offset = 4 * (labels[name] - k)
            if kind == "b":
                item = 0x48000000 | (offset & 0x03FFFFFC)
            else:
                bo, bi = conditions[kind]
                item = (16 << 26) | (bo << 21) | (bi << 16) | (offset & 0xFFFC)
        words.append(item)
    assert AWARD_CAVE + 4 * len(words) <= AWARD_FRONT_COUNT
    return tuple(words)


AWARD_CAVE_CODE = _build_award_cave()


def award_text_id(table: int, pointer_address: int) -> int:
    """A text ID that the game's text lookup turns into the pointer stored at pointer_address."""
    return ((pointer_address - table + 0x34B0) & 0xFFFFFFFF) >> 2
assert MESSAGE_CAVE + 4 * len(MESSAGE_CAVE_CODE) <= MESSAGE_STYLE
DEATH_TRIGGER_POLLS = 8                      # polls to wait for the game to act on the trigger

STARTING_ARMOUR_SETTLE_POLLS = 4             # polls (0.25 s each) to wait after a new life begins

# ---- Behead The Undead score multiplier ----
# The points for a kill in the three Behead The Undead challenges are numbers built into the
# game's code (found with Ralf's "Points Per Kill Modifier" code and confirmed in game):
#     Brain Drain          zombie 75 (0x80222AC0), ghost 50 (0x8022297C, 0x80222990, 0x802229A0)
#     Rare Or Well Done?   cow 50 (0x80222AEC)
#     Boxing Clever        100 or 75 by enemy type (0x80222964, 0x8022296C), then its combo
# Dolphin doesn't notice code that changes after it has run, so the client can't just rewrite
# those numbers when a multiplier arrives. Instead, once at startup, each of those instructions
# is replaced by a jump to a few instructions that read the number from a small table, and the
# client changes the table (plain data) whenever it likes.
# The table and the new instructions live at 0x80002E00, in the low memory the game leaves
# empty. Dolphin's own Gecko cheat handler uses that area when cheats are enabled, so the client
# only installs this when the area is empty.
SCORE_MULTIPLIER_ITEM_NAME = "Progressive Behead The Undead Score Multiplier"
SCORE_MULTIPLIER_COPIES = 3                  # x2, x3, x4
SCORE_TABLE = 0x80002E00
SCORE_BASE_POINTS = (50, 75, 50, 100, 75)    # ghost, zombie, cow, Boxing Clever high, Boxing Clever low
SCORE_CAVES = 0x80002E10
# (address, original instruction, table entry, kind, where to go back to)
#   kind "li": load the number into the register the original used; "add": r0 = that register +
#   number; "return": load into r3 and return (the original was followed by blr); "multiply":
#   r3 = r0 x number and return (the original was "mr r3, r0" followed by blr).
_SCORE_SITES = (
    (0x8022297C, 0x38800032, 0, ("li", 4)),
    (0x80222990, 0x38030032, 0, ("add", 3)),
    (0x802229A0, 0x38030032, 0, ("add", 3)),
    (0x80222AC0, 0x3BC0004B, 1, ("li", 30)),
    (0x80222AEC, 0x3BC00032, 2, ("li", 30)),
    (0x80222964, 0x38600064, 3, ("return", 3)),
    (0x8022296C, 0x3860004B, 4, ("return", 3)),
)


def _branch(source: int, target: int) -> int:
    return 0x48000000 | ((target - source) & 0x03FFFFFC)


def _build_score_patch(sites, table_address: int, caves: int):
    hooks, code = [], []
    for address, original, entry, (kind, register) in sites:
        cave = caves + 4 * len(code)
        offset = (table_address & 0xFFFF) + 2 * entry
        code.append(0x3D800000 | (table_address >> 16))                  # lis r12, 0x8000
        if kind == "add":
            code.append(0xA18C0000 | offset)                             # lhz r12, entry(r12)
            code.append(0x7C006214 | (register << 16))                   # add r0, rN, r12
        elif kind == "multiply":
            code.append(0xA18C0000 | offset)                             # lhz r12, entry(r12)
            code.append(0x7C6061D6)                                      # mullw r3, r0, r12
        else:
            code.append(0xA00C0000 | (register << 21) | offset)          # lhz rN, entry(r12)
        if kind in ("return", "multiply"):
            code.append(0x4E800020)                                      # blr
        else:
            code.append(_branch(caves + 4 * len(code), address + 4))
        hooks.append((address, original, _branch(address, cave)))
    return tuple(hooks), tuple(code)


def _table_words(points: tuple[int, ...], multiplier: int) -> tuple[int, ...]:
    values = [p * multiplier for p in points] + [0] * (len(points) % 2)
    return tuple((values[k] << 16) | values[k + 1] for k in range(0, len(values), 2))


# SCORE_HOOKS: (address, original instruction, jump). SCORE_CAVE_CODE: the words at SCORE_CAVES.
SCORE_HOOKS, SCORE_CAVE_CODE = _build_score_patch(_SCORE_SITES, SCORE_TABLE, SCORE_CAVES)


def score_table_words(multiplier: int) -> tuple[int, ...]:
    """The table as 32-bit words (two 16-bit numbers each) for a multiplier of 1-4."""
    return _table_words(SCORE_BASE_POINTS, multiplier)


# ---- Miscellaneous Challenges score multiplier ----
# The same idea for Cortez Can't Jump!, TSUG and Plainly Off His Rocker, with its own table and
# code a little further on in the same low memory.
#   Plainly Off His Rocker: 100 per UFO and 25 per plane (the popup and the score, two places each).
#   TSUG: 25 per TimeSplitter (0x8022A260).
#   Cortez Can't Jump!: the routine at 0x80229B28 works out 5 to 100 points for a jump and ends
#   with "mr r3, r0; blr"; that result is multiplied.
MISC_MULTIPLIER_ITEM_NAME = "Progressive Miscellaneous Challenges Score Multiplier"
MISC_MULTIPLIER_COPIES = 3                   # x2, x3, x4
MISC_TABLE = 0x80002E80
MISC_BASE_POINTS = (100, 25, 25, 1)          # UFO, plane, TimeSplitter, Cortez Can't Jump! multiplier
MISC_CAVES = 0x80002E90
_MISC_SITES = (
    (0x80229788, 0x38800064, 0, ("li", 4)),
    (0x8022978C, 0x38050064, 0, ("add", 5)),
    (0x802297A4, 0x38800019, 1, ("li", 4)),
    (0x802297A8, 0x38050019, 1, ("add", 5)),
    (0x8022A260, 0x38030019, 2, ("add", 3)),
    (0x80229B8C, 0x7C030378, 3, ("multiply", 3)),
)
MISC_HOOKS, MISC_CAVE_CODE = _build_score_patch(_MISC_SITES, MISC_TABLE, MISC_CAVES)
assert MISC_CAVES + 4 * len(MISC_CAVE_CODE) <= 0x80002EFC      # must stop before the Death Link trigger


def misc_table_words(multiplier: int) -> tuple[int, ...]:
    return _table_words(MISC_BASE_POINTS, multiplier)


# ---- Milestones: a Bronze or better on every mission of a group, a league or all Challenges ----
LEAGUE_NAMES = {"AL": "Amateur League", "HL": "Honorary League", "EL": "Elite League"}
MILESTONE_TROPHY = 1    # Bronze
# Which option switches each milestone on.
MILESTONE_ARCADE_GROUPS, MILESTONE_CHALLENGE_GROUPS, MILESTONE_LEAGUES, MILESTONE_ALL_CHALLENGES = range(4)
# (location name, location ID, the missions it needs, kind)
MILESTONES: tuple[tuple[str, int, tuple[Mission, ...], int], ...] = (
    *(
        (f"{prefix} - {group} - Group Completed", BASE_ID + 300 + g,
         tuple(m for m in MISSIONS if m.group == group),
         MILESTONE_CHALLENGE_GROUPS if prefix == "Challenge" else MILESTONE_ARCADE_GROUPS)
        for g, (prefix, group, _missions) in enumerate(GROUPS)
    ),
    *(
        (f"{league} Completed", BASE_ID + 320 + k, tuple(m for m in MISSIONS if m.prefix == prefix),
         MILESTONE_LEAGUES)
        for k, (prefix, league) in enumerate(LEAGUE_NAMES.items())
    ),
    ("All Challenges Completed", BASE_ID + 323, tuple(m for m in MISSIONS if m.prefix == "Challenge"),
     MILESTONE_ALL_CHALLENGES),
)

# ---- Names and IDs shared by the world and the client ----
FILLER_ITEM_NAME = "Nothing"
VICTORY_ITEM_NAME = "Victory"
# Goal events (they have no ID: the client reports the goal itself).
STORY_GOAL_LOCATION_NAME = f"{STORY_LEVELS[FINAL_STORY_LEVEL]} Completed"
TROPHY_GOAL_LOCATION_NAME = "Trophy Hunt Completed"
GOAL_FUTURE_PERFECT, GOAL_ALL_TROPHIES = 0, 1          # GOAL_ALL_TROPHIES is the Trophy Hunt goal
# Trophy Hunt: which missions count.
HUNT_ARCADE, HUNT_CHALLENGES, HUNT_ALL = 0, 1, 2


def hunted_missions(setting: int) -> tuple["Mission", ...]:
    if setting == HUNT_ARCADE:
        return tuple(m for m in MISSIONS if m.prefix != "Challenge")
    if setting == HUNT_CHALLENGES:
        return tuple(m for m in MISSIONS if m.prefix == "Challenge")
    return MISSIONS


STORY_INDIVIDUAL, STORY_PROGRESSIVE = 0, 1


def location_name(mission: Mission, tier: int) -> str:
    """tier is 1 (Bronze) to 4 (Platinum)."""
    return f"{mission.item_name} ({TIERS[tier - 1]})"


def location_id(mission_index: int, tier: int) -> int:
    return BASE_ID + mission_index * len(TIERS) + (tier - 1)


# ---- Archipelago Shop: locations, items and points (memory and code are at the end) ----
SHOP_ROWS = 15                                   # rows the shop shows at once
SHOP_SIZES = (15, 30, 45, 60, 75)
SHOP_MAX = SHOP_SIZES[-1]
SHOP_RESTOCK_ITEM_NAME = "Progressive Shop Restock"
TROPHY_POINTS = (10, 20, 30, 40)                 # per grade, Bronze to Platinum
STORY_POINTS = (15, 35, 50)                      # per difficulty, Easy to Hard
KILL_POINTS = 1
# Trophy filler items (only with the shop): points only. (grade, points, weight when picking one)
TROPHY_FILLERS = (("Bronze", 10, 4), ("Silver", 20, 3), ("Gold", 30, 2), ("Platinum", 40, 1))
TROPHY_FILLER_COPIES = 20                        # copies mixed in with the weapon buffs
# Price ranges by what the item is (points).
SHOP_PRICES = {"progression": (15, 200), "useful": (5, 75), "filler": (1, 15)}
STORY_MIN_PRICE = 85                             # a story level never costs less
SHOP_HINTS_NONE, SHOP_HINTS_ALL, SHOP_HINTS_PROGRESSION = 0, 1, 2


def shop_location_name(index: int) -> str:
    return f"Archipelago Shop Item {index + 1}"


def shop_location_id(index: int) -> int:
    return BASE_ID + 1200 + index


# TimeSplitters 2's story level items, so they get the story price too.
TS2_GAME_NAME = "TimeSplitters 2"
TS2_STORY_ITEM_NAMES = ("1990 Siberia", "1932 Chicago", "1895 Notre Dame", "2280 Return to Planet X",
                        "2019 NeoTokyo", "1853 Wild West", "1972 Atom Smasher", "1920 Aztec Ruins",
                        "2315 Robot Factory", "2401 Space Station", "Progressive Story Level")
_MISSION_PREFIXES = ("AL - ", "HL - ", "EL - ", "Challenge - ")


def short_item_name(game: str, name: str) -> str:
    """A TimeSplitters item's name as the award screen and the shop show it: a mission by its own
    name ("AL - Beginners Series - Adios Amigos!" -> "Adios Amigos!"), a weapon buff from an older
    seed as "<weapon> <buff>" ("Weapon Buff - Pistols - +25% Reserve Ammo" -> "Pistols +25% Reserve
    Ammo", the name buffs have now) and a TimeSplitters 2 cartridge without "Temporal Uplink - ".
    Other games' items are unchanged."""
    if game not in (GAME_NAME, TS2_GAME_NAME):
        return name
    if name.startswith(_MISSION_PREFIXES) and name.count(" - ") >= 2:
        return name.split(" - ", 2)[2]
    if name.startswith("Weapon Buff - "):
        return name.removeprefix("Weapon Buff - ").replace(" - ", " ", 1)
    if game == TS2_GAME_NAME and name.startswith("Temporal Uplink - "):
        return name.removeprefix("Temporal Uplink - ")
    return name


def trophy_filler_item_name(grade: str) -> str:
    return f"{grade} Trophy"


TROPHY_FILLER_ITEM_NAMES: tuple[str, ...] = tuple(trophy_filler_item_name(t[0]) for t in TROPHY_FILLERS)
TROPHY_FILLER_POINTS = {trophy_filler_item_name(grade): points for grade, points, _w in TROPHY_FILLERS}


# ---- Charactersanity (Arcade League only) ----
# A "Kill X" location for each character that is an enemy in at least one Arcade League mission
# (casts recorded in the game with tools/tsfp_mission_cast.py; every mission's cast is fixed).
# Teammates don't count. (character list number, name, missions where it is an enemy)
CHARACTERSANITY: tuple[tuple[int, str, tuple[str, ...]], ...] = (
    (0, 'Cortez', ('Pirate Gold', 'Astro Jocks')),
    (7, 'Jo-Beth Casey', ('Bag Slag',)),
    (8, 'Amy Chen', ('Bag Slag',)),
    (10, 'R-110', ('Lip Up Fatty',)),
    (11, 'Victorian Crow', ('Zany Zeppelin',)),
    (16, 'Captain Fitzgerald', ('Toy Soldiers',)),
    (17, 'Nobby Peters', ('Rumble In The Jungle',)),
    (19, 'Tommy Jenkins', ('Toy Soldiers',)),
    (22, 'Comrade Papadov', ('Rockets 101',)),
    (23, 'Warrant Officer Cain', ('Zany Zeppelin',)),
    (26, 'The Jungle Queen', ('Pirate Gold',)),
    (29, 'Jim Smith', ('Zany Zeppelin',)),
    (30, 'Fergal Stack', ('Commuting Will Kill You', 'Zany Zeppelin')),
    (32, 'Booty Guard', ('Bag Slag',)),
    (33, 'Kitten Celeste', ('Bag Slag',)),
    (36, 'Henchman', ('Rockets 101',)),
    (38, 'Vlad the Installer', ('Commuting Will Kill You', 'Freak Unique')),
    (39, 'Leonid', ('Freak Unique',)),
    (40, 'Oleg', ('Freak Unique',)),
    (41, 'Dr. Peabody', ('Rockets 101', 'Commuting Will Kill You', 'Outbreak Hotel', 'Missile Bunker')),
    (42, 'Nurse Gulag', ('Commuting Will Kill You', 'Outbreak Hotel', 'Missile Bunker')),
    (43, 'The Deerhaunter', ('Big Game Hunt',)),
    (44, 'Carrion Carcass', ('I Like Dead People',)),
    (45, 'Headsprouter', ('Vamping In Venice', 'I Like Dead People')),
    (47, 'Clip Clamp', ('I Like Dead People',)),
    (49, 'Gideon Gout', ('I Like Dead People',)),
    (50, 'Daisy Dismay', ('I Like Dead People',)),
    (55, 'Gladstone', ('I Like Dead People', 'Zany Zeppelin')),
    (56, 'Blanche Deadwood', ('Vamping In Venice',)),
    (57, 'Gaston Boucher', ('Ninja Garden',)),
    (58, 'Dr. Lancet', ('Rockets 101', 'Outbreak Hotel', 'Missile Bunker')),
    (60, 'Nurse Tourniquet', ('Outbreak Hotel',)),
    (61, 'Nurse Sputum', ('I Like Dead People',)),
    (65, 'Brother Bartholomew', ('Divine Immolation', 'Outbreak Hotel', 'Missile Bunker')),
    (66, 'Sister Faith', ('Divine Immolation', 'Outbreak Hotel', 'Missile Bunker')),
    (67, 'Envirosuit', ('Missile Bunker', 'Astro Jocks')),
    (68, 'Neophyte Lucian', ('Commuting Will Kill You', 'Astro Jocks')),
    (69, 'Neophyte Constance', ('Commuting Will Kill You',)),
    (70, 'Security', ('Missile Bunker', 'Astro Jocks')),
    (72, 'Inceptor', ('Astro Jocks',)),
    (76, 'SecuriDroid XP', ('Old Blaggers',)),
    (77, 'The General', ('Astro Jocks',)),
    (78, 'Private Hicks', ('Toy Soldiers', 'Rumble In The Jungle', 'Astro Jocks')),
    (79, 'Private Jones', ('Toy Soldiers', 'Rumble In The Jungle')),
    (81, 'Mordecai Jones', ('Astro Jocks',)),
    (84, 'Prison Officer', ('Lip Up Fatty',)),
    (85, 'Lt. Black', ('Rumble In The Jungle',)),
    (86, 'INSETICK SD/12', ('Lip Up Fatty', 'Zone Control')),
    (87, 'INSETICK SK/10', ('Lip Up Fatty', 'Zone Control')),
    (88, 'PROMETHEUS SD/7', ('Lip Up Fatty',)),
    (89, 'PROMETHEUS SD/8', ('Lip Up Fatty',)),
    (90, 'GOLIATH SD/9', ('Lip Up Fatty',)),
    (94, 'Monkey', ('Rockets 101', 'Pirate Gold', 'Zany Zeppelin')),
    (95, 'Cyborg Chimp', ('Virtual Brutality',)),
    (96, 'Brains', ('Screw Loose',)),
    (97, 'Ninja Monkey', ('Ninja Garden',)),
    (98, 'Renzo', ('Toy Soldiers', 'Rumble In The Jungle', 'Zany Zeppelin')),
    (99, 'Goddard', ('Toy Soldiers', 'Rumble In The Jungle')),
    (100, 'Schmidt', ('Rumble In The Jungle',)),
    (101, 'Jacque De La Morte', ('Rockets 101', 'Zany Zeppelin')),
    (103, 'Mr. Underwood', ('Rockets 101', 'Zany Zeppelin')),
    (104, 'Sewer Zombie', ('Vamping In Venice',)),
    (105, 'Undead Priest', ('Divine Immolation',)),
    (106, 'Crypt Zombie', ('Vamping In Venice',)),
    (107, 'Maiden', ('Bag Slag',)),
    (108, 'Changeling', ('Vamping In Venice',)),
    (110, 'Jared Slim', ('Toy Soldiers', 'The Dead, The Bad And The Silly')),
    (111, 'Venus', ('The Dead, The Bad And The Silly',)),
    (112, 'Chastity', ('Commuting Will Kill You',)),
    (113, 'Ghost', ('Commuting Will Kill You',)),
    (115, 'Riot Officer', ('Toy Soldiers',)),
    (116, 'Mischief', ('Freak Unique',)),
    (117, 'Mr. Giggles', ('Freak Unique',)),
    (119, 'Stumpy', ('Freak Unique',)),
    (121, 'Kypriss', ('Divine Immolation',)),
    (122, 'Stone Golem', ('Pirate Gold',)),
    (123, 'Aztec Warrior', ('Pirate Gold',)),
    (124, 'High Priest', ('Divine Immolation', 'Pirate Gold')),
    (125, 'Dinosaur', ('Divine Immolation', 'Pirate Gold')),
    (126, 'Braces', ('Zany Zeppelin',)),
    (127, 'Handyman', ('Sock It To Them',)),
    (128, 'Candi Skyler', ('Bag Slag',)),
    (130, 'Calamari', ('Ninja Garden',)),
    (131, 'Corporal Hart', ('Rumble In The Jungle',)),
    (133, 'Snowman', ('Dam Cold Out Here!',)),
    (137, 'Duckman Drake', ('Ninja Garden',)),
    (138, 'Koozer Mox', ('A Pox Of Mox',)),
    (139, 'Teeth Mummy', ('Pirate Gold',)),
    (145, 'The Shoal', ('Oh Shoal-O-Mio',)),
    (148, 'Lt. Christine Malone', ('Front Loaded',)),
    (149, 'Eli Scrubs', ('The Dead, The Bad And The Silly',)),
)


def kill_location_name(name: str) -> str:
    return f"Kill {name}"


def kill_location_id(entry: int) -> int:
    return BASE_ID + 1300 + entry


# Kills are read from the match statistics: player 1's numbers have one 0x18-byte entry per
# player from +0x6FC, starting with how many times player 1 killed that player (float). Player k's
# character state is k states (0xEA0 bytes each) after player 1's, with +0x08 = k. Its name is the
# pointer at +0x70 into the game's main text (based at KILL_TEXT_BASE); the offset there names
# the character list entry (PROMETHEUS SD/8's name is a separate text, 0x46C4). Its team is +0x84.
MATCH_STATS_SIZE = 0x90C
MATCH_KILLS_OF = 0x6FC
MATCH_KILLS_OF_STRIDE = 0x18
MATCH_PLAYER_COUNT = 16
STATE_STRIDE = 0xEA0
STATE_PLAYER_NUMBER = 0x08
STATE_NAME = 0x70
STATE_TEAM = 0x84
KILL_TEXT_BASE = 0xA026B000
NAME_OFFSET_ENTRIES: dict[int, int] = {
    0x418A: 0,
    0x4227: 1,
    0x4346: 2,
    0x48D9: 3,
    0x4191: 4,
    0x41E4: 5,
    0x4237: 6,
    0x4147: 7,
    0x43A8: 8,
    0x4351: 9,
    0x42A7: 10,
    0x42EE: 11,
    0x42FD: 12,
    0x4172: 13,
    0x417D: 14,
    0x48D4: 15,
    0x489C: 16,
    0x4880: 17,
    0x488D: 18,
    0x4872: 19,
    0x41C9: 20,
    0x41AD: 21,
    0x41B9: 22,
    0x42AD: 23,
    0x42C2: 24,
    0x45E1: 25,
    0x40B1: 26,
    0x42D8: 27,
    0x48EE: 28,
    0x48F9: 29,
    0x4659: 30,
    0x4205: 31,
    0x4563: 32,
    0x41D5: 33,
    0x41FA: 34,
    0x4317: 35,
    0x41F1: 36,
    0x4308: 37,
    0x44FA: 38,
    0x450D: 39,
    0x4514: 40,
    0x4525: 41,
    0x4519: 42,
    0x43F8: 43,
    0x428B: 44,
    0x4339: 45,
    0x4155: 46,
    0x44AE: 47,
    0x4328: 48,
    0x445E: 49,
    0x446A: 50,
    0x445A: 51,
    0x4412: 52,
    0x4420: 53,
    0x4483: 54,
    0x4408: 55,
    0x443F: 56,
    0x4256: 57,
    0x43ED: 58,
    0x4477: 59,
    0x48B6: 60,
    0x48C7: 61,
    0x427D: 62,
    0x48AF: 63,
    0x4330: 64,
    0x462C: 65,
    0x4614: 66,
    0x4640: 67,
    0x4377: 68,
    0x4364: 69,
    0x4583: 70,
    0x4606: 71,
    0x4387: 72,
    0x4621: 73,
    0x4265: 74,
    0x4912: 75,
    0x458C: 76,
    0x493A: 77,
    0x426F: 78,
    0x4946: 79,
    0x43B1: 80,
    0x43C0: 81,
    0x43CF: 82,
    0x429B: 83,
    0x4430: 84,
    0x4450: 85,
    0x4247: 86,
    0x4903: 87,
    0x43DC: 88,
    0x46C4: 89,
    0x4390: 90,
    0x439D: 91,
    0x464B: 92,
    0x459B: 93,
    0x40D6: 94,
    0x40C9: 95,
    0x40C2: 96,
    0x46D5: 97,
    0x46F0: 98,
    0x46FE: 99,
    0x46F6: 100,
    0x473A: 101,
    0x40E4: 102,
    0x421A: 103,
    0x474D: 104,
    0x412E: 105,
    0x475A: 106,
    0x4767: 107,
    0x492F: 108,
    0x4921: 109,
    0x476E: 110,
    0x4779: 111,
    0x477F: 112,
    0x4788: 113,
    0x413C: 114,
    0x4865: 115,
    0x478E: 116,
    0x4797: 117,
    0x47A2: 118,
    0x47AD: 119,
    0x47B4: 120,
    0x47B9: 121,
    0x47C1: 122,
    0x47CD: 123,
    0x47DB: 124,
    0x47E7: 125,
    0x40DD: 126,
    0x47F0: 127,
    0x420D: 128,
    0x4163: 129,
    0x4804: 130,
    0x4815: 131,
    0x4823: 132,
    0x480D: 133,
    0x4831: 134,
    0x483A: 135,
    0x4847: 136,
    0x4857: 137,
    0x47F9: 138,
    0x4706: 139,
    0x4727: 140,
    0x4127: 141,
    0x46E2: 142,
    0x4954: 143,
    0x495A: 144,
    0x496C: 145,
    0x4976: 146,
    0x497B: 147,
    0x4712: 148,
    0x4985: 149,
}


LOCATION_NAME_TO_ID: dict[str, int] = {
    **{
        location_name(mission, tier): location_id(mission.index, tier)
        for mission in MISSIONS
        for tier in range(1, len(TIERS) + 1)
    },
    **{
        story_location_name(level, d): story_location_id(level, d)
        for level in range(len(STORY_LEVELS))
        for d in range(len(STORY_DIFFICULTIES))
    },
    **{
        objective_location_name(level, name): objective_location_id(level, slot)
        for level, objectives in STORY_OBJECTIVES.items()
        for slot, name, _hidden in objectives
    },
    **{name: location_id for name, location_id, _missions, _kind in MILESTONES},
    **{shop_location_name(k): shop_location_id(k) for k in range(SHOP_MAX)},
    **{kill_location_name(name): kill_location_id(entry) for entry, name, _missions in CHARACTERSANITY},
}

KILL_LOCATION_IDS: dict[int, int] = {entry: kill_location_id(entry) for entry, _name, _missions in CHARACTERSANITY}
_MISSION_NAMES = {m.name for m in MISSIONS if m.prefix in ("AL", "HL", "EL")}
assert all(set(missions) <= _MISSION_NAMES for _entry, _name, missions in CHARACTERSANITY)

# ---- Damage resistances ----
# Every hit on a character ends in 0x8008DCD4 (armour, then health: Story Mode) or 0x8008DDE8 (the
# character's own modifiers by damage type first: other modes), with the hit (0x5C bytes) in r3:
# +0x0 the character hit, +0x4 the attacker, +0x18 the damage type, +0x20 the damage (float).
# The client makes the first instruction of each jump to RESIST_CAVE, which multiplies the damage
# by RESIST_TABLE[type] when the character hit is player 1 (*(*(PLAYER_STATE_POINTER))), then does
# that instruction and jumps back. Dolphin keeps running code it has already compiled, so
# FLUSH_ROUTINE, run from the "playing" table entry before the message code, clears its copies of
# both (icbi) whenever the client sets RESIST_FLUSHED to 0.
# The damage types (54, table 0x80404590): mapped in game with tsfp_resistance_test.py (Nov 2026).
# Explosions do type 23 whatever caused them (rockets, grenades, mines, barrels); the projectile
# types are listed too in case one hits directly. Types that no player weapon uses but that share
# the game's impact handler with a group's types are in that group, for enemy-only weapons.
RESISTANCE_COPIES = 6
RESISTANCE_STEP = 0.10                       # 10% less damage per copy, at most 60%
# (item name, award name, damage types)
RESISTANCES: tuple[tuple[str, str, tuple[int, ...]], ...] = (
    ("Progressive Bullet Damage Resistance", "Bullet Damage",
     (3, 4, 6, 29, 32, 33, 5, 40)),          # pistols/rifles, SMGs/machine guns, Revolver/shotguns,
                                             # Minigun (and Scifi Handgun ricochet), Injector, Harpoon
    ("Progressive Explosive Damage Resistance", "Explosive Damage",
     (23, 12, 14, 15, 16, 17, 18, 8, 9, 10, 11, 13, 19, 38, 39, 41, 42, 43, 48, 50)),
                                             # 23 every explosion; grenades, mines, projectiles
    ("Progressive Fire Damage Resistance", "Fire Damage",
     (21, 22)),                              # Flamethrower, burning
    ("Progressive Plasma Damage Resistance", "Plasma Damage",
     (7, 24, 25, 26, 28, 31, 47, 27, 30, 45, 46, 49)),
                                             # Dispersion Gun, Scifi Sniper, Ghost Gun, ElectroTool,
                                             # Scifi Handgun, Plasma Autorifle, Mag-Charger
    ("Progressive Melee Damage Resistance", "Melee Damage",
     (0, 20, 1, 2)),                         # punches, every weapon's melee swing, Baseball Bat, Brick
)
RESISTANCE_ITEM_NAMES: tuple[str, ...] = tuple(r[0] for r in RESISTANCES)
DAMAGE_TYPE_COUNT = 54
_resisted = [t for r in RESISTANCES for t in r[2]]
assert len(_resisted) == len(set(_resisted)) and all(0 <= t < DAMAGE_TYPE_COUNT for t in _resisted)

RESIST_HOOKS = ((0x8008DCD4, 0x9421FFF0), (0x8008DDE8, 0x9421FFE0))   # (routine, first instruction)
RESIST_CAVE = 0x80002000
FLUSH_ROUTINE = 0x80002100
RESIST_TABLE = 0x80002140                    # 54 floats: damage multiplier by type
RESIST_FLUSHED = 0x80002220                  # 0: clear Dolphin's copies of the hooked code once
RESIST_END = 0x80002224


def _resist_branch(source: int, target: int) -> int:
    return 0x48000000 | ((target - source) & 0x03FFFFFC)


def _resist_cond(source: int, target: int, bo: int, bi: int) -> int:
    return (16 << 26) | (bo << 21) | (bi << 16) | ((target - source) & 0xFFFC)


def _build_resist_cave() -> tuple[int, ...]:
    """Entry A (from 0x8008DCD4) at RESIST_CAVE, entry B (from 0x8008DDE8) at RESIST_CAVE + 8."""
    c = RESIST_CAVE
    lo = lambda address: address & 0xFFFF
    code = [
        0x39400000,                                            # 0  A: li r10, 0
        _resist_branch(c + 4, c + 12),                         # 1  b body
        0x39400001,                                            # 2  B: li r10, 1
        0x3D800000 | ((PLAYER_STATE_POINTER + 0x8000) >> 16),  # 3  body: lis r12, state@ha
        0x818C0000 | lo(PLAYER_STATE_POINTER),                 # 4  lwz r12, state@l(r12)
        0x280C0000,                                            # 5  cmplwi r12, 0
        0,                                                     # 6  beq done
        0x818C0000,                                            # 7  lwz r12, 0(r12)     player 1
        0x81630000,                                            # 8  lwz r11, 0(r3)      the one hit
        0x7C0B6040,                                            # 9  cmplw r11, r12
        0,                                                     # 10 bne done
        0x81630018,                                            # 11 lwz r11, 0x18(r3)   damage type
        0x280B0000 | (DAMAGE_TYPE_COUNT - 1),                  # 12 cmplwi r11, 53
        0,                                                     # 13 bgt done
        0x556B103A,                                            # 14 slwi r11, r11, 2
        0x3D808000,                                            # 15 lis r12, 0x8000
        0x398C0000 | lo(RESIST_TABLE),                         # 16 addi r12, r12, table
        0x7C0C5C2E,                                            # 17 lfsx f0, r12, r11
        0xC0230020,                                            # 18 lfs f1, 0x20(r3)
    ]
    code += [
        0xEC210032,                                            # 19 fmuls f1, f1, f0
        0xD0230020,                                            # 20 stfs f1, 0x20(r3)
    ]
    # done: (index 21)
    done = c + 4 * len(code)
    code += [
        0x2C0A0000,                                            # cmpwi r10, 0
        0,                                                     # beq back_a
        RESIST_HOOKS[1][1],                                    # stwu r1, -0x20(r1)  (B's own)
        0,                                                     # b 0x8008DDEC
        RESIST_HOOKS[0][1],                                    # back_a: stwu r1, -0x10(r1) (A's own)
        0,                                                     # b 0x8008DCD8
    ]
    k = (done - c) // 4
    code[k + 1] = _resist_cond(done + 4, done + 16, 12, 2)
    code[k + 3] = _resist_branch(done + 12, RESIST_HOOKS[1][0] + 4)
    code[k + 5] = _resist_branch(done + 20, RESIST_HOOKS[0][0] + 4)
    for index in (6, 10, 13):                                  # the early exits go to done
        bo, bi = {6: (12, 2), 10: (4, 2), 13: (12, 1)}[index]
        code[index] = _resist_cond(c + 4 * index, done, bo, bi)
    assert c + 4 * len(code) <= FLUSH_ROUTINE
    return tuple(code)


RESIST_CAVE_CODE = _build_resist_cave()
RESIST_HOOK_WORDS = {RESIST_HOOKS[0][0]: _resist_branch(RESIST_HOOKS[0][0], RESIST_CAVE),
                     RESIST_HOOKS[1][0]: _resist_branch(RESIST_HOOKS[1][0], RESIST_CAVE + 8)}


def _build_flush_routine() -> tuple[int, ...]:
    """Run from the "playing" table entry: if RESIST_FLUSHED is 0, clear Dolphin's copies of the two
    hooked routines and set it to 1; then on to the message code."""
    lo = lambda address: address & 0xFFFF
    code = [0x3D808000,                                        # lis r12, 0x8000
            0x816C0000 | lo(RESIST_FLUSHED),                   # lwz r11, flushed(r12)
            0x2C0B0000,                                        # cmpwi r11, 0
            0]                                                 # bne skip
    for address, _ in RESIST_HOOKS:
        code += [0x3D600000 | (address >> 16),                 # lis r11, hi
                 0x616B0000 | lo(address),                     # ori r11, r11, lo
                 0x7C005FAC]                                   # icbi 0, r11
    code += [0x4C00012C,                                       # isync
             0x39600001,                                       # li r11, 1
             0x916C0000 | lo(RESIST_FLUSHED)]                  # stw r11, flushed(r12)
    skip = len(code)
    code.append(_resist_branch(FLUSH_ROUTINE + 4 * skip, MESSAGE_CAVE))   # skip: b the message code
    code[3] = _resist_cond(FLUSH_ROUTINE + 12, FLUSH_ROUTINE + 4 * skip, 4, 2)
    assert FLUSH_ROUTINE + 4 * len(code) <= RESIST_TABLE
    return tuple(code)


FLUSH_ROUTINE_CODE = _build_flush_routine()


def resistance_table(levels: dict[str, int]) -> tuple[float, ...]:
    """The 54 damage multipliers for {item name: copies held}."""
    table = [1.0] * DAMAGE_TYPE_COUNT
    for name, _award, types in RESISTANCES:
        multiplier = 1.0 - RESISTANCE_STEP * min(levels.get(name, 0), RESISTANCE_COPIES)
        for t in types:
            table[t] = multiplier
    return tuple(table)


ITEM_NAME_TO_ID: dict[str, int] = {
    **{m.item_name: BASE_ID + 1000 + m.index for m in MISSIONS},
    FILLER_ITEM_NAME: BASE_ID + 2000,
    **{character_item_name(c[0]): BASE_ID + 3000 + c[2] for c in CHARACTERS},
    **{cheat_item_name(c[0]): BASE_ID + 4000 + c[2] for c in CHEATS},
    **{story_item_name(k): BASE_ID + 1100 + k for k in range(len(STORY_LEVELS))},
    PROGRESSIVE_STORY_ITEM_NAME: BASE_ID + 1150,
    **{weapon_item_name(w[0]): BASE_ID + 5000 + w[1] for w in WEAPONS},
    SCORE_MULTIPLIER_ITEM_NAME: BASE_ID + 6000,
    MISC_MULTIPLIER_ITEM_NAME: BASE_ID + 6002,
    STARTING_ARMOUR_ITEM_NAME: BASE_ID + 6001,
    **{name: BASE_ID + 7000 + k for k, name in enumerate(WEAPON_BUFF_ITEM_NAMES)},
    **{name: BASE_ID + 7600 + k for k, name in enumerate(RESISTANCE_ITEM_NAMES)},
    SHOP_RESTOCK_ITEM_NAME: BASE_ID + 7700,
    **{name: BASE_ID + 7710 + k for k, name in enumerate(TROPHY_FILLER_ITEM_NAMES)},
}


# ---- Archipelago Shop: the menu ----
# Extras > View Movies becomes the shop. Layout as tried out with tools/tsfp_shop_layout.py:
#   * a header row above the list: "Items  ( Restock Items: N )" on the left, the points on the
#     right, and a line under it that fades in from each end, like the game's own borders;
#   * 15 rows (11 shown before it scrolls), each with its item on the left, in the colour of its
#     kind, and its price on the right.
# How (see the shop layout notes):
#   * the movie screen (record 0x80476610, builder 0x802DB054), the Extras screen (0x804771B8,
#     0x802DF050) and the main menu (0x804771E8, 0x802DF25C) are started through wrappers that clear
#     Dolphin's copy of their builder (icbi), so the code changes below take effect every time;
#     the movie screen's wrapper also counts openings;
#   * every row (and the header) gets our draw routine in its +0x50 slot. The menu calls it each
#     frame with the row's rectangle, before drawing the row's own text. It points the row's
#     colour table (+0x90) at one of ours (the game's own, with the chosen states' colour
#     replaced), so the game draws the item name in its kind's colour; then it draws the right-hand
#     text (price / points) and, for the header, the line;
#   * the header is a text row added just before the list starts (in place of "li r3, 9" before
#     0x8003E2A8, which also says how many rows show), so it doesn't scroll;
#   * A on a row runs our routine: it reports row + 1 in SHOP_PICK (unless a press is waiting);
#   * row texts: each movie's text ID (table 0x80471C54, +0xC) is a made-up ID that makes the game
#     read one of our text slots (award_text_id). The game reads texts and colours as it draws, so
#     the client just rewrites them when they change.
SHOP_TEXT_TABLE = AWARD_TEXT_TABLE
SHOP_MOVIE_TABLE = 0x80471C54                    # 20 x 0x24 bytes, +0xC = the movie's text ID
SHOP_MOVIE_RECORD, SHOP_MOVIE_BUILDER, SHOP_MOVIE_END = 0x80476610, 0x802DB054, 0x802DB220
SHOP_EXTRAS_RECORD, SHOP_EXTRAS_BUILDER, SHOP_EXTRAS_END = 0x804771B8, 0x802DF050, 0x802DF118
SHOP_MAIN_RECORD, SHOP_MAIN_BUILDER, SHOP_MAIN_END = 0x804771E8, 0x802DF25C, 0x802DF568
SHOP_WIDE_CONSTANT = 0x8061A3A8                  # r2 - 0x1238: 120.0, the shop box's width
SHOP_WIDE_VALUE = 0x42F00000
# The user's choices (tools/tsfp_shop_layout.py)
SHOP_ROW_FLAGS = 0x26100                         # small font, capitals, left-aligned (game: 0x32200)
SHOP_HEADER_FLAGS = 0x6104                       # the same, plus 4: can't be selected
SHOP_ROWS_SHOWN = 11                             # before it scrolls (game: 9)
SHOP_MARGIN = 20.0                               # right-hand text: pixels in from the box's edge
SHOP_LINE_COLOUR = 0x8F8F8F
SHOP_LINE_THICKNESS, SHOP_LINE_FADE = 2.0, 150.0
SHOP_ALPHA = 0x80                                # full opacity (the game's colours run 00-7F)
# Colours (the game's text colours run 00-7F per channel: Archipelago's usual colours, halved)
SHOP_KIND_COLOURS = {"progression": 0x584D78, "useful": 0x374674, "filler": 0x007777, "trap": 0x7D4039}
SHOP_PRICE_COLOUR = 0x666666
SHOP_PURCHASED_COLOUR = 0x333333
SHOP_HEADER_COLOUR = 0x666666
SHOP_POINTS_COLOUR = 0x447722
SHOP_KIND_STATES = (0, 2, 3, 5)                  # colour-table states that take the kind colour
SHOP_TABLE_STATES = 6                            # 8 bytes each (two RGBA colours)

# Game functions the draw routine calls
_ADD_ROW = 0x8003EA8C                            # (text, index, flags, A routine, draw routine, f1)
_SET_FONT = 0x80009244
_TEXT_MODE, _TEXT_MODE_B = 0x8016F00C, 0x8016E8AC
_TEXT_WIDTH = 0x80009914                         # (text) -> f1
_DRAW_TEXT = 0x8000BAFC                          # (text, RGBA, f1 x, f2 y)
_FADE_COLOUR = 0x80132348                        # (RGBA, f1 fade) -> RGBA
_QUAD = 0x8016F7D8                               # (f1-f4 x1 y1 x2 y2; r3-r6 colours TL TR BL BR, byte-reversed)

# Low memory: code and row names in 0x80001840-0x80002000 (0x80001800-0x8000180B is the system's;
# the resistance code starts at 0x80002000), the rest in 0x80002240-0x80002800 (before the award
# screen's code).
SHOP_MOVIE_WRAPPER = 0x80001840
SHOP_EXTRAS_WRAPPER = 0x80001880
SHOP_MAIN_WRAPPER = 0x800018C0
SHOP_CALLBACK = 0x80001900                       # A pressed on a row
SHOP_HEADER_CAVE = 0x80001920
SHOP_DRAW = 0x80001980                           # up to SHOP_PICK
SHOP_PICK = 0x80001BC0                           # row + 1 of the last A press, 0 = none waiting
SHOP_OPENED = 0x80001BC4                         # how many times the shop has been opened
SHOP_ORIG_TABLE = 0x80001BC8                     # the game's colour table for rows (seen by the draw routine)
SHOP_READY = 0x80001BCC                          # 1 once our colour tables are built
SHOP_SLOTS = 0x80001BD0                          # 15 text pointers, one per row (0x3C)
SHOP_NAME_SIZE = 64
SHOP_NAMES = 0x80001C10                          # 15 x 64: the rows' item names
SHOP_AREA_END = SHOP_NAMES + 15 * SHOP_NAME_SIZE  # 0x80001FD0
SHOP_AREA2 = 0x80002240
SHOP_SETTINGS = SHOP_AREA2                       # floats / words, see SHOP_SETTING
SHOP_SETTING = {name: SHOP_SETTINGS + 4 * k for k, name in enumerate(
    ("shown", "header_flags", "margin", "line_colour", "line_inset", "line_thickness", "line_y", "line_fade",
     "line_mode"))}
SHOP_RIGHT_COLOURS = SHOP_AREA2 + 0x40           # 16 words: slot 0 = header, 1-15 = rows
SHOP_TABLES = SHOP_AREA2 + 0x80                  # 16 x 48: each slot's colour table
SHOP_TABLE_SIZE = 8 * SHOP_TABLE_STATES
SHOP_RIGHT_SIZE = 20
SHOP_RIGHT_TEXTS = SHOP_TABLES + 16 * SHOP_TABLE_SIZE   # 16 x 20
SHOP_TEXT_SIZE = 48
SHOP_HEADER, SHOP_TITLE, SHOP_EXTRAS_TITLE, SHOP_MENU_ROW, SHOP_MAIN_ROW = range(5)   # 48-byte texts
SHOP_TEXTS = SHOP_RIGHT_TEXTS + 16 * SHOP_RIGHT_SIZE
SHOP_AREA2_END = SHOP_TEXTS + 5 * SHOP_TEXT_SIZE
assert SHOP_AREA_END <= RESIST_CAVE and RESIST_END <= SHOP_AREA2 and SHOP_AREA2_END <= AWARD_CAVE
SHOP_NAMES_TEXT = {SHOP_TITLE: "Archipelago Shop", SHOP_EXTRAS_TITLE: "Extras & Shop",
                   SHOP_MENU_ROW: "Archipelago Shop", SHOP_MAIN_ROW: "Extras & Shop"}


def shop_text_address(n: int) -> int:
    return SHOP_TEXTS + SHOP_TEXT_SIZE * n


def shop_kind(flags: int) -> str:
    """An item's kind from its NetworkItem flags."""
    if flags & 0b001:
        return "progression"
    if flags & 0b010:
        return "useful"
    if flags & 0b100:
        return "trap"
    return "filler"


# ---- a small PowerPC assembler for the shop's routines ----
def _d(op: int, d: int, a: int, imm: int) -> int:
    return (op << 26) | (d << 21) | (a << 16) | (imm & 0xFFFF)


def _li(d, v): return _d(14, d, 0, v)
def _addi(d, a, v):
    assert a != 0, "addi with rA = 0 is li"
    return _d(14, d, a, v)
def _lis(d, v): return _d(15, d, 0, v)
def _lwz(d, off, a): return _d(32, d, a, off)
def _stw(s, off, a): return _d(36, s, a, off)
def _lbz(d, off, a): return _d(34, d, a, off)
def _lfs(d, off, a): return _d(48, d, a, off)
def _stfs(s, off, a): return _d(52, s, a, off)
def _cmpwi(a, v): return _d(11, 0, a, v)
def _cmplwi(a, v): return _d(10, 0, a, v)
def _cmplw(a, b): return (31 << 26) | (a << 16) | (b << 11) | (32 << 1)
def _mulli(d, a, v): return _d(7, d, a, v)
def _mr(a, s): return (31 << 26) | (s << 21) | (a << 16) | (s << 11) | (444 << 1)
def _add(d, a, b): return (31 << 26) | (d << 21) | (a << 16) | (b << 11) | (266 << 1)
def _lwbrx(d, b): return (31 << 26) | (d << 21) | (b << 11) | (534 << 1)
def _fsubs(d, a, b): return (59 << 26) | (d << 21) | (a << 16) | (b << 11) | (20 << 1)
def _fadds(d, a, b): return (59 << 26) | (d << 21) | (a << 16) | (b << 11) | (21 << 1)
def _fmadds(d, a, c, b): return (59 << 26) | (d << 21) | (a << 16) | (b << 11) | (c << 6) | (29 << 1)  # a*c+b
def _stmw(s, off, a): return _d(47, s, a, off)
def _lmw(d, off, a): return _d(46, d, a, off)
def _slwi(a, s, n): return (21 << 26) | (s << 21) | (a << 16) | (n << 11) | (0 << 6) | ((31 - n) << 1)
_MFLR, _MTLR, _BLR = 0x7C0802A6, 0x7C0803A6, 0x4E800020
_CONDITIONS = {"beq": 0x41820000, "bne": 0x40820000, "bge": 0x40800000, "blt": 0x41800000, "bnelr": None}


def _assemble(start: int, items: list) -> tuple[int, ...]:
    """Words and labels; ("b"/"bl"/"beq"/"bne"/"bge"/"blt", label or address) for branches."""
    labels, words = {}, []
    for item in items:
        if isinstance(item, str):
            labels[item] = start + 4 * len(words)
        else:
            words.append(item)
    out = []
    for k, item in enumerate(words):
        pc = start + 4 * k
        if isinstance(item, tuple):
            kind, target = item
            target = labels.get(target, target)
            if kind in ("b", "bl"):
                out.append(0x48000000 | ((target - pc) & 0x03FFFFFC) | int(kind == "bl"))
            else:
                assert target in labels.values(), "conditional branches stay inside the routine"
                out.append(_CONDITIONS[kind] | ((target - pc) & 0xFFFC))
        else:
            out.append(item)
    return tuple(out)


def _lo(address: int) -> int:
    assert address & 0xFFFF < 0x8000
    return address & 0xFFFF


def _shop_load_text(n: int) -> tuple[int, int]:
    """lis r3, 0x8000 / addi r3, r3, text: in place of li r3, ID / bl the text lookup."""
    return _lis(3, 0x8000), _addi(3, 3, _lo(shop_text_address(n)))


def _shop_flag_words(flags: int) -> tuple[int, int]:
    """lis r29, high / addi r5, r29, low (addi adds a signed low half)."""
    return _lis(29, ((flags + 0x8000) >> 16) & 0xFFFF), _addi(5, 29, flags & 0xFFFF)


# (address, the game's word, ours)
SHOP_CODE_CHANGES = (
    (0x802DB078, 0x4BEE6175, _li(3, 1)),                           # bl movie seen? -> li r3, 1
    (0x802DB108, 0x4BEE60E5, _li(3, 1)),
    (0x802DB094, 0x386019AA, _shop_load_text(SHOP_TITLE)[0]),      # li r3, 6570 (title)
    (0x802DB098, 0x4BD2B125, _shop_load_text(SHOP_TITLE)[1]),
    (0x802DB0A0, 0xC022EB58, 0xC022EDC8),                          # lfs r1, 55.0 -> 120.0 (box width)
    (0x802DB0E0, 0x38600009, 0x48000001 | ((SHOP_HEADER_CAVE - 0x802DB0E0) & 0x03FFFFFC)),  # li r3, 9 -> bl header
    (0x802DB0F0, 0x3C60802E, _lis(3, 0x8000)),                     # lis r3, high(A routine)
    (0x802DB100, 0x3BC3B010, _addi(30, 3, _lo(SHOP_CALLBACK))),    # addi r30, r3, low(A routine)
    (0x802DB0F4, 0x3FA00003, _shop_flag_words(SHOP_ROW_FLAGS)[0]), # row flags
    (0x802DB12C, 0x38BD2200, _shop_flag_words(SHOP_ROW_FLAGS)[1]),
    (0x802DB130, 0x38E00000, _addi(7, 30, SHOP_DRAW - SHOP_CALLBACK)),   # li r7, 0 -> the draw routine
    (0x802DB140, 0x2C1B0014, _cmpwi(27, SHOP_ROWS)),               # cmpwi r27, 20 -> 15 rows
    (0x802DF064, 0x38600403, _shop_load_text(SHOP_EXTRAS_TITLE)[0]),   # li r3, 1027 (Extras title)
    (0x802DF068, 0x4BD27155, _shop_load_text(SHOP_EXTRAS_TITLE)[1]),
    (0x802DF0B0, 0x38600408, _shop_load_text(SHOP_MENU_ROW)[0]),       # li r3, 1032 (View Movies)
    (0x802DF0B4, 0x4BD27109, _shop_load_text(SHOP_MENU_ROW)[1]),
    (0x802DF4BC, 0x38600403, _shop_load_text(SHOP_MAIN_ROW)[0]),       # li r3, 1027 (main menu Extras)
    (0x802DF4C0, 0x4BD26CFD, _shop_load_text(SHOP_MAIN_ROW)[1]),
)
assert (SHOP_WIDE_CONSTANT - 0x8061B5E0) & 0xFFFF == 0xEDC8          # r2 = 0x8061B5E0


def _shop_wrapper(at: int, builder: int, builder_end: int, count: bool) -> tuple[int, ...]:
    code = []
    if count:
        code += [_lis(12, 0x8000), _lwz(11, _lo(SHOP_OPENED), 12), _addi(11, 11, 1), _stw(11, _lo(SHOP_OPENED), 12)]
    lines = (builder_end - (builder & ~31) + 31) // 32
    code += [_lis(12, builder >> 16),
             0x618C0000 | builder & 0xFFE0,                     # ori   r12, r12, builder@l (cache line)
             _li(11, lines), 0x7D6903A6,                        # mtctr r11
             0x7C0067AC, _addi(12, 12, 0x20), 0x4200FFF8,       # icbi 0, r12 / addi / bdnz
             0x4C00012C]                                        # isync
    code.append(0x48000000 | (builder - (at + 4 * len(code))) & 0x03FFFFFC)   # b the builder (r3 kept)
    return tuple(code)


SHOP_MOVIE_WRAPPER_CODE = _shop_wrapper(SHOP_MOVIE_WRAPPER, SHOP_MOVIE_BUILDER, SHOP_MOVIE_END, True)
SHOP_EXTRAS_WRAPPER_CODE = _shop_wrapper(SHOP_EXTRAS_WRAPPER, SHOP_EXTRAS_BUILDER, SHOP_EXTRAS_END, False)
SHOP_MAIN_WRAPPER_CODE = _shop_wrapper(SHOP_MAIN_WRAPPER, SHOP_MAIN_BUILDER, SHOP_MAIN_END, False)
SHOP_CALLBACK_CODE = (
    _lis(4, 0x8000), _lwz(0, _lo(SHOP_PICK), 4), _cmpwi(0, 0),
    0x4C820020,                                                 # bnelr             (one waiting already)
    _lwz(0, 0x188, 3),                                          # the row chosen
    0x30000001,                                                 # addic r0, r0, 1        row + 1
    _stw(0, _lo(SHOP_PICK), 4), _BLR,
)

# In place of "li r3, 9" just before the list starts (bl 0x8003E2A8): add the header row, then
# r3 = rows shown and f1 = the value the game had loaded (r2 - 0x16D8).
SHOP_HEADER_CODE = _assemble(SHOP_HEADER_CAVE, [
    0x9421FFF0, _MFLR, _stw(0, 0x14, 1),
    _lis(3, 0x8000), _addi(3, 3, _lo(shop_text_address(SHOP_HEADER))),
    _li(4, -1),
    _lis(12, 0x8000), _lwz(5, _lo(SHOP_SETTING["header_flags"]), 12),
    _li(6, 0),
    _lis(7, 0x8000), _addi(7, 7, _lo(SHOP_DRAW)),
    _lfs(1, -0x16D8, 2),
    ("bl", _ADD_ROW),
    _lis(12, 0x8000), _lwz(3, _lo(SHOP_SETTING["shown"]), 12),
    _lfs(1, -0x16D8, 2),
    _lwz(0, 0x14, 1), _MTLR, _addi(1, 1, 0x10), _BLR,
])

# The draw routine: (r3 screen, r4 element, r5 rect: x1, y1, x2, y2 floats), called before the
# element's text is drawn. Slot = the element's index + 1 (the header's index is -1).
# r27 = 0x80000000, r28 = slot, r29 = screen, r30 = element, r31 = rect.
_S = SHOP_SETTING
SHOP_DRAW_CODE = _assemble(SHOP_DRAW, [
    0x9421FFA0, _MFLR, _stw(0, 0x64, 1), _stmw(27, 0x4C, 1),
    _mr(29, 3), _mr(30, 4), _mr(31, 5),
    _lwz(28, 0x14, 30), _addi(28, 28, 1),
    _cmplwi(28, 16), ("bge", "done"),
    _lis(27, 0x8000),
    # colour table: remember the game's (whenever the row isn't on one of ours), then use ours
    _lwz(0, 0x90, 30), _lis(12, SHOP_TABLES >> 16), _addi(12, 12, _lo(SHOP_TABLES)),
    _cmplw(0, 12), ("blt", "game"),
    _addi(12, 12, 16 * SHOP_TABLE_SIZE), _cmplw(0, 12), ("blt", "ours"),
    "game", _stw(0, _lo(SHOP_ORIG_TABLE), 27),
    "ours",
    _lwz(0, _lo(SHOP_READY), 27), _cmpwi(0, 0), ("beq", "right"),
    _mulli(3, 28, SHOP_TABLE_SIZE), _addi(3, 3, _lo(SHOP_TABLES)), _add(3, 3, 27), _stw(3, 0x90, 30),
    "right",
    # the right-hand text: SHOP_RIGHT_TEXTS + 20 * slot
    _mulli(3, 28, SHOP_RIGHT_SIZE), _add(3, 3, 27), _addi(3, 3, _lo(SHOP_RIGHT_TEXTS)),
    _lbz(0, 0, 3), _cmpwi(0, 0), ("beq", "line"),
    _stw(3, 0x08, 1),
    _lwz(3, 0x1C, 30), ("bl", _SET_FONT),
    _li(3, 1), ("bl", _TEXT_MODE), _li(3, 0), ("bl", _TEXT_MODE_B),
    _lwz(3, 0x08, 1), ("bl", _TEXT_WIDTH), _stfs(1, 0x0C, 1),
    _slwi(3, 28, 2), _add(3, 3, 27), _lwz(3, _lo(SHOP_RIGHT_COLOURS), 3),
    _lfs(1, 0xF0, 29), ("bl", _FADE_COLOUR),                       # faded with the menu
    _mr(4, 3),
    _lfs(3, 8, 31), _lfs(4, _lo(_S["margin"]), 27), _fsubs(3, 3, 4),
    _lfs(4, 0x0C, 1), _fsubs(1, 3, 4),                              # x = x2 - margin - width
    _lfs(2, 0x40, 30), _lfs(3, -0x5EDC, 13), _lfs(4, 4, 31), _fmadds(2, 2, 3, 4),   # y = y1 + +0x40 * sy
    _lwz(3, 0x08, 1), ("bl", _DRAW_TEXT),
    "line",
    # The header's line: a strip that fades in from each end (three 4-colour quads)
    _cmpwi(28, 0), ("bne", "done"),
    _lwz(3, _lo(_S["line_colour"]), 27), _cmpwi(3, 0), ("beq", "done"),
    _lfs(1, 0xF0, 29), ("bl", _FADE_COLOUR), _stw(3, 0x10, 1),
    _addi(12, 1, 0x10), _lwbrx(0, 12), _stw(0, 0x10, 1),        # solid, byte-reversed
    0x5400023E,                                                 # rlwinm r0, r0, 0, 8, 31   (alpha 0)
    _stw(0, 0x14, 1),                                           # clear
    _lwz(3, _lo(_S["line_mode"]), 27), ("bl", _TEXT_MODE),
    _lfs(5, _lo(_S["line_inset"]), 27), _lfs(6, _lo(_S["line_fade"]), 27),
    _lfs(0, 0, 31), _fadds(0, 0, 5), _stfs(0, 0x18, 1),          # x1 + inset
    _fadds(0, 0, 6), _stfs(0, 0x1C, 1),                         # + fade
    _lfs(0, 8, 31), _fsubs(0, 0, 5), _stfs(0, 0x24, 1),          # x2 - inset
    _fsubs(0, 0, 6), _stfs(0, 0x20, 1),                         # - fade
    _lfs(0, 12, 31), _lfs(1, _lo(_S["line_y"]), 27), _fadds(0, 0, 1), _stfs(0, 0x2C, 1),   # y2
    _lfs(1, _lo(_S["line_thickness"]), 27), _fsubs(0, 0, 1), _stfs(0, 0x28, 1),           # y1
    _lfs(1, 0x18, 1), _lfs(2, 0x28, 1), _lfs(3, 0x1C, 1), _lfs(4, 0x2C, 1),
    _lwz(3, 0x14, 1), _lwz(4, 0x10, 1), _lwz(5, 0x14, 1), _lwz(6, 0x10, 1), ("bl", _QUAD),
    _lfs(1, 0x1C, 1), _lfs(2, 0x28, 1), _lfs(3, 0x20, 1), _lfs(4, 0x2C, 1),
    _lwz(3, 0x10, 1), _lwz(4, 0x10, 1), _lwz(5, 0x10, 1), _lwz(6, 0x10, 1), ("bl", _QUAD),
    _lfs(1, 0x20, 1), _lfs(2, 0x28, 1), _lfs(3, 0x24, 1), _lfs(4, 0x2C, 1),
    _lwz(3, 0x10, 1), _lwz(4, 0x14, 1), _lwz(5, 0x10, 1), _lwz(6, 0x14, 1), ("bl", _QUAD),
    "done",
    _lmw(27, 0x4C, 1), _lwz(0, 0x64, 1), _MTLR, _addi(1, 1, 0x60), _BLR,
])
SHOP_CODE = ((SHOP_MOVIE_WRAPPER, SHOP_MOVIE_WRAPPER_CODE), (SHOP_EXTRAS_WRAPPER, SHOP_EXTRAS_WRAPPER_CODE),
             (SHOP_MAIN_WRAPPER, SHOP_MAIN_WRAPPER_CODE), (SHOP_CALLBACK, SHOP_CALLBACK_CODE),
             (SHOP_HEADER_CAVE, SHOP_HEADER_CODE), (SHOP_DRAW, SHOP_DRAW_CODE))
SHOP_SCREENS = ((SHOP_MOVIE_RECORD, SHOP_MOVIE_BUILDER, SHOP_MOVIE_WRAPPER),
                (SHOP_EXTRAS_RECORD, SHOP_EXTRAS_BUILDER, SHOP_EXTRAS_WRAPPER),
                (SHOP_MAIN_RECORD, SHOP_MAIN_BUILDER, SHOP_MAIN_WRAPPER))
for (_at, _code), (_next, _c) in zip(SHOP_CODE, SHOP_CODE[1:] + ((SHOP_PICK, ()),)):
    assert _at + 4 * len(_code) <= _next, hex(_at)
for _address, _game, _ours in SHOP_CODE_CHANGES:
    assert any(builder <= _address < end for _r, builder, end in (
        (0, SHOP_MOVIE_BUILDER, SHOP_MOVIE_END), (0, SHOP_EXTRAS_BUILDER, SHOP_EXTRAS_END),
        (0, SHOP_MAIN_BUILDER, SHOP_MAIN_END)))
# Every call lands on a game function
for _at, _code in SHOP_CODE:
    for _k, _w in enumerate(_code):
        if _w >> 26 == 18 and _w & 1:
            _t = (_at + 4 * _k + ((_w & 0x03FFFFFC) ^ 0x02000000) - 0x02000000) & 0xFFFFFFFF
            assert _t in (_ADD_ROW, _SET_FONT, _TEXT_MODE, _TEXT_MODE_B, _TEXT_WIDTH, _DRAW_TEXT, _FADE_COLOUR,
                          _QUAD), hex(_t)

# Bag Carrier Can Shoot: Capture The Bag (mode 1) and BagTag (mode 2) matches stop the bag carrier
# using a weapon when bit 0x1000 of the match's rule flags is set (0x801AAA10 checks it live);
# Arcade League missions set it, and Arcade custom games set it when "Bag carrier can shoot" is
# off. The client clears it in those modes (see the bag carrier notes).
MATCH_RULE_FLAGS = GAME_MODE_FLAGS               # setup + 0x50
MATCH_GAME_MODE = SETUP_GAME_MODE                # setup + 0x4D
BAG_MODES = (1, 2)
BAG_CARRIER_CANT_SHOOT = 0x1000

PROFILE_IN_USE = 0x80501608                      # 0 = no profile loaded

# ---- Preferences (the "Preferences" options: set once, then left to the player) ----
# Player 1's profile (at PROFILE_IN_USE) keeps its preferences from +4; a new profile gets its
# defaults from 0x80034248. The game sets up a default profile at boot and loads the memory card's
# over it later, so the client waits for a level to be played. The Control Preferences menu works
# on a copy 0x1930C further on (zero outside the menu) and copies it back when accepted.
PREFERENCES_SET_UP = PROFILE_IN_USE + 0x4        # halfword: 1 once the defaults are filled in
PREFERENCES_FLAGS = PROFILE_IN_USE + 0x7         # byte of the bits below
PREFERENCES_WEAPON_CHANGE = PROFILE_IN_USE + 0x6F   # byte (low byte of a word)
PREFERENCES_CROSSHAIR = PROFILE_IN_USE + 0x7B    # byte (low byte of a word)
PREFERENCES_TURN_SPEED = PROFILE_IN_USE + 0x7C   # float
PREFERENCES_COPY_OFFSET = 0x1930C
PREF_INVERSE_LOOK = 0x01
PREF_AIM_TOGGLE = 0x02                           # Aim Mode: Toggle (clear: Hold)
PREF_CROUCH_TOGGLE = 0x04                        # Crouch: Toggle (clear: Hold)
PREF_AUTO_LOOKAHEAD = 0x08
PREF_RUMBLE_MODES = (0x00, 0x50, 0x30, 0x70)     # Off, Fire, Hit, Fire & Hit
PREF_AUTO_AIM = 0x80
# Turn Speed as the menu shows it: 5 is 0.5, each step 0.05.
TURN_SPEED_MIN, TURN_SPEED_MAX = 1, 10


def turn_speed_value(speed: int) -> float:
    return 0.25 + 0.05 * speed


# A new profile's: flags 0xFD, Weapon Change 4 (If New and Best), Crosshair 2 (On and Fixed),
# Turn Speed 0.5.
PREFERENCE_DEFAULTS = {"crosshair": 2, "inverse_look": 1, "auto_aim": 1, "auto_lookahead": 1,
                       "aim_mode": 1, "crouch": 0, "weapon_change": 4, "rumble": 3, "turn_speed": 5}


def preference_flags(prefs: dict[str, int]) -> int:
    """The flags byte for these choices (aim mode / crouch: 0 Toggle, 1 Hold; rumble: 0 Off,
    1 Fire, 2 Hit, 3 Fire & Hit)."""
    flags = PREF_RUMBLE_MODES[prefs["rumble"]]
    for key, bit in (("inverse_look", PREF_INVERSE_LOOK), ("auto_lookahead", PREF_AUTO_LOOKAHEAD),
                     ("auto_aim", PREF_AUTO_AIM)):
        if prefs[key]:
            flags |= bit
    if prefs["aim_mode"] == 0:
        flags |= PREF_AIM_TOGGLE
    if prefs["crouch"] == 0:
        flags |= PREF_CROUCH_TOGGLE
    return flags


assert preference_flags(PREFERENCE_DEFAULTS) == 0xFD
assert turn_speed_value(PREFERENCE_DEFAULTS["turn_speed"]) == 0.5
# Live kills: the match statistics, *(r13 - 0x5008), 0x90C bytes per player, numbers as floats;
# stat 0 (+0x0) of player 1 is the kills this match (found with tools/tsfp_kill_finder.py in an
# Arcade League mission and in Story). 0 while no match is set up; back to 0 for every match.
MATCH_STATS_POINTER = 0x80612938
MATCH_KILLS_OFFSET = 0x0

# The award screen lists a character, weapon or cheat when its unlocked state differs from a copy
# the game took after the last award screen (0x802D99E4): one word (0 or 1) each, characters
# (150) at 0x805CE3C8, weapons (70) at 0x805CE620, cheats (16) at 0x805CE77C. Setting a word to 1
# once the item is unlocked keeps it off the next award screen (used for items bought in the shop).
AWARD_SNAPSHOT_CHARACTERS = 0x805CE3C8
AWARD_SNAPSHOT_WEAPONS = 0x805CE620
AWARD_SNAPSHOT_CHEATS = 0x805CE77C
_WEAPON_CONDITIONS = 0x8043E248                  # weapon k's condition: + 0x3C * k


def _weapon_index(condition: int) -> int:
    return (condition - _WEAPON_CONDITIONS) // 0x3C


# item ID: ((condition address, award snapshot word), ...)
AWARD_SNAPSHOT_ITEMS: dict[int, tuple[tuple[int, int], ...]] = {
    **{ITEM_NAME_TO_ID[character_item_name(name)]: ((address, AWARD_SNAPSHOT_CHARACTERS + 4 * index),)
       for name, address, index, _default in CHARACTERS},
    **{ITEM_NAME_TO_ID[cheat_item_name(name)]: ((address, AWARD_SNAPSHOT_CHEATS + 4 * index),)
       for name, address, index in CHEATS},
    **{ITEM_NAME_TO_ID[weapon_item_name(name)]: tuple(
        (condition, AWARD_SNAPSHOT_WEAPONS + 4 * _weapon_index(condition))
        for condition in (single, double) if condition is not None)
       for name, _weapon, single, double in WEAPONS},
}
assert all(_weapon_index(single) == weapon for _n, weapon, single, _d in WEAPONS)
