import random
import time
import os
from datetime import date

from rich import print
from rich.console import Console

console = Console()

# =========================
# CONFIGURATION
# =========================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

SAVE_FILE = os.path.join(SCRIPT_DIR, "savecasinOO.txt")
STATS_FILE = os.path.join(SCRIPT_DIR, "statisticOss.txt")
THEME_FILE = os.path.join(SCRIPT_DIR, "themeEE.txt")
DAILYR_FILE = os.path.join(SCRIPT_DIR, "DailyyRR.txt")

SYMBOLS = ["📎", "👾", "=]", "🔧", "❤️", "7️⃣"]

THEMES = {
    "1": {
        "name": "Sea",
        "win": "#00FFFF",
        "lose": "#4682B4",
        "jackpot": "#7FFFD4",
        "gameover": "#FF4444",
        "menu": "#00308a"
    },
    "2": {
        "name": "Fire",
        "win": "#FFA500",
        "lose": "#8B0000",
        "jackpot": "#FFFF00",
        "gameover": "#FF0000",
        "menu": "#cc5800"
    },
    "3": {
        "name": "Neon",
        "win": "#39FF14",
        "lose": "#FF007F",
        "jackpot": "#FF00FF",
        "gameover": "#9D00FF",
        "menu": "#278a15"
    }
}

# =========================
# SLOT MACHINE ASCII ART
# =========================

ART_LINES = [
    "          [G]#################[/G]",
    "        [G]###[/G][R]###[/R][G]###[/G][R]###[/R][G]###[/G][R]###[/R][G]###[/G]",
    "      [G]#########################[/G]",
    "     [G]####[/G]  [R]J  A  C  K  P  O  T[/R]  [G]####[/G]       [R]#####[/R]",
    "    [G]###############################[/G]      [R]#######[/R]",
    "    [G]###[/G]  [C]#######################[/C]  [G]###[/G]      [R]#####[/R]",
    "    [G]###[/G]  [C]##[/C] [W]#####[/W] [W]#####[/W] [W]#####[/W] [C]##[/C]  [G]###[/G]       [S]###[/S]",
    "    [G]###[/G]  [C]##[/C]    [R]#[/R]     [R]#[/R]     [R]#[/R]  [C]##[/C]  [G]###[/G]       [S]###[/S]",
    "    [G]###[/G]  [C]##[/C]   [R]#[/R]     [R]#[/R]     [R]#[/R]   [C]##[/C]  [G]###[/G]       [S]###[/S]",
    "    [G]###[/G]  [C]##[/C]  [R]#[/R]     [R]#[/R]     [R]#[/R]    [C]##[/C]  [G]###[/G]       [S]###[/S]",
    "    [G]###[/G]  [C]#######################[/C]  [G]###[/G]      [S]###[/S]",
    "    [G]###############################[/G]     [S]###[/S]",
    "    [G]####[/G]  [R]###################[/R]  [G]####[/G]   [S]####[/S]",
    "    [G]####[/G]  [S]###################[/S]  [G]########[/G]",
    "    [G]###############################[/G]",
    "   [S]#################################[/S]",
    "  [S]###################################[/S]",
]

ART_STYLE_MAP = {
    "[G]": "[bold yellow]",
    "[/G]": "[/bold yellow]",
    "[R]": "[bold bright_red]",
    "[/R]": "[/bold bright_red]",
    "[C]": "[bold cyan]",
    "[/C]": "[/bold cyan]",
    "[W]": "[bold bright_white]",
    "[/W]": "[/bold bright_white]",
    "[S]": "[bold white]",
    "[/S]": "[/bold white]",
}


def show_machine():
    console.print()
    for art_line in ART_LINES:
        for tag, rich_tag in ART_STYLE_MAP.items():
            art_line = art_line.replace(tag, rich_tag)
        console.print(art_line)
    console.print()


# =========================
# LOAD SCORE
# =========================

try:
    with open(SAVE_FILE, "r") as save:
        score = int(save.read())

    if score < 0:
        raise ValueError

    print("[green]Loaded saved score:[/]", score)

except (FileNotFoundError, ValueError):
    score = 30
    print("[yellow]Starting a new game with 30 coins.[/]")

# =========================
# LOAD STATISTICS
# =========================

try:
    with open(STATS_FILE, "r") as file:
        stats = file.readlines()

    if len(stats) != 6:
        raise ValueError

    spins = int(stats[0])
    wins = int(stats[1])
    losses = int(stats[2])
    jackpots = int(stats[3])
    mega_jackpots = int(stats[4])
    biggest_win = int(stats[5])

    if min(spins, wins, losses, jackpots,
           mega_jackpots, biggest_win) < 0:
        raise ValueError

except (FileNotFoundError, ValueError):
    spins = 0
    wins = 0
    losses = 0
    jackpots = 0
    mega_jackpots = 0
    biggest_win = 0

# =========================
# LOAD THEME
# =========================

try:
    with open(THEME_FILE, "r") as file:
        theme_choice = file.read().strip()

    if theme_choice not in THEMES:
        theme_choice = "1"

except FileNotFoundError:
    theme_choice = "1"


