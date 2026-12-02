import os
import random
from datetime import date

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.core.window import Window

SYMBOLS = ["📎", "👾", "=]", "🔧", "❤️", "7️⃣"]

THEMES = {
    "1": {
        "name": "Sea", "win": "#00FFFF", "lose": "#4682B4",
        "jackpot": "#7FFFD4", "gameover": "#FF4444", "menu": "#00308a"
    },
    "2": {
        "name": "Fire", "win": "#FFA500", "lose": "#8B0000",
        "jackpot": "#FFFF00", "gameover": "#FF0000", "menu": "#cc5800"
    },
    "3": {
        "name": "Neon", "win": "#39FF14", "lose": "#FF007F",
        "jackpot": "#FF00FF", "gameover": "#9D00FF", "menu": "#278a15"
    }
}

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

ART_COLORS = {
    "G": "FFD700",
    "R": "FF3333",
    "C": "00FFFF",
    "W": "FFFFFF",
    "S": "BFC7D5",
}


class TerminalSlotsApp(App):
    def build(self):
        self.title = "Terminal Slots"
        Window.clearcolor = (0.035, 0.045, 0.065, 1)

        self.score = 30
        self.spins = 0
        self.wins = 0
        self.losses = 0
        self.jackpots = 0
        self.mega_jackpots = 0
        self.biggest_win = 0
        self.theme_choice = "1"
        self.last_reward = None
        self.log_text = ""

        self.load_game()

        root = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )

        self.header = Label(
            text="[b][color=#00FFFF]TERMINAL SLOTS[/color][/b]",
            markup=True,
            font_size=sp(23),
            size_hint_y=None,
            height=dp(38)
        )
        root.add_widget(self.header)

        self.coins_label = Label(
            text="",
            markup=True,
            font_size=sp(18),
            size_hint_y=None,
            height=dp(30)
        )
        root.add_widget(self.coins_label)

        scroll = ScrollView(
            do_scroll_x=True,
            do_scroll_y=True,
            bar_width=dp(5)
        )
        self.output = Label(
            text="",
            markup=True,
            font_size=sp(13),
            halign="left",
            valign="top",
            size_hint=(None, None)
        )
        self.output.bind(texture_size=self._resize_output)
        scroll.add_widget(self.output)
        root.add_widget(scroll)

        self.command = TextInput(
            hint_text="Type a command (spin, daily, themes, stats)",
            multiline=False,
            size_hint_y=None,
            height=dp(46),
            font_size=sp(15)
        )
        self.command.bind(on_text_validate=self.run_command)
        root.add_widget(self.command)

        row1 = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        row1.add_widget(self.make_button("SPIN (10)", self.spin))
        row1.add_widget(self.make_button("DAILY +20", self.daily_reward))
        row1.add_widget(self.make_button("STATS", self.show_stats))
        root.add_widget(row1)

        row2 = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        row2.add_widget(self.make_button("THEME", self.next_theme))
        row2.add_widget(self.make_button("CLEAR", self.clear_log))
        row2.add_widget(self.make_button("SAVE", self.save_game))
        root.add_widget(row2)

        self.write("[b][color=#FFD700]Welcome to Terminal Slots![/color][/b]")
        self.show_machine()
        self.write("Spin costs 10 coins. Matching symbols win.")
        self.write("Commands: spin, daily, themes, stats, help")
        self.update_status()
        return root

    def _resize_output(self, *_):
        self.output.size = self.output.texture_size

    def make_button(self, caption, callback):
        button = Button(
            text=caption,
            font_size=sp(13),
            bold=True,
            background_normal="",
            background_color=(0.12, 0.22, 0.32, 1)
        )
        button.bind(on_release=lambda *_: callback())
        return button

    def color(self, hex_color, text):
        return f"[color={hex_color}]{text}[/color]"

    def write(self, text=""):
        self.log_text += text + "\n"
        self.log_text = self.log_text[-12000:]
        self.output.text = self.log_text
        Clock.schedule_once(self.scroll_to_bottom, 0.05)

    def scroll_to_bottom(self, *_):
        if self.output.parent:
            self.output.parent.scroll_y = 0

    def show_machine(self):
        for line in ART_LINES:
            for tag, color in ART_COLORS.items():
                line = line.replace(f"[{tag}]", f"[color=#{color}]")
                line = line.replace(f"[/{tag}]", "[/color]")
            self.write(line)

    def update_status(self):
        theme = THEMES[self.theme_choice]
        self.coins_label.text = (
            f"[b][color={theme['menu']}]COINS: {self.score}[/color][/b]"
        )

    def save_game(self, *_):
        folder = self.user_data_dir
        with open(os.path.join(folder, "savecasinOO.txt"), "w") as file:
            file.write(str(self.score))

        with open(os.path.join(folder, "statisticOss.txt"), "w") as file:
            file.write(
                f"{self.spins}\n{self.wins}\n{self.losses}\n"
                f"{self.jackpots}\n{self.mega_jackpots}\n{self.biggest_win}\n"
            )

        with open(os.path.join(folder, "themeEE.txt"), "w") as file:
            file.write(self.theme_choice)

        if self.last_reward:
            with open(os.path.join(folder, "DailyyRR.txt"), "w") as file:
                file.write(self.last_reward.isoformat())

        self.write("[color=#55DD77]Progress saved![/color]")
        self.update_status()

    def load_game(self):
        folder = self.user_data_dir
        try:
            with open(os.path.join(folder, "savecasinOO.txt"), "r") as file:
                self.score = max(0, int(file.read().strip()))
        except (FileNotFoundError, ValueError):
            pass

        try:
            with open(os.path.join(folder, "statisticOss.txt"), "r") as file:
                values = [int(value) for value in file.read().splitlines()]
            if len(values) == 6 and min(values) >= 0:
                (
                    self.spins, self.wins, self.losses, self.jackpots,
                    self.mega_jackpots, self.biggest_win
                ) = values
        except (FileNotFoundError, ValueError):
            pass

        try:
            with open(os.path.join(folder, "themeEE.txt"), "r") as file:
                choice = file.read().strip()
            if choice in THEMES:
                self.theme_choice = choice
        except FileNotFoundError:
            pass

        try:
            with open(os.path.join(folder, "DailyyRR.txt"), "r") as file:
                self.last_reward = date.fromisoformat(file.read().strip())
        except (FileNotFoundError, ValueError):
            pass

    def spin(self, *_):
        if self.score < 10:
            self.write("[color=#FF4444]Game over! Not enough coins.[/color]")
            return

        self.score -= 10
        self.spins += 1
        result = [random.choice(SYMBOLS) for _ in range(3)]
        self.write("")
        self.write("[b]  |  ".join(result) + "[/b]")

        if result[0] == result[1] == result[2] == "7️⃣":
            self.score += 100
            self.wins += 1
            self.mega_jackpots += 1
            self.biggest_win = max(self.biggest_win, 100)
            self.write(self.color(THEMES[self.theme_choice]["jackpot"],
                                  "MEGA JACKPOT!"))
        elif result[0] == result[1] == result[2]:
            self.score += 30
            self.wins += 1
            self.jackpots += 1
            self.biggest_win = max(self.biggest_win, 30)
            self.write(self.color(THEMES[self.theme_choice]["jackpot"],
                                  "JACKPOT!"))
        elif result[0] == result[1] or result[1] == result[2] or result[0] == result[2]:
            self.score += 20
            self.wins += 1
            self.biggest_win = max(self.biggest_win, 20)
            self.write(self.color(THEMES[self.theme_choice]["win"], "WIN!"))
        else:
            self.losses += 1
            self.write(self.color(THEMES[self.theme_choice]["lose"], "No win!"))

        self.write(f"Current coins: {self.score}")
        self.update_status()
        self.save_silently()

    def daily_reward(self, *_):
        today = date.today()
        if self.last_reward == today:
            self.write("[color=#FFD700]You've already claimed today's reward![/color]")
            return

        self.score += 20
        self.last_reward = today
        self.write("[b][color=#55DD77]Daily reward claimed! +20 coins![/color][/b]")
        self.update_status()
        self.save_silently()

    def show_stats(self, *_):
        self.write("")
        self.write("[b]====== STATISTICS ======[/b]")
        self.write(f"Total spins: {self.spins}")
        self.write(f"Wins: {self.wins}")
        self.write(f"Losses: {self.losses}")
        self.write(f"Normal jackpots: {self.jackpots}")
        self.write(f"Mega jackpots: {self.mega_jackpots}")
        self.write(f"Biggest win: {self.biggest_win}")
        self.write(f"Current coins: {self.score}")
        self.write("[b]========================[/b]")

    def next_theme(self, *_):
        choices = list(THEMES)
        index = choices.index(self.theme_choice)
        self.theme_choice = choices[(index + 1) % len(choices)]
        theme = THEMES[self.theme_choice]
        self.header.text = (
            f"[b][color={theme['menu']}]TERMINAL SLOTS — {theme['name']}[/color][/b]"
        )
        self.write(f"Theme changed to {theme['name']}!")
        self.update_status()
        self.save_silently()

    def clear_log(self, *_):
        self.log_text = ""
        self.output.text = ""

    def run_command(self, *_):
        command = self.command.text.strip().lower()
        self.command.text = ""
        if command in ("spin", "s"):
            self.spin()
        elif command in ("daily", "d"):
            self.daily_reward()
        elif command in ("themes", "theme", "t"):
            self.next_theme()
        elif command in ("stats", "statistics"):
            self.show_stats()
        elif command == "clear":
            self.clear_log()
        elif command == "help":
            self.write("Commands: spin, daily, themes, stats, clear, help")
        else:
            self.write("Unknown command. Type help.")

    def save_silently(self):
        folder = self.user_data_dir
        with open(os.path.join(folder, "savecasinOO.txt"), "w") as file:
            file.write(str(self.score))
        with open(os.path.join(folder, "statisticOss.txt"), "w") as file:
            file.write(
                f"{self.spins}\n{self.wins}\n{self.losses}\n"
                f"{self.jackpots}\n{self.mega_jackpots}\n{self.biggest_win}\n"
            )
        with open(os.path.join(folder, "themeEE.txt"), "w") as file:
            file.write(self.theme_choice)
        if self.last_reward:
            with open(os.path.join(folder, "DailyyRR.txt"), "w") as file:
                file.write(self.last_reward.isoformat())

    def on_pause(self):
        self.save_silently()
        return True

    def on_stop(self):
        self.save_silently()


if __name__ == "__main__":
    TerminalSlotsApp().run()
