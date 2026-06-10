#!/usr/bin/env python3
"""
S.T.A.L.K.E.R COMMAND v2.0 - Advanced Text-Based Strategy RPG
Theme: Military Command in The Zone
Created for SMKN 2 Kraksaan - Advanced Python Game Development

=== CHANGELOG v2.0 ===
FIXES:
  - Fixed double random check di trigger_random_event
  - Fixed mission failed -> stuck forever (added retry system)
  - Fixed weather & time hanya dekorasi -> sekarang affect combat
  - Fixed base management placeholder -> fully implemented

NEW FEATURES:
  [+] Weather Effect on Combat  - tiap cuaca beri modifier unik
  [+] Base Management           - upgrade markas, produksi supplies
  [+] Faction Missions          - quest dari tiap faksi
  [+] Artifact Stats System     - artifact punya buff nyata ke unit
  [+] Radio Lore System         - pesan radio random kayak game asli
  [+] Radiation Mechanic        - zone bahaya drain unit per hari
  [+] Retry Mission System      - bayar supplies buat retry
  [+] Morale System             - kalah -> morale turun -> combat debuff
  [+] Black Market Shop         - beli item dari stalker misterius
  [+] Commander Journal         - log otomatis semua kejadian penting
"""

import os
import sys
import random
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple

# ==================== UTILITY FUNCTIONS ====================

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def press_enter():
    input("\n[Press Enter to continue...]")

def print_slow(text, delay=0.02):
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()

def print_divider(char='=', length=62):
    print(char * length)

def get_choice(prompt, min_val, max_val):
    while True:
        try:
            choice = int(input(prompt))
            if min_val <= choice <= max_val:
                return choice
            print(f"[!] Enter a number between {min_val} and {max_val}")
        except ValueError:
            print("[!] Please enter a valid number")

def color(text, code):
    """ANSI color codes for terminal"""
    codes = {
        'red': '\033[91m', 'green': '\033[92m', 'yellow': '\033[93m',
        'blue': '\033[94m', 'magenta': '\033[95m', 'cyan': '\033[96m',
        'white': '\033[97m', 'bold': '\033[1m', 'reset': '\033[0m',
        'orange': '\033[38;5;214m', 'gray': '\033[90m'
    }
    return f"{codes.get(code, '')}{text}{codes['reset']}"

# ==================== ASCII ART ====================

ASCII_ART = {
    'title': """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ███████╗████████╗ █████╗ ██╗     ██╗  ██╗███████╗██████╗   ║
║   ██╔════╝╚══██╔══╝██╔══██╗██║     ██║ ██╔╝██╔════╝██╔══██╗  ║
║   ███████╗   ██║   ███████║██║     █████╔╝ █████╗  ██████╔╝  ║
║   ╚════██║   ██║   ██╔══██║██║     ██╔═██╗ ██╔══╝  ██╔══██╗  ║
║   ███████║   ██║   ██║  ██║███████╗██║  ██╗███████╗██║  ██║  ║
║   ╚══════╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝  ║
║                                                              ║
║               C O M M A N D   S Y S T E M  v2.0              ║
║           Military Operations in The Zone                    ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """,

    'pripyat': """
    ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
    ▓░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░▓
    ▓░ ██████░ ██████░░░ ██████░ ██████░░▓
    ▓░ ██░░██░ ██░░██░░░ ██░░██░ ██░░██░░▓
    ▓░ ██████░ ██████░░░ ██████░ ██████░░▓
    ▓░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░▓
    ▓░░░░░ PRIPYAT CITY CENTER ░░░░░░░░░░▓
    ▓░░░░ Abandoned Ghost Town ░░░░░░░░░░▓
    ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
    """,

    'limansk': """
    ╔════════════════════════════════════╗
    ║    🏚  LIMANSK RUINS               ║
    ║                                    ║
    ║    ▓▓▓       ▓▓▓       ▓▓▓         ║
    ║    ▓ ▓       ▓ ▓       ▓ ▓         ║
    ║   ▓▓▓▓▓     ▓▓▓▓▓     ▓▓▓▓▓        ║
    ║                                    ║
    ║   [Destroyed Industrial Zone]      ║
    ║   [High Radiation Warning]         ║
    ╚════════════════════════════════════╝
    """,

    'red_forest': """
    ♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠
    ♠  RED FOREST - ANOMALY FIELD       ♠
    ♠                                   ♠
    ♠  [T]  ***  [T]  !!!  [T]  ***     ♠
    ♠    ***  [T]  !!!  [T]  ***  [T]   ♠
    ♠  [T]  !!!  [T]  ***  [T]  !!!     ♠
    ♠                                   ♠
    ♠  [Extreme Radiation - Deadly]     ♠
    ♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠♠
    """,

    'cordon': """
    ╔═══════════════════════════════════════╗
    ║        CORDON BASE CAMP               ║
    ║                                       ║
    ║    [=] [=]      [##]    [=] [=]       ║
    ║                                       ║
    ║       ===  MAIN GATE  ===             ║
    ║                                       ║
    ║  [Starting Zone - Relatively Safe]    ║
    ╚═══════════════════════════════════════╝
    """,

    'base': """
    ╔═══════════════════════════════════════╗
    ║        COMMAND BASE ALPHA             ║
    ║                                       ║
    ║  [LAB] [DEPOT] [BARRACKS] [COMMS]     ║
    ║                                       ║
    ║   Level: {lvl:<3}  Defense: {def_:<3} ║
    ║   Production: {prod:<3} supplies/day  ║
    ╚═══════════════════════════════════════╝
    """,

    'combat': """
    ╔═══════════════════════════════════════════╗
    ║         ** COMBAT IN PROGRESS **          ║
    ║  [You] >>>>>>>>>>>>>>> [!!!] <<< [Enemy]  ║
    ╚═══════════════════════════════════════════╝
    """
}

# ==================== GAME DATA ====================

RANKS = [
    "Private", "Corporal", "Sergeant", "Lieutenant",
    "Captain", "Major", "Colonel", "General"
]

FACTIONS = {
    'duty':     {'name': 'Duty',     'relationship': 87,  'color': 'red',
                 'description': 'Military faction focused on containing The Zone'},
    'freedom':  {'name': 'Freedom',  'relationship': 10,  'color': 'green',
                 'description': 'Anarchist stalkers seeking Zone freedom'},
    'loners':   {'name': 'Loners',   'relationship': 40,  'color': 'yellow',
                 'description': 'Independent stalkers'},
    'military': {'name': 'Military', 'relationship': 100, 'color': 'blue',
                 'description': 'Ukrainian Armed Forces'},
    'bandits':  {'name': 'Bandits',  'relationship': 0,   'color': 'magenta',
                 'description': 'Hostile criminals'},
    'monolith': {'name': 'Monolith', 'relationship': 0,   'color': 'cyan',
                 'description': 'Fanatic cultists'},
}

# === NEW: WEATHER SYSTEM ===
# Each weather has: combat_modifier (multiplier for player), enemy_modifier, description
WEATHER_DATA = {
    'Clear':            {'player_mod': 1.0,  'enemy_mod': 1.0,  'heli_ok': True,
                         'desc': 'Ideal combat conditions.',
                         'icon': '[*]'},
    'Cloudy':           {'player_mod': 0.95, 'enemy_mod': 0.95, 'heli_ok': True,
                         'desc': 'Slight visibility reduction.',
                         'icon': '[~]'},
    'Rainy':            {'player_mod': 0.85, 'enemy_mod': 0.80, 'heli_ok': True,
                         'desc': 'Rain reduces enemy morale more than yours.',
                         'icon': '[,]'},
    'Foggy':            {'player_mod': 0.75, 'enemy_mod': 0.65, 'heli_ok': False,
                         'desc': 'Low visibility hurts enemies more. Helicopters grounded!',
                         'icon': '[?]'},
    'Storm':            {'player_mod': 0.70, 'enemy_mod': 0.70, 'heli_ok': False,
                         'desc': 'Heavy storm. All air assets grounded!',
                         'icon': '[Z]'},
    'Emission Warning': {'player_mod': 0.60, 'enemy_mod': 0.50, 'heli_ok': False,
                         'desc': 'BLOWOUT INCOMING! Everyone takes damage after combat!',
                         'icon': '[!]'},
}