def update_theme():
    global win, lose, jackpot, gameover, menu

    theme = THEMES[theme_choice]

    win = theme["win"]
    lose = theme["lose"]
    jackpot = theme["jackpot"]
    gameover = theme["gameover"]
    menu = theme["menu"]


update_theme()

# =========================
# DAILY REWARDS
# =========================

try:
    with open(DAILYR_FILE, "r") as file:
        last_reward = date.fromisoformat(file.read().strip())

except (FileNotFoundError, ValueError):
    last_reward = None


def daily_reward():
    global score, last_reward

    today = date.today()

    print()

    if last_reward == today:
        print("[yellow]You've already claimed today's reward![/]")
        return

    reward = 20
    score += reward
    last_reward = today

    with open(DAILYR_FILE, "w") as file:
        file.write(today.isoformat())

    print(f"[bold green]Daily reward claimed! +{reward} coins![/]")
    print("Current coins:", score)


# =========================
# SLOT MACHINE
# =========================

def slots():
    global score
    global spins, wins, losses
    global jackpots, mega_jackpots, biggest_win

    if score < 10:
        print(f"[{gameover}]Not enough coins to spin![/]")
        return

    slot1 = random.choice(SYMBOLS)
    slot2 = random.choice(SYMBOLS)
    slot3 = random.choice(SYMBOLS)

    score -= 10
    spins += 1

    print()
    time.sleep(0.4)

    console.print(f"[{slot1}]", markup=False, end=" ")
    time.sleep(0.4)

    console.print(f"[{slot2}]", markup=False, end=" ")
    time.sleep(0.4)

    console.print(f"[{slot3}]", markup=False)
    time.sleep(0.3)

    if slot1 == slot2 == slot3 == "7️⃣":
        score += 100
        wins += 1
        mega_jackpots += 1
        biggest_win = max(biggest_win, 100)

        print(f"[{jackpot}]MEGA JACKPOT! 🍀🍀🍀[/]")

    elif slot1 == slot2 == slot3:
        score += 30
        wins += 1
        jackpots += 1
        biggest_win = max(biggest_win, 30)

        print(f"[{jackpot}]JACKPOT![/]")

    elif slot1 == slot2 or slot2 == slot3 or slot1 == slot3:
        score += 20
        wins += 1
        biggest_win = max(biggest_win, 20)

        print(f"[{win}]WIN![/]")

    else:
        losses += 1
        print(f"[{lose}]No win![/]")

    print("Current Score:", score)


# =========================
# STATISTICS
# =========================

def show_stats():
    print()
    print(f"[bold {menu}]====== STATISTICS ======[/]")
    print(f"[{menu}]Total spins:[/] {spins}")
    print(f"[{menu}]Wins:[/] {wins}")
    print(f"[{menu}]Losses:[/] {losses}")
    print(f"[{menu}]Normal jackpots:[/] {jackpots}")
    print(f"[{menu}]Mega jackpots:[/] {mega_jackpots}")
    print(f"[{menu}]Biggest win:[/] {biggest_win}")
    print(f"[{menu}]Current coins:[/] {score}")
    print(f"[bold {menu}]========================[/]")


# =========================
# THEME MENU
# =========================

def themes():
    global theme_choice

    print()
    print(f"[bold {menu}]====== THEMES ======[/]")
    print("1. Sea 🌊")
    print("2. Fire 🔥")
    print("3. Neon 💜")

    pick = input("Choose a theme: ")

    if pick in THEMES:
        theme_choice = pick
        update_theme()

        print(f"[green]Theme changed to {THEMES[pick]['name']}![/]")

    else:
        print("[red]Invalid choice![/]")


# =========================
# SAVE GAME
# =========================

def save_game():
    with open(SAVE_FILE, "w") as save:
        save.write(str(score))

    with open(STATS_FILE, "w") as file:
        file.write(f"{spins}\n")
        file.write(f"{wins}\n")
        file.write(f"{losses}\n")
        file.write(f"{jackpots}\n")
        file.write(f"{mega_jackpots}\n")
        file.write(f"{biggest_win}\n")

    with open(THEME_FILE, "w") as file:
        file.write(theme_choice)

    print("[green]Progress saved![/]")


# =========================
# MAIN MENU
# =========================

show_machine()

print(f"[bold {menu}]========================[/]")
print(f"[bold {menu}]     TERMINAL SLOTS     [/]")
print(f"[bold {menu}]========================[/]")

while True:

    if score < 10:
        print(f"[{gameover}]Game over! Not enough coins.[/]")
        break

    print()
    print(f"[bold {menu}]Coins:[/] {score}")

    print(
        f"[{menu}]Enter = Spin | D = Daily Reward | "
        f"T = Themes | S = Statistics | Q = Quit:[/]"
    )

    ch = input()

    if ch == "Q" or ch == "q":
        break

    elif ch == "D" or ch == "d":
        daily_reward()

    elif ch == "T" or ch == "t":
        themes()

    elif ch == "S" or ch == "s":
        show_stats()

    elif ch == "":
        slots()

    else:
        print("[red]Invalid command![/]")


# =========================
# EXIT
# =========================

save_game()

print()
print(f"[bold {menu}]Thanks for playing Terminal Slots![/]")
print("Final score:", score)
