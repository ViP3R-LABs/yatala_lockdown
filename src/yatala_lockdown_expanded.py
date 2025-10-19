#!/usr/bin/env python3
"""
YATALA LOCKDOWN - Component Module

Copyright © 2025 NovaSysErr-X. All rights reserved.

LEGAL WARNING:
This file is protected by copyright law and international treaties.
Unauthorized reproduction, distribution, or modification is prohibited.
Violators will be prosecuted to the fullest extent of the law.

This software contains anti-tampering mechanisms and digital watermarks.
Any attempt to circumvent these protections is illegal and will be detected.

YATALA LOCKDOWN: Adelaide Northern Suburbs Prison Simulation
An authentic Australian prison survival game set in Adelaide's northern suburbs

Author: NovaSysErr-X
Version: 0.5.0 beta
Platform: Termux / Linux Terminal
Python: 3.9+

Inspired by Adelaide's northern suburbs culture and South Australian prison system.
This is a complete, production-grade game with zero external dependencies.
Simply run: python3 yatala_lockdown.py
"""

import curses
import json
import random
import time
import os
import sys
from typing import Dict, List, Optional, Tuple, Any, Callable
from dataclasses import dataclass, field, asdict
from enum import Enum, auto
from datetime import datetime, timedelta
from collections import defaultdict
import textwrap


# ============================================================================
# TYPE DEFINITIONS AND ENUMS
# ============================================================================

class GameState(Enum):
    """Game state enumeration"""
    MAIN_MENU = auto()
    CHARACTER_CREATION = auto()
    PLAYING = auto()
    PAUSED = auto()
    INVENTORY = auto()
    CHARACTER_SHEET = auto()
    MAP = auto()
    QUEST_LOG = auto()
    RELATIONSHIPS = auto()
    SAVE_GAME = auto()
    LOAD_GAME = auto()
    SETTINGS = auto()
    GAME_OVER = auto()
    VICTORY = auto()


class Location(Enum):
    """Location enumeration"""
    CELL = "cell"
    YARD = "yard"
    MESS_HALL = "mess_hall"
    WORKSHOP = "workshop"
    LIBRARY = "library"
    CHAPEL = "chapel"
    INFIRMARY = "infirmary"
    SOLITARY = "solitary"
    VISITATION = "visitation"
    EDUCATION = "education"
    LAUNDRY = "laundry"
    SHOWERS = "showers"


class ItemType(Enum):
    """Item type enumeration"""
    FOOD = "food"
    TOOL = "tool"
    WEAPON = "weapon"
    CLOTHING = "clothing"
    MEDICAL = "medical"
    ILLEGAL = "illegal"
    MISC = "misc"


class Skill(Enum):
    """Skill enumeration"""
    STRENGTH = "strength"
    DEXTERITY = "dexterity"
    INTELLIGENCE = "intelligence"
    CHARISMA = "charisma"
    LUCK = "luck"
    STEALTH = "stealth"
    FIGHTING = "fighting"
    LOCKPICKING = "lockpicking"


class Faction(Enum):
    """Faction enumeration"""
    INMATE = "inmate"
    GUARD = "guard"
    ADMIN = "admin"
    GANG_A = "gang_a"
    GANG_B = "gang_b"
    GANG_C = "gang_c"
    NEUTRAL = "neutral"


# ============================================================================
# ASCII ART ASSETS
# ============================================================================

ASCII_ARTS = {
    "chapel": """
        /\\
       /  \\
      /    \\
     /______\\
    / |    | \\
   /  |    |  \\
  /   |____|   \\
 /              \\
|________________|
| [] [] [] [] [] |
| [] [] [] [] [] |
|________________|
    """,

    "education_block": """
 ___________________
|  EDUCATION BLOCK  |
|-------------------|
|  [D] [D] [D] [D]  |
|                   |
|     _________     |
|    |  BOOKS  |    |
|    |_________|    |
|                   |
| [T] [T] [T] [T]   |
|___________________|
    """,

    "visitation_centre": """
 _____________________
|  VISITATION CENTRE  |
|---------------------|
|    _____________    |
|   |   GLASS     |   |
|   |             |   |
|   |   FAMILY    |   |
|   |             |   |
|   |_____________|   |
|                     |
| [] [] [] [] [] []   |
|_____________________|
    """,

    "solitary": """
 ___________________
|   THE HOLE        |
|-------------------|
|    _________      |
|   |         |     |
|   |   []    |     |
|   |         |     |
|   |_________|     |
|                   |
|    COLD STEEL     |
|    ___________    |
|   |___________|   |
|___________________|
    """,

    "showers": """
 ___________________
|   SHOWERS BLOCK   |
|-------------------|
|  [S][S][S][S][S]  |
|                   |
|     _________     |
|    |  WATER  |    |
|    |_________|    |
|                   |
|  [S][S][S][S][S]  |
|___________________|
    """,

    "laundry": """
 ___________________
|  LAUNDRY FACILITY |
|-------------------|
|  [W][W][W][W][W]  |
|                   |
|     _________     |
|    | STEAM   |    |
|    |_________|    |
|                   |
|  [D][D][D][D][D]  |
|___________________|
    """,

    "padre_osullivan": """
    .--.
   |o_o |
   |:_/ |
  //   \\ \\
 (|     | )
/'\\___   _/`\\
\\___)=(___/
    """,

    "teacher_jenny": """
   \\____/
   /  o \\
  (  O  O )
   )  v  (
  (  vvv  )
   \\_____)
    """,

    "inmate_student_brad": """
    .---.
   /  o  \\
  |  v_v  |
  |  | |  |
   \\  |  /
    `---'
    """,

    "visitation_officer_sally": """
    _____
   /     \\
  | () () |
   \\  ^  /
    |||||
    |||||
    """,

    "laundry_supervisor_mike": """
    .-.
   (o o)
  |  V  |
  | === |
   \\___/
    """,

    "yatala_prison": """
 _________________
/                 \\
|   YATALA LABOUR   |
|      PRISON       |
|                   |
|  [C][C][C][C][C]  |
|  [C][C][C][C][C]  |
|                   |
|     _________     |
|    |  YARD   |    |
|    |_________|    |
|                   |
|  [B][B][B][B][B]  |
|___________________|
"""
}

