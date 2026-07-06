"""
╔══════════════════════════════════════════════════════════════╗
║              HANGMAN GAME - Professional Edition             ║
║          Portfolio-ready Python OOP Implementation           ║
╚══════════════════════════════════════════════════════════════╝

Author  : Generated for Internship Portfolio
Version : 2.0
Python  : 3.7+
Libs    : Standard library only (random, time, json, os, sys, colorama-free)
"""

import random
import time
import json
import os
import sys
import threading
from datetime import datetime

# ─────────────────────────────────────────────
#  ANSI COLOR CODES  (no external libs needed)
# ─────────────────────────────────────────────
class Color:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BG_RED  = "\033[41m"
    BG_GREEN= "\033[42m"
    BG_BLUE = "\033[44m"

def c(text, *styles):
    """Apply color/style codes to text."""
    return "".join(styles) + str(text) + Color.RESET

def clear():
    """Clear terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")

# ─────────────────────────────────────────────
#  WORD BANK  – 60+ words across 5 categories
# ─────────────────────────────────────────────
WORD_BANK = {
    "Animals": {
        "easy":   ["cat", "dog", "fish", "bird", "frog", "bear", "lion", "duck"],
        "medium": ["elephant", "dolphin", "penguin", "leopard", "hamster", "buffalo"],
        "hard":   ["platypus", "armadillo", "chimpanzee", "salamander", "rhinoceros"],
    },
    "Fruits": {
        "easy":   ["apple", "mango", "grape", "plum", "lime", "pear"],
        "medium": ["blueberry", "pineapple", "raspberry", "watermelon", "apricot"],
        "hard":   ["pomegranate", "persimmon", "passionfruit", "dragonfruit"],
    },
    "Countries": {
        "easy":   ["india", "china", "japan", "egypt", "spain", "italy"],
        "medium": ["australia", "portugal", "argentina", "ethiopia", "thailand"],
        "hard":   ["mozambique", "liechtenstein", "kyrgyzstan", "azerbaijan"],
    },
    "Programming": {
        "easy":   ["code", "loop", "class", "list", "dict", "bool"],
        "medium": ["function", "variable", "database", "algorithm", "compiler"],
        "hard":   ["encapsulation", "polymorphism", "multithreading", "recursion"],
    },
    "Science": {
        "easy":   ["atom", "cell", "gene", "acid", "base", "mass"],
        "medium": ["molecule", "neutron", "gravity", "electron", "photon"],
        "hard":   ["thermodynamics", "electromagnetic", "photosynthesis", "chromosome"],
    },
}

# ─────────────────────────────────────────────
#  ASCII ART HANGMAN  (7 stages: 0 → 6 wrong)
# ─────────────────────────────────────────────
HANGMAN_STAGES = [
    # 0 wrong – empty gallows
    r"""
  ┌──────┐
  │      │
  │
  │
  │
  │
══╧══════╧══""",
    # 1 wrong – head
    r"""
  ┌──────┐
  │      │
  │      O
  │
  │
  │
══╧══════╧══""",
    # 2 wrong – head + body
    r"""
  ┌──────┐
  │      │
  │      O
  │      │
  │
  │
══╧══════╧══""",
    # 3 wrong – left arm
    r"""
  ┌──────┐
  │      │
  │      O
  │     /│
  │
  │
══╧══════╧══""",
    # 4 wrong – both arms
    r"""
  ┌──────┐
  │      │
  │      O
  │     /│\
  │
  │
══╧══════╧══""",
    # 5 wrong – left leg
    r"""
  ┌──────┐
  │      │
  │      O
  │     /│\
  │     /
  │
══╧══════╧══""",
    # 6 wrong – both legs (game over)
    r"""
  ┌──────┐
  │      │
  │      O
  │     /│\
  │     / \
  │