# === NEW: ARTIFACT DATABASE ===
ARTIFACT_DATABASE = {
    'Flash':        {'rarity': 'Common',    'buff': 'combat',   'value': 0.05,
                     'desc': 'Slightly increases combat effectiveness.'},
    'Stone Flower': {'rarity': 'Common',    'buff': 'supplies', 'value': 50,
                     'desc': 'Generates extra supplies when discovered.'},
    'Meat Chunk':   {'rarity': 'Uncommon',  'buff': 'morale',   'value': 10,
                     'desc': 'Boosts troop morale significantly.'},
    'Soul':         {'rarity': 'Uncommon',  'buff': 'combat',   'value': 0.10,
                     'desc': 'Noticeably boosts combat power.'},
    'Compass':      {'rarity': 'Rare',      'buff': 'combat',   'value': 0.15,
                     'desc': 'Major combat effectiveness boost.'},
    'Crystal':      {'rarity': 'Rare',      'buff': 'supplies', 'value': 200,
                     'desc': 'Generates large amount of supplies.'},
    'Gravi':        {'rarity': 'Epic',      'buff': 'combat',   'value': 0.25,
                     'desc': 'Legendary artifact. Massive combat power boost!'},
    'Nightstar':    {'rarity': 'Epic',      'buff': 'morale',   'value': 25,
                     'desc': 'Fills troops with unbreakable resolve!'},
}

RARITY_COLOR = {'Common': 'white', 'Uncommon': 'green', 'Rare': 'blue',
                'Epic': 'magenta'}

# === NEW: RADIO MESSAGES (lore flavor) ===
RADIO_MESSAGES = [
    "...'zzzt'... Echo base, this is Vega. Anomalies shifting north... copy?",
    "...Lost contact with Bravo team near Garbage sector... last known position...",
    "...Artifact detected in grid 7-Alpha. Proceed with caution. Over.",
    "...This is Sidorovich. I need those documents. Payment is waiting... out.",
    "...Zone is angry today. Blowout forecast in 6 hours. Seek shelter... 'krzzzt'...",
    "...They say the Wish Granter is real. I've seen three men die trying to reach it...",
    "...DUTY patrol reporting. Grid 4-Bravo clear of hostiles. Moving to checkpoint...",
    "...Freedom command here. The Zone must be free! Join us, brothers!",
    "...Unknown transmission... 'The monolith calls... come... come...'...",
    "...Rookie spotted something big near the swamps. Something very big...",
    "...Trade caravan ETA 2 hours. Cordon checkpoint. Bring caps, not guns.",
    "...'kzzzt'... marker placed... artifact at coordinates... 'kzzzt'... lost signal...",
    "...Major, this is Ghost. Target acquired. Awaiting your order to engage.",
    "...Zone whispers strange things at night. Do not listen. Do NOT listen.",
    "...Strelok was here. Strelok is gone. What Strelok found... is best forgotten.",
]

# === NEW: BLACK MARKET ITEMS ===
BLACK_MARKET_ITEMS = [
    {'name': 'Military Rations x50',   'type': 'supplies', 'amount': 500,  'cost': 350,
     'desc': 'High-quality rations to replenish forces.'},
    {'name': 'Ammo Cache',             'type': 'combat',   'amount': 0.10, 'cost': 500,
     'desc': '+10% combat power for next 3 missions.'},
    {'name': 'Medkit Bundle x20',      'type': 'morale',   'amount': 15,   'cost': 300,
     'desc': 'Restores troop morale.'},
    {'name': 'Anti-Rad Drug x10',      'type': 'radiation','amount': -30,  'cost': 250,
     'desc': 'Reduces accumulated radiation.'},
    {'name': 'Scout Report',           'type': 'intel',    'amount': 1,    'cost': 200,
     'desc': 'Reveals enemy strength in next mission.'},
    {'name': 'Infantry Reinforcement', 'type': 'units',    'amount': 20,   'cost': 800,
     'desc': '20 battle-hardened stalkers join your forces.'},
    {'name': 'Repair Kit',             'type': 'repair',   'amount': 1,    'cost': 400,
     'desc': 'Repairs 1 damaged tank/APC to full.'},
    {'name': 'Artifact Detector',      'type': 'artifact', 'amount': 1,    'cost': 600,
     'desc': 'Guarantees finding an artifact next exploration.'},
]

# === NEW: BASE UPGRADES ===
BASE_UPGRADES = {
    'barracks':  {'name': 'Barracks',         'level': 0, 'max': 3, 'cost': [500, 1000, 2000],
                  'effect': 'Increases max infantry morale and veteran gain speed.'},
    'depot':     {'name': 'Supply Depot',     'level': 0, 'max': 3, 'cost': [400, 800, 1600],
                  'effect': 'Increases daily supplies production.'},
    'lab':       {'name': 'Research Lab',     'level': 0, 'max': 3, 'cost': [600, 1200, 2400],
                  'effect': 'Improves artifact analysis and combat tech.'},
    'comms':     {'name': 'Comms Tower',      'level': 0, 'max': 3, 'cost': [300, 600, 1200],
                  'effect': 'Improves faction relations and intel.'},
    'defense':   {'name': 'Defense Systems',  'level': 0, 'max': 3, 'cost': [700, 1400, 2800],
                  'effect': 'Reduces casualties from random events.'},
}

RANDOM_EVENTS = [
    {'name': 'Artifact Discovery',    'desc': 'Scouts found a valuable artifact!',
     'effect': 'artifact',       'icon': '[*]'},
    {'name': 'Stalker Trade',         'desc': 'A friendly stalker offers to trade supplies.',
     'effect': 'supplies',       'icon': '[$]'},
    {'name': 'Emission Blowout',      'desc': 'Blowout incoming! Take cover immediately!',
     'effect': 'casualties',     'icon': '[!]'},
    {'name': 'Anomaly Shift',         'desc': 'Anomalies moved. New paths opened.',
     'effect': 'exploration',    'icon': '[~]'},
    {'name': 'Patrol Joins',          'desc': 'Friendly patrol joins your forces temporarily.',
     'effect': 'reinforcement',  'icon': '[+]'},
    {'name': 'Bandit Ambush',         'desc': 'Bandits ambush your convoy!',
     'effect': 'combat',         'icon': '[x]'},
    {'name': 'Mutant Migration',      'desc': 'Mutant pack spotted. Perimeter alert!',
     'effect': 'threat',         'icon': '[M]'},
    {'name': 'Deserted Cache',        'desc': 'Old military cache discovered.',
     'effect': 'cache',          'icon': '[C]'},
    {'name': 'Stalker Defection',     'desc': 'A skilled stalker wants to join your command.',
     'effect': 'veteran',        'icon': '[V]'},
    {'name': 'Supply Drop',           'desc': 'Military HQ sends emergency supply drop.',
     'effect': 'airdrop',        'icon': '[D]'},
]

# ==================== CLASSES ====================

class Unit:
    def __init__(self, unit_type: str, count: int, strength: int, cost: int):
        self.type = unit_type
        self.count = count
        self.strength = strength
        self.cost = cost
        self.veterancy = 0
        self.max_count = count * 3  # max cap

    def get_total_strength(self, morale_mod: float = 1.0) -> float:
        vet_bonus = 1 + self.veterancy * 0.1
        return self.count * self.strength * vet_bonus * morale_mod

    def add_experience(self, exp: int):
        self.veterancy = min(10, self.veterancy + exp)


class Artifact:
    def __init__(self, name: str):
        data = ARTIFACT_DATABASE.get(name, ARTIFACT_DATABASE['Flash'])
        self.name = name
        self.rarity = data['rarity']
        self.buff = data['buff']
        self.value = data['value']
        self.desc = data['desc']
        self.equipped = False

    def __str__(self):
        return f"{self.name} ({self.rarity}) - {self.desc}"