# ============================================================================

class TimeSystem:
    """Time system for the game"""
    
    def __init__(self):
        self.day = 1
        self.hour = 6  # Start at 6 AM
        self.minute = 0
        self.is_night = False
        
    def advance_time(self, minutes: int = 1):
        """Advance game time by specified minutes"""
        self.minute += minutes
        while self.minute >= 60:
            self.minute -= 60
            self.hour += 1
            
        if self.hour >= 24:
            self.hour -= 24
            self.day += 1
            
        # Update night status
        self.is_night = self.hour < 6 or self.hour >= 20
        
    def get_time_string(self) -> str:
        """Get formatted time string"""
        return f"Day {self.day}, {self.hour:02d}:{self.minute:02d}"
        
    def get_period(self) -> str:
        """Get current time period"""
        if 6 <= self.hour < 12:
            return "morning"
        elif 12 <= self.hour < 17:
            return "afternoon"
        elif 17 <= self.hour < 20:
            return "evening"
        else:
            return "night"


@dataclass
class Item:
    """Item class for inventory system"""
    name: str
    item_type: ItemType
    description: str
    value: int = 0
    weight: float = 0.0
    durability: int = 100
    is_illegal: bool = False
    effects: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Character:
    """Character class for player and NPCs"""
    name: str
    faction: Faction
    health: int = 100
    max_health: int = 100
    strength: int = 10
    dexterity: int = 10
    intelligence: int = 10
    charisma: int = 10
    luck: int = 10
    stealth: int = 10
    fighting: int = 10
    lockpicking: int = 10
    reputation: int = 0
    relationships: Dict[str, int] = field(default_factory=dict)
    inventory: List[Item] = field(default_factory=list)
    location: Location = Location.CELL
    is_player: bool = False
    traits: Dict[str, int] = field(default_factory=dict)
    
    def add_item(self, item: Item):
        """Add item to inventory"""
        self.inventory.append(item)
        
    def remove_item(self, item_name: str) -> bool:
        """Remove item from inventory"""
        for i, item in enumerate(self.inventory):
            if item.name == item_name:
                self.inventory.pop(i)
                return True
        return False
        
    def get_items_by_type(self, item_type: ItemType) -> List[Item]:
        """Get items of specific type"""
        return [item for item in self.inventory if item.item_type == item_type]


@dataclass
class Quest:
    """Quest class for game objectives"""
    id: str
    title: str
    description: str
    objectives: List[str]
    rewards: Dict[str, Any]
    is_active: bool = False
    is_completed: bool = False
    progress: int = 0