══╧══════╧══""",
]

STAGE_COLORS = [
    Color.GREEN, Color.GREEN,
    Color.YELLOW, Color.YELLOW,
    Color.MAGENTA,
    Color.RED, Color.RED,
]

# ─────────────────────────────────────────────
#  DIFFICULTY CONFIG
# ─────────────────────────────────────────────
DIFFICULTY = {
    "easy":   {"max_wrong": 8, "timer": 30, "hints": 2, "label": "Easy"},
    "medium": {"max_wrong": 6, "timer": 20, "hints": 1, "label": "Medium"},
    "hard":   {"max_wrong": 4, "timer": 12, "hints": 0, "label": "Hard"},
}

# ─────────────────────────────────────────────
#  SCOREBOARD  (JSON persistence)
# ─────────────────────────────────────────────
SCORE_FILE = "hangman_scores.json"

class ScoreBoard:
    """Manages session + persistent high scores."""

    def __init__(self):
        self.session_wins   = 0
        self.session_losses = 0
        self.session_points = 0
        self.high_scores    = self._load()

    def _load(self):
        try:
            with open(SCORE_FILE, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def save(self):
        with open(SCORE_FILE, "w") as f:
            json.dump(self.high_scores, f, indent=2)

    def record(self, won: bool, points: int, difficulty: str, word: str):
        """Record a game result in session and persistent store."""
        if won:
            self.session_wins   += 1
            self.session_points += points
        else:
            self.session_losses += 1

        entry = {
            "result":     "WIN" if won else "LOSS",
            "word":       word,
            "difficulty": difficulty,
            "points":     points if won else 0,
            "timestamp":  datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.high_scores.insert(0, entry)
        self.high_scores = self.high_scores[:20]   # keep last 20
        self.save()

    def display_session(self):
        """Print session stats banner."""
        ratio = (
            f"{self.session_wins}/{self.session_wins + self.session_losses}"
            if (self.session_wins + self.session_losses) else "0/0"
        )
        print(c(f"  ╔{'═'*34}╗", Color.CYAN))
        print(c(f"  ║{'SESSION SCOREBOARD':^34}║", Color.CYAN, Color.BOLD))
        print(c(f"  ╠{'═'*34}╣", Color.CYAN))
        print(c(f"  ║  {'Wins:':<12}", Color.CYAN)
              + c(f"{self.session_wins:<6}", Color.GREEN)
              + c(f"{'Losses:':<8}", Color.CYAN)
              + c(f"{self.session_losses:<4}", Color.RED)
              + c("║", Color.CYAN))
        print(c(f"  ║  {'Win Ratio:':<12}", Color.CYAN)
              + c(f"{ratio:<8}", Color.YELLOW)
              + c(f"{'Points:':<8}", Color.CYAN)
              + c(f"{self.session_points:<4}", Color.MAGENTA)
              + c("║", Color.CYAN))
        print(c(f"  ╚{'═'*34}╝", Color.CYAN))

    def display_leaderboard(self):
        """Print top 10 from saved scores."""
        print(c(f"\n  ╔{'═'*52}╗", Color.YELLOW))
        print(c(f"  ║{'🏆  ALL-TIME HIGH SCORES':^52}║", Color.YELLOW, Color.BOLD))
        print(c(f"  ╠{'═'*52}╣", Color.YELLOW))
        wins = [e for e in self.high_scores if e["result"] == "WIN"]
        wins.sort(key=lambda x: x["points"], reverse=True)
        if not wins:
            print(c(f"  ║{'No wins recorded yet!':^52}║", Color.DIM))
        for i, e in enumerate(wins[:10], 1):
            row = f"  {i:>2}. {e['word'].upper():<16} {e['difficulty']:<8} {e['points']:>4}pts  {e['timestamp']}"
            print(c(row, Color.YELLOW))
        print(c(f"  ╚{'═'*52}╝", Color.YELLOW))

# ─────────────────────────────────────────────
#  TIMER THREAD
# ─────────────────────────────────────────────
class GuessTimer:
    """Countdown timer running in a separate thread."""

    def __init__(self, seconds: int):
        self.seconds   = seconds
        self.remaining = seconds
        self.expired   = False
        self._stop     = threading.Event()
        self._thread   = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _run(self):
        while self.remaining > 0 and not self._stop.is_set():
            time.sleep(1)
            self.remaining -= 1
        if not self._stop.is_set():
            self.expired = True

    def display(self):
        """Return colored timer string."""
        if self.remaining > self.seconds * 0.5:
            col = Color.GREEN
        elif self.remaining > self.seconds * 0.25:
            col = Color.YELLOW
        else:
            col = Color.RED
        return c(f"⏱  {self.remaining}s", col, Color.BOLD)

# ─────────────────────────────────────────────
#  GAME ENGINE
# ─────────────────────────────────────────────
class HangmanGame:
    """Core game logic for a single round of Hangman."""

    def __init__(self, word: str, category: str, difficulty: str, scoreboard: ScoreBoard):
        self.word        = word.lower()
        self.category    = category
        self.difficulty  = difficulty
        self.cfg         = DIFFICULTY[difficulty]
        self.scoreboard  = scoreboard

        self.guessed     = set()
        self.wrong       = 0
        self.max_wrong   = self.cfg["max_wrong"]
        self.hints_left  = self.cfg["hints"]
        self.start_time  = time.time()
        self.won         = False
        self.time_bonus  = 0

    # ── display helpers ──────────────────────

    def _hangman_art(self):
        # Scale 6-stage art to actual max_wrong
        stage = min(6, round(self.wrong * 6 / self.max_wrong))
        col   = STAGE_COLORS[stage]
        return c(HANGMAN_STAGES[stage], col)

    def _word_display(self):
        parts = []
        for ch in self.word:
            if ch in self.guessed:
                parts.append(c(ch.upper(), Color.GREEN, Color.BOLD))
            else:
                parts.append(c("_", Color.WHITE))
        return "  " + "  ".join(parts)

    def _guessed_display(self):
        correct = sorted(ch for ch in self.guessed if ch in self.word)
        wrong   = sorted(ch for ch in self.guessed if ch not in self.word)
        c_str   = "  ".join(c(ch.upper(), Color.GREEN) for ch in correct) or "—"
        w_str   = "  ".join(c(ch.upper(), Color.RED)   for ch in wrong)   or "—"
        return c_str, w_str

    def _attempts_bar(self):
        filled  = "█" * (self.max_wrong - self.wrong)
        empty   = "░" * self.wrong
        col     = Color.GREEN if self.wrong < self.max_wrong // 2 else \
                  Color.YELLOW if self.wrong < self.max_wrong - 1 else Color.RED
        return c(filled, col) + c(empty, Color.DIM)

    def render(self, timer: GuessTimer = None):
        """Redraw the full game screen."""
        clear()
        # Title bar
        diff_label = self.cfg["label"]
        diff_col   = {
            "Easy": Color.GREEN, "Medium": Color.YELLOW, "Hard": Color.RED
        }[diff_label]

        print(c("\n  ══════════════════════════════════════════", Color.CYAN))
        print(c("           ☠  HANGMAN  –  PROFESSIONAL", Color.CYAN, Color.BOLD))
        print(c("  ══════════════════════════════════════════", Color.CYAN))
        print(
            c(f"  Category: ", Color.DIM) + c(self.category, Color.MAGENTA, Color.BOLD) +
            c("   Difficulty: ", Color.DIM) + c(diff_label, diff_col, Color.BOLD) +
            (("   " + timer.display()) if timer else "")
        )
        print()

        # Hangman art + word side by side
        print(self._hangman_art())
        print()
        print(c("  Word:", Color.DIM))
        print(self._word_display())
        print()

        # Stats row
        c_str, w_str = self._guessed_display()
        print(c(f"  ✔ Correct : ", Color.DIM) + c_str)
        print(c(f"  ✘ Wrong   : ", Color.DIM) + w_str)
        print()
        print(
            c(f"  Attempts  : ", Color.DIM) + self._attempts_bar() +
            c(f"  {self.max_wrong - self.wrong}", Color.YELLOW) +
            c(f" / {self.max_wrong} left", Color.DIM)
        )
        if self.hints_left > 0:
            print(c(f"  Hints left: ", Color.DIM) + c(f"{self.hints_left}  (type '?' to reveal a letter)", Color.CYAN))
        print(c("  ──────────────────────────────────────────", Color.DIM))

    # ── hint system ──────────────────────────

    def give_hint(self):
        """Reveal one unguessed letter as a hint."""
        unguessed = [ch for ch in self.word if ch not in self.guessed]
        if not unguessed:
            return
        hint_ch = random.choice(unguessed)
        self.guessed.add(hint_ch)
        self.hints_left -= 1
        print(c(f"\n  💡 Hint! The letter '{hint_ch.upper()}' is in the word.", Color.CYAN, Color.BOLD))
        time.sleep(1.2)

    # ── scoring ──────────────────────────────

    def calculate_points(self):
        elapsed      = int(time.time() - self.start_time)
        base         = len(self.word) * 10
        wrong_penalty= self.wrong * 5
        time_bonus   = max(0, 60 - elapsed) // 2
        diff_mult    = {"easy": 1, "medium": 2, "hard": 3}[self.difficulty]
        total        = max(0, (base - wrong_penalty + time_bonus)) * diff_mult
        self.time_bonus = time_bonus
        return total

    # ── main play loop ────────────────────────

    def play(self):
        """Run this game round. Returns (won: bool, points: int)."""
        while True:
            # Start per-guess timer
            timer = GuessTimer(self.cfg["timer"])
            timer.start()

            self.render(timer)

            # Get input (timer running in background)
            try:
                raw = input(c("  Your guess ➜  ", Color.YELLOW, Color.BOLD)).strip().lower()
            except (EOFError, KeyboardInterrupt):
                print(c("\n\n  Game interrupted.", Color.RED))
                sys.exit(0)

            timer.stop()

            # Timer expired?
            if timer.expired:
                print(c("\n  ⏰ Time's up! That counts as a wrong guess.", Color.RED, Color.BOLD))
                self.wrong += 1
                time.sleep(1.5)
                if self.wrong >= self.max_wrong:
                    self.won = False
                    break
                continue

            # Hint request
            if raw == "?":
                if self.hints_left > 0:
                    self.give_hint()
                else:
                    print(c("\n  No hints remaining!", Color.RED))
                    time.sleep(0.8)
                continue

            # Validate input
            if len(raw) != 1 or not raw.isalpha():
                print(c("\n  ⚠  Please enter a single letter (a–z).", Color.YELLOW))
                time.sleep(0.9)
                continue

            if raw in self.guessed:
                print(c(f"\n  ↩  You already guessed '{raw.upper()}'! Try another.", Color.YELLOW))
                time.sleep(0.9)
                continue

            self.guessed.add(raw)

            if raw in self.word:
                print(c(f"\n  ✔  Nice! '{raw.upper()}' is in the word!", Color.GREEN, Color.BOLD))
            else:
                self.wrong += 1
                print(c(f"\n  ✘  '{raw.upper()}' is not in the word. ({self.max_wrong - self.wrong} attempts left)", Color.RED))

            time.sleep(0.7)

            # Win check
            if all(ch in self.guessed for ch in self.word):
                self.won = True
                break

            # Lose check
            if self.wrong >= self.max_wrong:
                self.won = False
                break

        points = self.calculate_points() if self.won else 0
        self._end_screen(points)
        self.scoreboard.record(self.won, points, self.difficulty, self.word)
        return self.won, points

    def _end_screen(self, points: int):
        """Display win/lose result screen."""
        clear()
        if self.won:
            art_col = Color.GREEN
            print(c(HANGMAN_STAGES[min(6, round(self.wrong * 6 / self.max_wrong))], art_col))
            print(c("\n  ╔══════════════════════════════════════╗", Color.GREEN))
            print(c("  ║           🎉  YOU WIN!               ║", Color.GREEN, Color.BOLD))
            print(c("  ╚══════════════════════════════════════╝\n", Color.GREEN))
            print(c(f"  The word was: ", Color.DIM)
                  + c(self.word.upper(), Color.GREEN, Color.BOLD))
            print(c(f"\n  Base points  : {len(self.word) * 10 - self.wrong * 5}", Color.WHITE))
            print(c(f"  Time bonus   : +{self.time_bonus}", Color.CYAN))
            diff_mult = {"easy": 1, "medium": 2, "hard": 3}[self.difficulty]
            print(c(f"  Difficulty ×{diff_mult}", Color.MAGENTA))
            print(c(f"\n  ⭐  Total: {points} points", Color.YELLOW, Color.BOLD))
        else:
            print(c(HANGMAN_STAGES[6], Color.RED))
            print(c("\n  ╔══════════════════════════════════════╗", Color.RED))
            print(c("  ║         💀  GAME OVER!               ║", Color.RED, Color.BOLD))
            print(c("  ╚══════════════════════════════════════╝\n", Color.RED))
            print(c("  The word was: ", Color.DIM)
                  + c(self.word.upper(), Color.RED, Color.BOLD))
            # Reveal word visually
            print(c("\n  " + "  ".join(ch.upper() for ch in self.word), Color.YELLOW))

        elapsed = int(time.time() - self.start_time)
        print(c(f"\n  Time played: {elapsed}s   Wrong guesses: {self.wrong}/{self.max_wrong}", Color.DIM))
        print()

# ─────────────────────────────────────────────
#  MENUS
# ─────────────────────────────────────────────

def banner():
    clear()
    print(c(r"""
  ██╗  ██╗ █████╗ ███╗  ██╗ ██████╗ ███╗   ███╗ █████╗ ███╗  ██╗
  ██║  ██║██╔══██╗████╗ ██║██╔════╝ ████╗ ████║██╔══██╗████╗ ██║
  ███████║███████║██╔██╗██║██║  ███╗██╔████╔██║███████║██╔██╗██║
  ██╔══██║██╔══██║██║╚████║██║   ██║██║╚██╔╝██║██╔══██║██║╚████║
  ██║  ██║██║  ██║██║ ╚███║╚██████╔╝██║ ╚═╝ ██║██║  ██║██║ ╚███║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚══╝ ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚══╝