class Base:
    """NEW: Fully implemented base management"""
    def __init__(self):
        self.upgrades = {k: dict(v) for k, v in BASE_UPGRADES.items()}
        self.level = 1

    def get_daily_supplies(self) -> int:
        depot_level = self.upgrades['depot']['level']
        return 50 + depot_level * 75  # 50, 125, 200, 275 per day

    def get_defense_reduction(self) -> float:
        """Reduce event casualties"""
        return self.upgrades['defense']['level'] * 0.10

    def get_lab_combat_bonus(self) -> float:
        return self.upgrades['lab']['level'] * 0.05

    def get_comms_relation_bonus(self) -> int:
        return self.upgrades['comms']['level'] * 5

    def upgrade_building(self, key: str, supplies: int) -> Tuple[bool, str]:
        upgrade = self.upgrades[key]
        level = upgrade['level']
        if level >= upgrade['max']:
            return False, "Already at maximum level!"
        cost = upgrade['cost'][level]
        if supplies < cost:
            return False, f"Need {cost} supplies. You have {supplies}."
        return True, str(cost)

    def total_level(self) -> int:
        return sum(v['level'] for v in self.upgrades.values())


class Player:
    def __init__(self, name: str):
        self.name = name
        self.rank = 0
        self.experience = 0
        self.reputation = 50
        self.supplies = 210000
        self.morale = 80           # NEW: 0-100 morale
        self.radiation = 0         # NEW: 0-100 radiation accumulation
        self.combat_buff_turns = 0 # NEW: temp combat buff from shop
        self.combat_buff_value = 0.0
        self.intel_active = False  # NEW: scout report intel
        self.units = {
            'infantry':    Unit('Infantry',    50, 10,  50),
            'tanks':       Unit('Tanks',        3, 100, 500),
            'apc':         Unit('APC',          5, 50,  300),
            'helicopters': Unit('Helicopters',  2, 150, 800),
        }
        self.artifacts: List[Artifact] = []
        self.inventory: List[str] = []
        self.missions_completed = 0
        self.base = Base()
        self.journal: List[str] = []  # NEW: Commander Journal

    def get_rank_name(self) -> str:
        return RANKS[min(self.rank, len(RANKS) - 1)]

    def get_morale_modifier(self) -> float:
        """Morale affects combat strength"""
        if self.morale >= 80: return 1.15
        if self.morale >= 60: return 1.0
        if self.morale >= 40: return 0.85
        if self.morale >= 20: return 0.70
        return 0.55

    def get_artifact_combat_bonus(self) -> float:
        bonus = 0.0
        for a in self.artifacts:
            if a.buff == 'combat':
                bonus += a.value
        return bonus

    def get_total_strength(self, weather: str = 'Clear') -> float:
        morale_mod = self.get_morale_modifier()
        weather_info = WEATHER_DATA.get(weather, WEATHER_DATA['Clear'])

        total = 0.0
        for unit_type, unit in self.units.items():
            strength = unit.get_total_strength(morale_mod)
            # Helicopters grounded in bad weather
            if unit_type == 'helicopters' and not weather_info['heli_ok']:
                strength = 0
            total += strength

        # Apply weather modifier
        total *= weather_info['player_mod']
        # Apply base lab bonus
        total *= (1 + self.base.get_lab_combat_bonus())
        # Apply artifact bonus
        total *= (1 + self.get_artifact_combat_bonus())
        # Apply temporary combat buff
        if self.combat_buff_turns > 0:
            total *= (1 + self.combat_buff_value)
        return total

    def add_experience(self, exp: int) -> bool:
        self.experience += exp
        new_rank = min(self.experience // 1000, len(RANKS) - 1)
        if new_rank > self.rank:
            self.rank = new_rank
            return True
        return False

    def add_morale(self, amount: int):
        self.morale = max(0, min(100, self.morale + amount))

    def add_radiation(self, amount: int):
        self.radiation = max(0, min(100, self.radiation + amount))

    def buy_units(self, unit_type: str, count: int) -> bool:
        if unit_type in self.units:
            unit = self.units[unit_type]
            total_cost = unit.cost * count
            if self.supplies >= total_cost:
                self.supplies -= total_cost
                unit.count += count
                return True
        return False

    def log(self, entry: str):
        """NEW: Add entry to journal"""
        timestamp = f"Day {getattr(self, '_game_day', '?')}"
        self.journal.append(f"[{timestamp}] {entry}")
        if len(self.journal) > 50:
            self.journal.pop(0)


class Mission:
    def __init__(self, name, description, location, difficulty,
                 enemies, rewards, faction=None):
        self.name = name
        self.description = description
        self.location = location
        self.difficulty = difficulty
        self.enemies = enemies
        self.rewards = rewards
        self.faction = faction  # NEW: faction mission
        self.completed = False
        self.failed = False
        self.retry_count = 0    # NEW: retry tracking


class Game:
    def __init__(self):
        self.player: Optional[Player] = None
        self.locations: Dict = {}
        self.missions: List[Mission] = []
        self.current_day = 1
        self.weather = 'Clear'
        self.time_of_day = 'Day'
        self.factions = {k: dict(v) for k, v in FACTIONS.items()}
        self.game_over = False
        self.victory = False
        self.last_radio = ""
        self.market_rotation = 0  # black market rotates every 3 days
        self.initialize_world()

    def initialize_world(self):
        from collections import namedtuple
        Location = namedtuple('Location', ['name', 'description', 'ascii_art',
                                           'danger_level', 'radiation_per_day'])
        self.locations = {
            'cordon':     Location('Cordon',     'Starting zone - military checkpoint',
                                   ASCII_ART['cordon'],    1, 0),
            'pripyat':    Location('Pripyat',    'Abandoned city near reactor',
                                   ASCII_ART['pripyat'],   5, 5),
            'limansk':    Location('Limansk',    'Destroyed industrial town',
                                   ASCII_ART['limansk'],   7, 10),
            'red_forest': Location('Red Forest', 'Highly anomalous forest area',
                                   ASCII_ART['red_forest'],9, 20),
        }
        self.create_missions()

    def create_missions(self):
        self.missions = [
            # Main missions
            Mission('Secure Cordon Checkpoint',
                    'Clear the checkpoint area of bandits and establish control.',
                    'cordon', 2,
                    {'Bandits': 30, 'Wild Dogs': 10},
                    {'experience': 500, 'supplies': 300, 'reputation': 10}),
            Mission('Pripyat Reconnaissance',
                    'Scout Pripyat city and report enemy positions.',
                    'pripyat', 5,
                    {'Zombies': 50, 'Mutants': 20, 'Bandits': 15},
                    {'experience': 1000, 'supplies': 600, 'reputation': 20}),
            Mission('Limansk Liberation',
                    'Retake the industrial district from Monolith forces.',
                    'limansk', 7,
                    {'Monolith': 40, 'Mutants': 30, 'Controllers': 5},
                    {'experience': 1500, 'supplies': 1000, 'reputation': 30}),
            Mission('Red Forest Incursion',
                    'Penetrate the most dangerous zone and eliminate threats.',
                    'red_forest', 9,
                    {'Pseudogiants': 3, 'Bloodsuckers': 15, 'Monolith': 25},
                    {'experience': 2000, 'supplies': 1500, 'reputation': 50}),
            Mission('Final Strike: Monolith HQ',
                    'Assault and destroy the Monolith headquarters. End this.',
                    'red_forest', 10,
                    {'Monolith Elite': 50, 'Pseudogiants': 5, 'Controllers': 3},
                    {'experience': 3000, 'supplies': 2000, 'reputation': 100}),
            # NEW: Faction missions
            Mission('Duty: Hold the Line',
                    'Duty requests help defending their checkpoint from Freedom attacks.',
                    'cordon', 4,
                    {'Freedom Raiders': 35, 'Snipers': 8},
                    {'experience': 700, 'supplies': 400, 'reputation': 15},
                    faction='duty'),
            Mission('Loners: Missing Stalkers',
                    'Locate and rescue 5 missing stalkers in Pripyat.',
                    'pripyat', 6,
                    {'Zombies': 30, 'Bloodsuckers': 5},
                    {'experience': 900, 'supplies': 500, 'reputation': 20},
                    faction='loners'),
            Mission('Military: Secure Research Data',
                    'Retrieve classified research data from abandoned lab.',
                    'limansk', 8,
                    {'Monolith Scientists': 20, 'Mutants': 15, 'Traps': 5},
                    {'experience': 1200, 'supplies': 800, 'reputation': 25},
                    faction='military'),
        ]

    # ==================== MAIN FLOW ====================

    def start(self):
        clear_screen()
        print(color(ASCII_ART['title'], 'cyan'))
        print_slow("\n[INITIALIZING STALKER COMMAND SYSTEM v2.0...]", 0.03)
        time.sleep(0.8)
        self.main_menu()

    def main_menu(self):
        while True:
            clear_screen()
            print(color(ASCII_ART['title'], 'cyan'))
            print_divider()
            print(color("                    MAIN MENU", 'bold'))
            print_divider()
            print("\n  1. New Game")
            print("  2. Load Game")
            print("  3. Credits")
            print("  4. Exit")
            choice = get_choice("\n[>] Select option: ", 1, 4)
            if choice == 1: self.new_game()
            elif choice == 2: self.load_game()
            elif choice == 3: self.show_credits()
            elif choice == 4:
                print(color("\n[!] Good hunting, Stalker!\n", 'yellow'))
                sys.exit(0)

    def new_game(self):
        clear_screen()
        print_divider()
        print(color("                  NEW GAME", 'bold'))
        print_divider()
        name = input("\n[>] Enter Commander name: ").strip() or "Commander"
        self.player = Player(name)
        self.player._game_day = self.current_day
        self.show_intro()
        self.game_loop()

    def show_intro(self):
        clear_screen()
        print_divider()
        print(color("                MISSION BRIEFING", 'bold'))
        print_divider()
        intro = f"""
[CLASSIFIED - EYES ONLY]

Commander {self.player.name},

The Chernobyl Exclusion Zone has become dangerously unstable.
Hostile factions, mutants, and anomalies threaten regional security.

You have been appointed to lead Special Task Force ALPHA with
one ultimate objective: SECURE THE ZONE.

Your initial forces:
  Infantry    : 50 soldiers
  Tanks       : 3 main battle tanks
  APC         : 5 armored carriers
  Helicopters : 2 attack helicopters

New protocols in effect:
  [+] Artifact Collection Program   - artifacts provide real combat buffs
  [+] Base Development Program      - upgrade your command base
  [+] Faction Relations Program     - complete faction quests for rewards
  [+] Field Intelligence System     - weather and radiation affect operations
  [+] Black Market Access           - purchase special items and reinforcements

Remember: In The Zone, nothing is certain except uncertainty.

Good hunting, Commander.

[END BRIEFING]
        """
        print_slow(intro, 0.015)
        press_enter()

    def game_loop(self):
        while not self.game_over and not self.victory:
            self.player._game_day = self.current_day
            self.advance_time()
            self.apply_daily_effects()
            self.trigger_random_event()

            # Check victory
            main_missions = [m for m in self.missions if m.faction is None]
            if all(m.completed for m in main_missions):
                self.victory = True
                break

            # Check defeat
            if self.player.get_total_strength() < 50:
                print(color("\n[CRITICAL] Forces depleted! Cannot continue operations!", 'red'))
                self.game_over = True
                break

            clear_screen()
            self.show_hud()
            self.show_command_menu()

        if self.victory:   self.show_victory()
        elif self.game_over: self.show_defeat()

    def show_command_menu(self):
        print_divider()
        print(color("                COMMAND CENTER", 'bold'))
        print_divider()
        print(f"\n  1. View Missions          (available: {len([m for m in self.missions if not m.completed and not m.failed])})")
        print(f"  2. Manage Forces")
        print(f"  3. View Locations")
        print(f"  4. Artifact Collection    (held: {len(self.player.artifacts)})")
        print(f"  5. Faction Relations")
        print(f"  6. Base Management        (level {self.player.base.total_level()})")
        print(f"  7. Black Market           (refreshes every 3 days)")
        print(f"  8. Commander Journal      ({len(self.player.journal)} entries)")
        print(f"  9. Listen to Radio")
        print(f" 10. Save Game")
        print(f" 11. Main Menu")

        choice = get_choice("\n[>] Select action: ", 1, 11)
        actions = {
            1: self.view_missions,
            2: self.manage_forces,
            3: self.view_locations,
            4: self.view_artifacts,
            5: self.view_factions,
            6: self.base_management,
            7: self.black_market,
            8: self.view_journal,
            9: self.listen_radio,
            10: self.save_game,
            11: lambda: None,
        }
        if choice == 11: return
        actions[choice]()

    # ==================== HUD ====================

    def show_hud(self):
        weather_info = WEATHER_DATA.get(self.weather, WEATHER_DATA['Clear'])
        morale_bar = self._make_bar(self.player.morale, 100, 20)
        rad_bar    = self._make_bar(self.player.radiation, 100, 20, danger=True)

        print_divider()
        print(color(f"  Commander: {self.player.name}  |  Rank: {self.player.get_rank_name()}  |  Day: {self.current_day}", 'bold'))
        print(f"  Time: {self.time_of_day}  |  Weather: {weather_info['icon']} {color(self.weather, 'cyan')}  |  {color(weather_info['desc'], 'gray')}")
        print(f"  EXP: {self.player.experience}  |  Rep: {self.player.reputation}  |  Supplies: {color(str(self.player.supplies), 'yellow')}")
        print(f"  Morale:    {morale_bar} {self.player.morale}/100  ({self._morale_label()})")
        print(f"  Radiation: {rad_bar} {self.player.radiation}/100")
        print_divider('-')
        print(f"  Infantry: {self.player.units['infantry'].count}  |  "
              f"Tanks: {self.player.units['tanks'].count}  |  "
              f"APC: {self.player.units['apc'].count}  |  "
              f"Heli: {self.player.units['helicopters'].count}")
        strength = self.player.get_total_strength(self.weather)
        print(f"  Combat Strength: {color(f'{strength:.0f}', 'green')}  "
              f"(Morale mod: x{self.player.get_morale_modifier():.2f}  |  "
              f"Artifact bonus: +{self.player.get_artifact_combat_bonus()*100:.0f}%)")
        if self.player.combat_buff_turns > 0:
            print(color(f"  [BUFF ACTIVE] +{self.player.combat_buff_value*100:.0f}% combat for {self.player.combat_buff_turns} more mission(s)", 'green'))
        print_divider()

    def _make_bar(self, value, max_val, width, danger=False):
        filled = int((value / max_val) * width)
        bar = '█' * filled + '░' * (width - filled)
        c = 'red' if danger and value > 50 else ('yellow' if value < 30 else 'green')
        return f"[{color(bar, c)}]"

    def _morale_label(self):
        m = self.player.morale
        if m >= 80: return color("EXCELLENT", 'green')
        if m >= 60: return color("GOOD", 'cyan')
        if m >= 40: return color("FAIR", 'yellow')
        if m >= 20: return color("LOW", 'orange')
        return color("CRITICAL", 'red')

    # ==================== DAILY EFFECTS ====================

    def apply_daily_effects(self):
        """NEW: Apply daily passive effects"""
        # Base supply production
        daily_prod = self.player.base.get_daily_supplies()
        self.player.supplies += daily_prod

        # Radiation decay (natural)
        self.player.add_radiation(-2)

        # Morale passive recovery
        self.player.add_morale(3)

        # Morale drops if radiation is high
        if self.player.radiation > 70:
            self.player.add_morale(-10)
            self.player.log("High radiation exposure is affecting troop morale.")

        # Radiation hurts units if critical
        if self.player.radiation >= 90:
            for unit in self.player.units.values():
                lost = max(1, int(unit.count * 0.03))
                unit.count = max(0, unit.count - lost)
            self.player.log("CRITICAL RADIATION: Troops taking casualties from radiation exposure!")

        # Decay temp combat buff (decays per mission, not per day)
        if self.player.combat_buff_turns > 0:
            pass  # handled in mission_success

        # Comms bonus: slowly improve faction relations
        comms_bonus = self.player.base.get_comms_relation_bonus()
        if comms_bonus > 0 and self.current_day % 3 == 0:
            for f in ['duty', 'loners', 'freedom']:
                self.factions[f]['relationship'] = min(
                    100, self.factions[f]['relationship'] + 1)

    # ==================== MISSIONS ====================

    def view_missions(self):
        clear_screen()
        print_divider()
        print(color("            AVAILABLE MISSIONS", 'bold'))
        print_divider()

        available = [m for m in self.missions if not m.completed and not m.failed]
        completed = [m for m in self.missions if m.completed]

        if not available:
            print(color("\n[!] No missions currently available.", 'yellow'))
            press_enter()
            return

        for i, m in enumerate(available, 1):
            faction_tag = f" [{color(m.faction.upper(), 'cyan')}]" if m.faction else ""
            retry_tag = f" (Retried: {m.retry_count}x)" if m.retry_count > 0 else ""
            print(f"\n  {color(str(i), 'bold')}. {m.name}{faction_tag}{retry_tag}")
            print(f"     Location   : {m.location.upper()}")
            print(f"     Difficulty : {color('★' * m.difficulty + '☆' * (10 - m.difficulty), 'yellow')}")
            print(f"     Description: {m.description}")
            print(f"     Enemies    : {', '.join(f'{k}:{v}' for k, v in m.enemies.items())}")
            rew_str = ', '.join(f"{k}:+{v}" for k, v in m.rewards.items())
            print(f"     Rewards    : {color(rew_str, 'green')}")

        print(f"\n  {len(available)+1}. Return")
        if completed:
            print(f"\n  {color(f'Completed: {len(completed)}/{len(self.missions)}', 'gray')}")

        choice = get_choice("\n[>] Select mission: ", 1, len(available) + 1)
        if choice <= len(available):
            self.execute_mission(available[choice - 1])

    def execute_mission(self, mission: Mission):
        clear_screen()
        loc = self.locations.get(mission.location)
        print(loc.ascii_art if loc else "")
        print_divider()
        print(color(f"  MISSION: {mission.name}", 'bold'))
        print_divider()
        print(f"\n  {mission.description}")

        # Show weather warning
        w = WEATHER_DATA[self.weather]
        print(f"\n  [WEATHER] {self.weather} {WEATHER_DATA[self.weather]['icon']}")
        print(f"  Effect: {color(w['desc'], 'cyan')}")
        if not w['heli_ok']:
            print(color("  [WARNING] Helicopters are GROUNDED in this weather!", 'red'))

        # Show radiation warning
        if loc and loc.radiation_per_day > 0:
            print(color(f"  [RADIATION] This zone emits {loc.radiation_per_day} RAD/operation!", 'yellow'))

        # Intel preview if active
        if self.player.intel_active:
            enemy_str = sum(mission.enemies.values()) * (mission.difficulty * 10)
            print(color(f"\n  [INTEL ACTIVE] Estimated enemy strength: ~{enemy_str:.0f}", 'green'))
            self.player.intel_active = False

        print(f"\n  [YOUR FORCES]")
        strength = self.player.get_total_strength(self.weather)
        print(f"  Infantry: {self.player.units['infantry'].count}  Tanks: {self.player.units['tanks'].count}  "
              f"APC: {self.player.units['apc'].count}  Heli: {self.player.units['helicopters'].count}")
        print(f"  Effective Strength: {color(f'{strength:.0f}', 'green')}")

        print_divider('-')
        print("  1. Direct Assault          (standard)")
        print("  2. Tactical Approach       (-200 supplies, +30% strength)")
        print("  3. Stealth Operation       (fewer casualties, -20% strength)")
        print("  4. Call Air Support        (-1 helicopter use, +helicopter strength x2)")
        print("  5. Abort Mission")

        choice = get_choice("\n[>] Select strategy: ", 1, 5)
        if choice == 5: return
        self.resolve_combat(mission, choice)

    def resolve_combat(self, mission: Mission, strategy: int):
        clear_screen()
        print(color(ASCII_ART['combat'], 'yellow'))
        print_divider()
        print(color("         BATTLE IN PROGRESS", 'bold'))
        print_divider()

        player_strength = self.player.get_total_strength(self.weather)
        enemy_strength = sum(mission.enemies.values()) * (mission.difficulty * 10)

        # Apply enemy weather modifier
        w_info = WEATHER_DATA[self.weather]
        enemy_strength *= w_info['enemy_mod']

        strategy_label = ""
        if strategy == 2:  # Tactical
            if self.player.supplies >= 200:
                self.player.supplies -= 200
                player_strength *= 1.30
                strategy_label = color("[TACTICAL] Advanced planning grants +30% combat power!", 'green')
            else:
                strategy_label = color("[FALLBACK] Insufficient supplies! Switching to direct assault.", 'red')
        elif strategy == 3:  # Stealth
            player_strength *= 0.80
            strategy_label = color("[STEALTH] Covert approach. Lower strength, fewer casualties.", 'cyan')
        elif strategy == 4:  # Air support
            if self.player.units['helicopters'].count > 0 and w_info['heli_ok']:
                heli_unit = self.player.units['helicopters']
                extra = heli_unit.count * heli_unit.strength * 1.0  # double heli contrib
                player_strength += extra
                strategy_label = color("[AIR SUPPORT] Attack helicopters engaged! Massive firepower!", 'magenta')
            elif not w_info['heli_ok']:
                strategy_label = color("[GROUNDED] Weather prevents air operations! Defaulting to direct assault.", 'red')
            else:
                strategy_label = color("[NO HELI] No helicopters available! Defaulting to direct assault.", 'red')

        if strategy_label:
            print(f"\n  {strategy_label}")

        # Random variance
        p_roll = random.uniform(0.85, 1.15)
        e_roll = random.uniform(0.85, 1.15)
        final_player = player_strength * p_roll
        final_enemy  = enemy_strength  * e_roll

        print(f"\n  [YOUR STRENGTH]  {color(f'{final_player:.0f}', 'green')}")
        print(f"  [ENEMY STRENGTH] {color(f'{final_enemy:.0f}', 'red')}")

        print("\n  [Engaging...]\n")
        for _ in range(3):
            time.sleep(0.4)
            print("  " + " ".join(random.choice(['>>>', '~~~', '!!!', '***', '---']) for _ in range(10)))

        # Apply location radiation
        loc = self.locations.get(mission.location)
        if loc and loc.radiation_per_day > 0:
            self.player.add_radiation(loc.radiation_per_day)
            print(color(f"\n  [RADIATION] +{loc.radiation_per_day} RAD absorbed during operation.", 'yellow'))

        if final_player > final_enemy:
            margin = (final_player - final_enemy) / final_enemy
            self.mission_success(mission, margin, strategy)
        else:
            margin = (final_enemy - final_player) / final_player
            self.mission_failure(mission, margin, strategy)

    def mission_success(self, mission: Mission, margin: float, strategy: int):
        print("\n" + "="*62)
        print(color("         ★  MISSION SUCCESS  ★", 'green'))
        print("="*62)

        mission.completed = True
        self.player.missions_completed += 1

        # Casualties
        cas_rate = 0.05 if strategy == 3 else max(0.05, 0.20 - margin * 0.10)
        cas_rate -= self.player.base.get_defense_reduction()
        casualties = {}
        for ut, unit in self.player.units.items():
            lost = int(unit.count * cas_rate)
            if lost > 0:
                unit.count = max(0, unit.count - lost)
                casualties[ut] = lost
                unit.add_experience(5)

        print(f"\n  [VICTORY] Enemy forces eliminated!")
        print(f"  [PERFORMANCE] Combat effectiveness: {(1 + margin) * 100:.1f}%")

        if casualties:
            print("\n  [CASUALTIES]")
            for ut, cnt in casualties.items():
                print(f"    {ut.title()}: -{cnt}")
        else:
            print(color("\n  [FLAWLESS] No casualties!", 'green'))

        # Rewards
        print("\n  [REWARDS]")
        for reward_type, amount in mission.rewards.items():
            if reward_type == 'experience':
                ranked_up = self.player.add_experience(amount)
                print(f"    Experience : +{amount}")
                if ranked_up:
                    print(color(f"  ★ PROMOTED TO {self.player.get_rank_name().upper()}!", 'yellow'))
            elif reward_type == 'supplies':
                self.player.supplies += amount
                print(f"    Supplies   : +{amount}")
            elif reward_type == 'reputation':
                self.player.reputation += amount
                print(f"    Reputation : +{amount}")

        # Faction relation improvement
        if mission.faction and mission.faction in self.factions:
            self.factions[mission.faction]['relationship'] = min(
                100, self.factions[mission.faction]['relationship'] + 15)
            print(color(f"  [FACTION] {mission.faction.upper()} relations +15!", 'cyan'))

        # Morale boost on success
        self.player.add_morale(10)
        print(f"  [MORALE] +10 (Now: {self.player.morale}/100)")

        # Emission blowout aftereffect
        if self.weather == 'Emission Warning':
            lost = int(self.player.units['infantry'].count * 0.08)
            self.player.units['infantry'].count -= lost
            print(color(f"\n  [EMISSION] Blowout after battle! -{lost} infantry to radiation!", 'red'))

        # Temp buff decay
        if self.player.combat_buff_turns > 0:
            self.player.combat_buff_turns -= 1

        self.player.log(f"Mission SUCCESS: {mission.name}. Casualties: {sum(casualties.values()) if casualties else 0}.")
        press_enter()

    def mission_failure(self, mission: Mission, margin: float, strategy: int):
        print("\n" + "="*62)
        print(color("         ✗  MISSION FAILED  ✗", 'red'))
        print("="*62)

        mission.failed = True

        cas_rate = min(0.45, 0.25 + margin * 0.15)
        cas_rate -= self.player.base.get_defense_reduction()
        casualties = {}
        for ut, unit in self.player.units.items():
            lost = int(unit.count * cas_rate)
            if lost > 0:
                unit.count = max(0, unit.count - lost)
                casualties[ut] = lost

        print("\n  [DEFEAT] Forced to retreat!")
        print(f"  [ANALYSIS] Enemy superiority: {(1 + margin) * 100:.1f}%")
        print("\n  [CASUALTIES]")
        for ut, cnt in casualties.items():
            print(f"    {ut.title()}: -{cnt}")

        self.player.reputation = max(0, self.player.reputation - 10)
        self.player.add_morale(-20)
        print(color(f"\n  [REPUTATION] -10 (Now: {self.player.reputation})", 'red'))
        print(color(f"  [MORALE] -20 (Now: {self.player.morale}/100)", 'red'))

        # NEW: Retry option
        retry_cost = 300 + mission.retry_count * 200
        print(f"\n  [RETRY OPTION] You can retry this mission for {color(str(retry_cost), 'yellow')} supplies.")
        print(f"  Your supplies: {self.player.supplies}")
        if self.player.supplies >= retry_cost:
            print("\n  1. Retry Mission  (costs supplies, resets mission)")
            print("  2. Abandon Mission")
            r = get_choice("\n[>] ", 1, 2)
            if r == 1:
                self.player.supplies -= retry_cost
                mission.failed = False
                mission.retry_count += 1
                print(color(f"\n  [RETRY] Mission reset. Supplies -{retry_cost}.", 'cyan'))
                self.player.log(f"Mission FAILED then retried: {mission.name}.")
                press_enter()
                return
        else:
            print(color("  [!] Not enough supplies to retry.", 'gray'))

        self.player.log(f"Mission FAILED: {mission.name}. Lost {sum(casualties.values())} troops.")
        press_enter()

    # ==================== RANDOM EVENTS ====================

    def trigger_random_event(self):
        """FIX: Single random check (was double before)"""
        if random.randint(1, 100) > 35:  # 35% chance per day - single check
            return

        event = random.choice(RANDOM_EVENTS)
        clear_screen()
        print_divider()
        print(color(f"  {event['icon']} RANDOM EVENT: {event['name']}", 'yellow'))
        print_divider()
        print(f"\n  {event['desc']}")

        defense_mod = 1 - self.player.base.get_defense_reduction()

        if event['effect'] == 'artifact':
            name = random.choice(list(ARTIFACT_DATABASE.keys()))
            art = Artifact(name)
            self.player.artifacts.append(art)
            print(color(f"\n  [FOUND] {art.name} ({art.rarity})", RARITY_COLOR[art.rarity]))
            print(f"  Effect: {art.desc}")
            if art.buff == 'supplies':
                self.player.supplies += int(art.value)
            self.player.log(f"Found artifact: {art.name} ({art.rarity})")

        elif event['effect'] == 'supplies':
            amt = random.randint(150, 400)
            self.player.supplies += amt
            print(color(f"\n  [TRADE] +{amt} Supplies", 'green'))

        elif event['effect'] == 'casualties':
            for unit in self.player.units.values():
                lost = int(unit.count * 0.06 * defense_mod)
                unit.count = max(0, unit.count - lost)
            self.player.add_radiation(15)
            print(color("\n  [EMISSION] All units hit! Radiation +15.", 'red'))
            self.player.log("Emission blowout event. Casualties and radiation damage.")

        elif event['effect'] == 'exploration':
            self.player.supplies += 100
            self.player.add_morale(5)
            print(color("\n  [DISCOVERY] New path found. +100 supplies, +5 morale.", 'green'))

        elif event['effect'] == 'reinforcement':
            n = random.randint(8, 20)
            self.player.units['infantry'].count += n
            self.player.add_morale(5)
            print(color(f"\n  [REINFORCEMENT] +{n} infantry joined!", 'green'))

        elif event['effect'] == 'combat':
            lost = int(random.randint(3, 10) * defense_mod)
            self.player.units['infantry'].count = max(0, self.player.units['infantry'].count - lost)
            self.player.add_morale(-5)
            print(color(f"\n  [AMBUSH] Repelled! -{lost} infantry.", 'red'))

        elif event['effect'] == 'threat':
            self.player.add_morale(-8)
            print(color("\n  [THREAT] Mutant pack sighted. Troops are shaken. -8 morale.", 'red'))

        elif event['effect'] == 'cache':
            supplies = random.randint(200, 500)
            self.player.supplies += supplies
            print(color(f"\n  [CACHE] Old military cache found! +{supplies} supplies!", 'green'))

        elif event['effect'] == 'veteran':
            for unit in self.player.units.values():
                unit.add_experience(2)
            print(color("\n  [VETERAN] Experienced stalker joins! All units +2 veterancy.", 'cyan'))

        elif event['effect'] == 'airdrop':
            amt = random.randint(300, 700)
            self.player.supplies += amt
            print(color(f"\n  [AIRDROP] HQ supply drop received! +{amt} supplies!", 'green'))

        press_enter()

    # ==================== MANAGE FORCES ====================

    def manage_forces(self):
        clear_screen()
        print_divider()
        print(color("         FORCE MANAGEMENT", 'bold'))
        print_divider()
        print(f"\n  Supplies: {color(str(self.player.supplies), 'yellow')}")
        print(f"\n  {'Unit':<14} {'Count':>6}  {'Strength':>9}  {'Vet':>4}  {'Cost':>6}")
        print("  " + "-"*48)
        for ut, unit in self.player.units.items():
            print(f"  {ut.title():<14} {unit.count:>6}  {unit.get_total_strength():>9.0f}  "
                  f"{unit.veterancy:>4}  {unit.cost:>6}")

        print("\n  1. Recruit Infantry        (50/unit)")
        print("  2. Purchase Tanks          (500/unit)")
        print("  3. Purchase APC            (300/unit)")
        print("  4. Purchase Helicopters    (800/unit)")
        print("  5. Train All Units         (-500 supplies, all vet +1)")
        print("  6. Return")

        choice = get_choice("\n[>] Select: ", 1, 6)
        if choice == 6: return

        if choice == 5:
            if self.player.supplies >= 500:
                self.player.supplies -= 500
                for unit in self.player.units.values():
                    unit.add_experience(1)
                print(color("\n  [TRAINING] All units +1 veterancy!", 'green'))
            else:
                print(color("\n  [!] Need 500 supplies.", 'red'))
            press_enter()
            return

        types = ['infantry', 'tanks', 'apc', 'helicopters']
        selected = types[choice - 1]
        unit = self.player.units[selected]
        print(f"\n  Cost: {unit.cost} per unit  |  You have: {self.player.supplies}")
        max_buy = self.player.supplies // unit.cost
        if max_buy == 0:
            print(color("  [!] Can't afford any!", 'red'))
            press_enter()
            return
        count = get_choice(f"  How many? (1-{min(max_buy, 99)}): ", 1, min(max_buy, 99))
        if self.player.buy_units(selected, count):
            print(color(f"\n  [RECRUITED] +{count} {selected}!", 'green'))
            self.player.log(f"Recruited {count} {selected}.")
        press_enter()

    # ==================== LOCATIONS ====================

    def view_locations(self):
        clear_screen()
        print_divider()
        print(color("           ZONE MAP", 'bold'))
        print_divider()
        locs = list(self.locations.items())
        for i, (key, loc) in enumerate(locs, 1):
            danger = color('☠' * loc.danger_level, 'red') if loc.danger_level >= 7 else \
                     color('☠' * loc.danger_level, 'yellow')
            print(f"\n  {i}. {color(loc.name, 'bold')}")
            print(f"     Danger  : {danger}")
            print(f"     Radiation: {loc.radiation_per_day} RAD/operation")
            print(f"     Info    : {loc.description}")
        print(f"\n  {len(locs)+1}. Return")
        choice = get_choice("\n[>] View location: ", 1, len(locs) + 1)
        if choice <= len(locs):
            clear_screen()
            print(locs[choice-1][1].ascii_art)
            press_enter()

    # ==================== ARTIFACTS ====================

    def view_artifacts(self):
        clear_screen()
        print_divider()
        print(color("     ARTIFACT COLLECTION", 'bold'))
        print_divider()

        if not self.player.artifacts:
            print(color("\n  No artifacts collected yet.", 'gray'))
            print("  Tip: Explore locations or wait for artifact discovery events.")
            press_enter()
            return

        total_combat = self.player.get_artifact_combat_bonus()
        print(f"\n  Total artifact combat bonus: {color(f'+{total_combat*100:.0f}%', 'green')}")
        print(f"\n  {'#':<3} {'Name':<14} {'Rarity':<10} {'Buff':<9} {'Value':<8} Description")
        print("  " + "-"*70)
        for i, art in enumerate(self.player.artifacts, 1):
            rc = RARITY_COLOR[art.rarity]
            val_str = f"+{art.value*100:.0f}%" if art.buff == 'combat' else f"+{art.value}"
            print(f"  {i:<3} {color(art.name, rc):<22} {art.rarity:<10} {art.buff:<9} "
                  f"{val_str:<8} {art.desc[:35]}")

        press_enter()

    # ==================== FACTIONS ====================

    def view_factions(self):
        clear_screen()
        print_divider()
        print(color("         FACTION RELATIONS", 'bold'))
        print_divider()
        for fid, data in self.factions.items():
            rel = data['relationship']
            status = ('Allied' if rel >= 75 else 'Friendly' if rel >= 50
                      else 'Neutral' if rel >= 25 else 'Hostile')
            bar = self._make_bar(rel, 100, 20)
            c = data.get('color', 'white')
            print(f"\n  {color(data['name'], c):<20} {bar} {rel}/100 ({status})")
            print(f"  {data['description']}")

        # Show faction missions available
        fact_missions = [m for m in self.missions if m.faction and not m.completed and not m.failed]
        if fact_missions:
            print(color("\n  [FACTION MISSIONS AVAILABLE]", 'cyan'))
            for m in fact_missions:
                print(f"  - {m.name} ({m.faction.upper()})")
        press_enter()

    # ==================== BASE MANAGEMENT (FULL) ====================

    def base_management(self):
        while True:
            clear_screen()
            base = self.player.base
            print_divider()
            print(color("         BASE MANAGEMENT", 'bold'))
            print_divider()
            print(f"\n  Supplies: {color(str(self.player.supplies), 'yellow')}")
            print(f"  Daily Production: {color(str(base.get_daily_supplies()), 'green')} supplies/day")
            print(f"  Lab Combat Bonus: +{base.get_lab_combat_bonus()*100:.0f}%")
            print(f"  Defense Reduction: -{base.get_defense_reduction()*100:.0f}% casualties from events")
            print(f"  Comms Relation Bonus: +{base.get_comms_relation_bonus()} rep/3 days")
            print_divider('-')
            print(f"\n  {'#':<3} {'Building':<18} {'Level':<7} {'Next Upgrade Cost':<20} Effect")
            print("  " + "-"*70)
            upgrades = list(base.upgrades.items())
            for i, (key, upg) in enumerate(upgrades, 1):
                lvl = upg['level']
                max_lvl = upg['max']
                if lvl < max_lvl:
                    cost = upg['cost'][lvl]
                    cost_str = color(str(cost), 'yellow')
                else:
                    cost_str = color("MAX", 'green')
                lvl_str = f"{lvl}/{max_lvl}"
                print(f"  {i:<3} {upg['name']:<18} {lvl_str:<7} {cost_str:<28} {upg['effect'][:35]}")

            print(f"\n  {len(upgrades)+1}. Return")
            choice = get_choice("\n[>] Upgrade building (or return): ", 1, len(upgrades) + 1)
            if choice == len(upgrades) + 1: break

            key, upg = upgrades[choice - 1]
            ok, msg = base.upgrade_building(key, self.player.supplies)
            if ok:
                cost = int(msg)
                self.player.supplies -= cost
                base.upgrades[key]['level'] += 1
                new_lvl = base.upgrades[key]['level']
                print(color(f"\n  [UPGRADED] {upg['name']} -> Level {new_lvl}!", 'green'))
                self.player.log(f"Upgraded {upg['name']} to level {new_lvl}.")
            else:
                print(color(f"\n  [!] {msg}", 'red'))
            press_enter()

    # ==================== BLACK MARKET ====================

    def black_market(self):
        clear_screen()
        print_divider()
        print(color("         BLACK MARKET", 'bold'))
        print(color("         ~ Sidorovich's Special Deals ~", 'gray'))
        print_divider()

        # Rotate stock every 3 days
        random.seed(self.current_day // 3)
        stock = random.sample(BLACK_MARKET_ITEMS, min(5, len(BLACK_MARKET_ITEMS)))
        random.seed()  # reset seed

        print(f"\n  Supplies: {color(str(self.player.supplies), 'yellow')}")
        print(f"  Stock refreshes every 3 days. (Day {self.current_day})")
        print(f"\n  {'#':<3} {'Item':<30} {'Cost':<8} Description")
        print("  " + "-"*65)
        for i, item in enumerate(stock, 1):
            print(f"  {i:<3} {item['name']:<30} {color(str(item['cost']), 'yellow'):<16} {item['desc']}")

        print(f"\n  {len(stock)+1}. Leave Market")
        choice = get_choice("\n[>] Buy item: ", 1, len(stock) + 1)
        if choice == len(stock) + 1: return

        item = stock[choice - 1]
        if self.player.supplies < item['cost']:
            print(color("\n  [!] Insufficient supplies.", 'red'))
            press_enter()
            return

        self.player.supplies -= item['cost']

        if item['type'] == 'supplies':
            self.player.supplies += item['amount']
            print(color(f"\n  [BOUGHT] +{item['amount']} supplies.", 'green'))
        elif item['type'] == 'morale':
            self.player.add_morale(item['amount'])
            print(color(f"\n  [BOUGHT] +{item['amount']} morale. Now: {self.player.morale}/100", 'green'))
        elif item['type'] == 'radiation':
            self.player.add_radiation(item['amount'])
            print(color(f"\n  [BOUGHT] Anti-rad drugs administered. Radiation: {self.player.radiation}/100", 'cyan'))
        elif item['type'] == 'combat':
            self.player.combat_buff_turns = 3
            self.player.combat_buff_value = item['amount']
            print(color(f"\n  [BOUGHT] +{item['amount']*100:.0f}% combat buff for next 3 missions!", 'green'))
        elif item['type'] == 'intel':
            self.player.intel_active = True
            print(color("\n  [BOUGHT] Intel report active. Enemy strength revealed in next mission.", 'green'))
        elif item['type'] == 'units':
            self.player.units['infantry'].count += item['amount']
            print(color(f"\n  [BOUGHT] +{item['amount']} experienced infantry recruited!", 'green'))
        elif item['type'] == 'repair':
            for ut in ['tanks', 'apc']:
                unit = self.player.units[ut]
                if unit.count < 5:
                    unit.count += 1
                    print(color(f"\n  [REPAIRED] 1 {ut} restored to service.", 'green'))
                    break
        elif item['type'] == 'artifact':
            name = random.choice(list(ARTIFACT_DATABASE.keys()))
            art = Artifact(name)
            self.player.artifacts.append(art)
            print(color(f"\n  [BOUGHT] Artifact '{art.name}' ({art.rarity}) acquired!", RARITY_COLOR[art.rarity]))

        self.player.log(f"Black market purchase: {item['name']} for {item['cost']} supplies.")
        press_enter()

    # ==================== JOURNAL ====================

    def view_journal(self):
        clear_screen()
        print_divider()
        print(color("     COMMANDER'S JOURNAL", 'bold'))
        print_divider()
        if not self.player.journal:
            print(color("\n  No journal entries yet.", 'gray'))
        else:
            for entry in self.player.journal[-20:]:  # show last 20
                print(f"  {entry}")
        press_enter()

    # ==================== RADIO ====================

    def listen_radio(self):
        clear_screen()
        print_divider()
        print(color("     ZONE RADIO - STATIC CHANNEL", 'bold'))
        print_divider()
        msg = random.choice(RADIO_MESSAGES)
        self.last_radio = msg
        print(f"\n  {color('[~radio static~]', 'gray')}\n")
        print_slow(f"  {msg}", 0.04)
        print(f"\n  {color('[~end of transmission~]', 'gray')}")
        press_enter()

    # ==================== TIME ====================

    def advance_time(self):
        self.current_day += 1
        times = ['Morning', 'Day', 'Evening', 'Night']
        self.time_of_day = random.choice(times)
        # Weather changes ~25% chance per day
        if random.randint(1, 100) <= 25:
            self.weather = random.choices(
                list(WEATHER_DATA.keys()),
                weights=[30, 25, 15, 10, 10, 10]
            )[0]

    # ==================== SAVE/LOAD ====================

    def save_game(self):
        clear_screen()
        print_divider()
        print(color("           SAVE GAME", 'bold'))
        print_divider()

        save_data = {
            'version': '2.0',
            'player_name': self.player.name,
            'rank': self.player.rank,
            'experience': self.player.experience,
            'reputation': self.player.reputation,
            'supplies': self.player.supplies,
            'morale': self.player.morale,
            'radiation': self.player.radiation,
            'missions_completed': self.player.missions_completed,
            'units': {k: {'count': v.count, 'veterancy': v.veterancy}
                      for k, v in self.player.units.items()},
            'artifacts': [{'name': a.name} for a in self.player.artifacts],
            'inventory': self.player.inventory,
            'journal': self.player.journal,
            'base_upgrades': {k: v['level'] for k, v in self.player.base.upgrades.items()},
            'current_day': self.current_day,
            'weather': self.weather,
            'completed_missions': [m.name for m in self.missions if m.completed],
            'failed_missions': [m.name for m in self.missions if m.failed],
            'factions': {k: v['relationship'] for k, v in self.factions.items()},
            'saved_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }

        filename = input("\n[>] Save name (Enter = 'stalker_save'): ").strip() or "stalker_save"
        try:
            with open(f"{filename}.json", 'w') as f:
                json.dump(save_data, f, indent=2)
            print(color(f"\n  [SAVED] {filename}.json", 'green'))
        except Exception as e:
            print(color(f"\n  [ERROR] {e}", 'red'))
        press_enter()

    def load_game(self):
        clear_screen()
        print_divider()
        print(color("           LOAD GAME", 'bold'))
        print_divider()
        filename = input("\n[>] Save name (Enter = 'stalker_save'): ").strip() or "stalker_save"
        try:
            with open(f"{filename}.json", 'r') as f:
                d = json.load(f)

            self.player = Player(d['player_name'])
            self.player.rank = d['rank']
            self.player.experience = d['experience']
            self.player.reputation = d['reputation']
            self.player.supplies = d['supplies']
            self.player.morale = d.get('morale', 80)
            self.player.radiation = d.get('radiation', 0)
            self.player.missions_completed = d['missions_completed']
            self.player.journal = d.get('journal', [])

            for ut, data in d['units'].items():
                if ut in self.player.units:
                    self.player.units[ut].count = data['count']
                    self.player.units[ut].veterancy = data['veterancy']

            self.player.artifacts = [Artifact(a['name']) for a in d.get('artifacts', [])]
            self.player.inventory = d.get('inventory', [])

            # Restore base
            for key, lvl in d.get('base_upgrades', {}).items():
                if key in self.player.base.upgrades:
                    self.player.base.upgrades[key]['level'] = lvl

            self.current_day = d['current_day']
            self.weather = d.get('weather', 'Clear')

            for mission in self.missions:
                if mission.name in d['completed_missions']:
                    mission.completed = True
                elif mission.name in d['failed_missions']:
                    mission.failed = True

            # Restore faction relations
            for fid, rel in d.get('factions', {}).items():
                if fid in self.factions:
                    self.factions[fid]['relationship'] = rel

            self.player._game_day = self.current_day
            saved_at = d.get('saved_at', 'Unknown')
            print(color(f"\n  [LOADED] Welcome back, Commander {self.player.name}!", 'green'))
            print(f"  Save from: {saved_at}")
            press_enter()
            self.game_loop()

        except FileNotFoundError:
            print(color(f"\n  [ERROR] Save file '{filename}.json' not found.", 'red'))
            press_enter()
        except Exception as e:
            print(color(f"\n  [ERROR] {e}", 'red'))
            press_enter()

    # ==================== END SCREENS ====================

    def show_victory(self):
        clear_screen()
        print(color("""
╔══════════════════════════════════════════════════╗
║          ★★★  ZONE SECURED  ★★★                 ║
║      The Exclusion Zone is under control.        ║
╚══════════════════════════════════════════════════╝
        """, 'green'))
        p = self.player
        print(f"""
  Commander {color(p.name, 'bold')} - Final Report
  ─────────────────────────────────────────
  Rank             : {p.get_rank_name()}
  Experience       : {p.experience}
  Missions Done    : {p.missions_completed}
  Reputation       : {p.reputation}
  Combat Strength  : {p.get_total_strength():.0f}
  Artifacts Found  : {len(p.artifacts)}
  Days in Zone     : {self.current_day}
  ─────────────────────────────────────────

  "The Zone is quiet... for now."
  Thank you for playing S.T.A.L.K.E.R COMMAND v2.0!
        """)
        press_enter()
        self.main_menu()

    def show_defeat(self):
        clear_screen()
        print(color("""
╔══════════════════════════════════════════════════╗
║         ✗  MISSION FAILED  ✗                     ║
║     Your forces have been overwhelmed.           ║
╚══════════════════════════════════════════════════╝
        """, 'red'))
        p = self.player
        print(f"""
  Commander {color(p.name, 'bold')} - Final Report
  ─────────────────────────────────────────
  Rank             : {p.get_rank_name()}
  Experience       : {p.experience}
  Missions Done    : {p.missions_completed}
  Days Survived    : {self.current_day}
  ─────────────────────────────────────────

  "In The Zone, death is always close."
        """)
        press_enter()
        self.main_menu()

    def show_credits(self):
        clear_screen()
        print_divider()
        print(color("                  CREDITS", 'bold'))
        print_divider()
        print("""
  S.T.A.L.K.E.R COMMAND v2.0
  Advanced Text-Based Strategy RPG

  Developed by  : Rizal Amin Bakir
  Programming   : Python 3.x
  Inspired by   : S.T.A.L.K.E.R Game Series (GSC Game World)
  School        : SMKN 2 Kraksaan - RPL

  Changelog v2.0:
    [FIX] Double random event check bug
    [FIX] Failed missions no longer permanently locked
    [FIX] Weather now meaningfully affects combat
    [FIX] Base Management fully implemented
    [NEW] Morale system with combat modifiers
    [NEW] Radiation accumulation and effects
    [NEW] Artifact database with real buffs
    [NEW] Black Market (Sidorovich's shop)
    [NEW] Faction missions and relation effects
    [NEW] Commander's Journal (auto-log)
    [NEW] Zone Radio (lore messages)
    [NEW] Daily base supply production
    [NEW] Weather affects helicopters

  Special Thanks:
    ModDB Community, Python docs, STALKER fans

  "Good hunting, Stalker!"
  Version 2.0 - 2026
        """)
        press_enter()


# ==================== ENTRY POINT ====================

def main():
    try:
        game = Game()
        game.start()
    except KeyboardInterrupt:
        print(color("\n\n[!] Game interrupted. Good hunting, Stalker!\n", 'yellow'))
        sys.exit(0)
    except Exception as e:
        print(color(f"\n[CRITICAL ERROR] {e}", 'red'))
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()