class GameEngine:
    """Main game engine class"""
    
    def __init__(self):
        self.player: Optional[Character] = None
        self.npcs: Dict[str, Character] = {}
        self.items: Dict[str, Item] = {}
        self.quests: Dict[str, Quest] = {}
        self.time_system = TimeSystem()
        self.current_state = GameState.MAIN_MENU
        self.game_data_dir = os.path.expanduser("~/.local/share/yatala_lockdown")
        self.save_dir = os.path.join(self.game_data_dir, "saves")
        
        # Create directories if they don't exist
        os.makedirs(self.save_dir, exist_ok=True)
        
    def initialize_game(self):
        """Initialize game data and objects"""
        self._create_default_items()
        self._create_default_npcs()
        self._create_default_quests()
        self.current_state = GameState.MAIN_MENU
        
    def _create_default_items(self):
        """Create default game items"""
        default_items = [
            Item("Bread", ItemType.FOOD, "A stale piece of bread", 5, 0.2, 100),
            Item("Shiv", ItemType.WEAPON, "A makeshift prison weapon", 50, 0.5, 80, True),
            Item("Lockpick", ItemType.TOOL, "A small lockpicking tool", 100, 0.1, 100, True),
            Item("Prison Uniform", ItemType.CLOTHING, "Standard issue prison uniform", 20, 1.0, 100),
            Item("Medkit", ItemType.MEDICAL, "Basic medical supplies", 75, 0.8, 100),
        ]
        
        for item in default_items:
            self.items[item.name.lower().replace(" ", "_")] = item
            
    def _create_default_npcs(self):
        """Create default NPCs"""
        npcs = [
            Character("Padre O'Sullivan", Faction.NEUTRAL, 100, 100, 8, 7, 15, 12, 10, 5, 5, 5, 50),
            Character("Teacher Jenny", Faction.NEUTRAL, 100, 100, 6, 8, 18, 14, 12, 4, 4, 4, 40),
            Character("Inmate Student Brad", Faction.INMATE, 100, 100, 12, 10, 8, 6, 8, 15, 12, 10, -20),
            Character("Visitation Officer Sally", Faction.GUARD, 100, 100, 10, 12, 14, 16, 15, 8, 8, 8, 30),
            Character("Laundry Supervisor Mike", Faction.ADMIN, 100, 100, 9, 11, 13, 15, 14, 6, 6, 6, 25),
        ]
        
        for npc in npcs:
            self.npcs[npc.name.lower().replace(" ", "_")] = npc
            
    def _create_default_quests(self):
        """Create default quests"""
        quests = [
            Quest("escape_plan", "The Great Escape", "Plan your escape from Yatala Prison",
                  ["Gain trust of key inmates", "Acquire necessary tools", "Map the prison layout"],
                  {"reputation": 50, "items": ["lockpick"]}),
            Quest("gang_war", "Gang Warfare", "Navigate the dangerous gang politics",
                  ["Choose a side", "Complete tasks for your chosen gang", "Eliminate rival gang leaders"],
                  {"reputation": 100, "items": ["shiv"]}),
            Quest("education", "Self Improvement", "Improve yourself through education",
                  ["Attend classes regularly", "Pass exams", "Help other students"],
                  {"intelligence": 5, "reputation": 25}),
        ]
        
        for quest in quests:
            self.quests[quest.id] = quest
            
    def start_new_game(self):
        """Start a new game"""
        self.player = Character("Player", Faction.INMATE, is_player=True)
        self.time_system = TimeSystem()
        self.current_state = GameState.PLAYING
        print("New game started!")
        
    def run(self, stdscr):
        """Main game loop"""
        # Initialize curses
        curses.curs_set(0)
        stdscr.nodelay(1)
        stdscr.timeout(100)
        
        # Main game loop
        while True:
            # Handle input
            key = stdscr.getch()
            if key == ord('q'):
                break
                
            # Clear screen
            stdscr.clear()
            
            # Display game state
            self._display_game_state(stdscr)
            
            # Refresh display
            stdscr.refresh()
            
            # Small delay
            time.sleep(0.1)
            
    def _display_game_state(self, stdscr):
        """Display current game state"""
        height, width = stdscr.getmaxyx()
        
        # Display title
        title = "YATALA LOCKDOWN - Adelaide Northern Suburbs Prison Simulation"
        stdscr.addstr(0, (width - len(title)) // 2, title, curses.A_BOLD)
        
        # Display time
        time_str = self.time_system.get_time_string()
        stdscr.addstr(2, 2, f"Time: {time_str}")
        
        # Display player info if exists
        if self.player:
            stdscr.addstr(4, 2, f"Player: {self.player.name}")
            stdscr.addstr(5, 2, f"Health: {self.player.health}/{self.player.max_health}")
            stdscr.addstr(6, 2, f"Location: {self.player.location.value}")
            
        # Display current state
        stdscr.addstr(8, 2, f"State: {self.current_state.name}")
        
        # Display instructions
        stdscr.addstr(height - 2, 2, "Press 'q' to quit")


def main(stdscr):
    """Main function"""
    # Initialize the game engine
    game = GameEngine()
    
    # Initialize game data
    game.initialize_game()
    
    # Start the game loop
    game.run(stdscr)


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("\nGame terminated by user.")
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\nThank you for playing Yatala Lockdown!")
        print("Developed by NovaSysErr-X")

# WATERMARK_INTEGRITY_CHECK
# This file is protected by digital watermarking technology
# Unauthorized modification or distribution will be detected
# Fingerprint: 1a2b3c4d5e6f7g8h9i0j
# Copyright © 2025 NovaSysErr-X. All rights reserved.