""", Color.CYAN, Color.BOLD))
    print(c("              Professional Edition  v2.0  –  Portfolio Project\n", Color.DIM))


def choose_option(prompt: str, options: list[str]) -> str:
    """Display numbered options and return chosen value."""
    for i, opt in enumerate(options, 1):
        print(c(f"    [{i}] ", Color.YELLOW) + c(opt, Color.WHITE))
    while True:
        raw = input(c(f"\n  {prompt} ➜  ", Color.CYAN)).strip()
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print(c("  ⚠  Please enter a valid number.", Color.RED))


def main_menu(scoreboard: ScoreBoard):
    banner()
    scoreboard.display_session()
    print(c("\n  ╔══════════════════════════════════════╗", Color.BLUE))
    print(c("  ║              MAIN MENU               ║", Color.BLUE, Color.BOLD))
    print(c("  ╚══════════════════════════════════════╝\n", Color.BLUE))
    return choose_option("Select option", ["▶  New Game", "🏆  Leaderboard", "❌  Quit"])


def select_difficulty() -> str:
    print(c("\n  ┌─ DIFFICULTY ─────────────────────────┐", Color.MAGENTA))
    descs = {
        "easy":   "8 attempts  |  30s timer  |  2 hints",
        "medium": "6 attempts  |  20s timer  |  1 hint",
        "hard":   "4 attempts  |  12s timer  |  0 hints",
    }
    for k, v in descs.items():
        cols = {"easy": Color.GREEN, "medium": Color.YELLOW, "hard": Color.RED}
        print(c(f"  │  {k.capitalize():<8}", cols[k], Color.BOLD) + c(f"{v:<30}", Color.DIM) + c("│", Color.MAGENTA))
    print(c("  └──────────────────────────────────────┘\n", Color.MAGENTA))
    keys = list(descs.keys())
    chosen = choose_option("Select difficulty", [k.capitalize() for k in keys])
    return chosen.lower()


def select_category() -> str:
    print(c("\n  ┌─ CATEGORY ───────────────────────────┐", Color.BLUE))
    cats = ["Random"] + list(WORD_BANK.keys())
    for cat in cats:
        print(c(f"  │  • {cat:<36}│", Color.BLUE))
    print(c("  └──────────────────────────────────────┘\n", Color.BLUE))
    return choose_option("Select category", cats)


def pick_word(category: str, difficulty: str) -> tuple[str, str]:
    """Return (word, actual_category)."""
    if category == "Random":
        category = random.choice(list(WORD_BANK.keys()))
    word = random.choice(WORD_BANK[category][difficulty])
    return word, category


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

def main():
    scoreboard = ScoreBoard()

    while True:
        choice = main_menu(scoreboard)

        if "Quit" in choice:
            clear()
            print(c("\n  Thanks for playing Hangman! 👋\n", Color.CYAN, Color.BOLD))
            scoreboard.display_leaderboard()
            print()
            sys.exit(0)

        if "Leaderboard" in choice:
            scoreboard.display_leaderboard()
            input(c("\n  Press Enter to continue...", Color.DIM))
            continue

        # New game flow
        clear()
        banner()
        difficulty = select_difficulty()
        category   = select_category()
        word, cat  = pick_word(category, difficulty)

        game = HangmanGame(word, cat, difficulty, scoreboard)
        won, pts = game.play()

        input(c("  Press Enter to return to menu...", Color.DIM))


if __name__ == "__main__":
    # Windows: enable ANSI colors
    if os.name == "nt":
        os.system("color")
    main()
