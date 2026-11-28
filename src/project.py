"""
Esports Performance Tracker
Author: Daryl Culpepper

A graphical application for tracking esports match history,
player statistics, and competitive performance over time.

The window collects every piece of information. The program never
calls input(), because the project feedback asked for a real user
interface instead of typing answers into the VS Code terminal.
"""

import csv
import os
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Matplotlib draws the charts inside this same window.
# If it is not installed yet, the rest of the app still opens
# and the Charts page explains how to install it.
try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    MATPLOTLIB_READY = True
except ImportError:
    FigureCanvasTkAgg = None
    Figure = None
    MATPLOTLIB_READY = False


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

# Store the main application title in one place.
APP_TITLE = "Esports Performance Tracker"

# Define the initial window dimensions.
WINDOW_WIDTH = 1180
WINDOW_HEIGHT = 760

# Define the application's colors.
BACKGROUND_COLOR = "#10141F"
PANEL_COLOR = "#1A2233"
FIELD_COLOR = "#0F172A"
ACCENT_COLOR = "#38BDF8"
TEXT_COLOR = "#F8FAFC"
MUTED_COLOR = "#AAB4C5"
WIN_COLOR = "#34D399"
LOSS_COLOR = "#F87171"
BUTTON_COLOR = "#243049"

# A hero needs more than a couple of games before a win rate
# is fair to call "best" or "needs practice."
MIN_HERO_GAMES = 3

# These names are suggestions. The boxes still accept any game or mode.
GAME_SUGGESTIONS = [
    "Overwatch 2",
    "Valorant",
    "League of Legends",
    "Rocket League",
    "Marvel Rivals",
    "Counter-Strike 2",
]

MODE_SUGGESTIONS = [
    "Competitive",
    "Quick Play",
    "Tournament",
    "Scrim",
]

# Column names for the CSV file. Keeping them in one list means
# saving and loading always use the same order.
MATCH_FIELDS = [
    "match_id",
    "date",
    "game",
    "mode",
    "map_name",
    "hero",
    "result",
    "kills",
    "deaths",
    "assists",
    "notes",
]

# History table: id used in code, heading the user sees, width, alignment.
HISTORY_COLUMNS = [
    ("date", "Date", 100, "center"),
    ("game", "Game", 130, "w"),
    ("mode", "Mode", 110, "w"),
    ("map_name", "Map", 120, "w"),
    ("hero", "Hero", 110, "w"),
    ("result", "Result", 80, "center"),
    ("kills", "K", 50, "center"),
    ("deaths", "D", 50, "center"),
    ("assists", "A", 50, "center"),
    ("notes", "Notes", 200, "w"),
]

STAT_COLUMNS = [
    ("name", "Name", 140, "w"),
    ("games", "Games", 70, "center"),
    ("wins", "Wins", 70, "center"),
    ("losses", "Losses", 70, "center"),
    ("win_rate", "Win Rate", 90, "center"),
    ("kda", "KDA", 70, "center"),
]


# ============================================================
# SAVING AND LOADING
# ============================================================

def get_data_file_path():
    """Return the CSV path next to the project, not next to the terminal.

    The path is based on this file's location, so Run works from VS Code
    no matter which folder the terminal starts in. src/project.py means
    the project root is the parent of the src folder.
    """
    source_directory = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(source_directory)
    return os.path.join(project_root, "data", "matches.csv")


def clean_text(value):
    """Turn a missing CSV cell into an empty string."""
    if value is None:
        return ""
    return str(value).strip()


def convert_row(row):
    """Turn one CSV row into a match dictionary with real numbers."""
    result = clean_text(row.get("result")).title()
    if result not in ("Win", "Loss"):
        raise ValueError("Result must be Win or Loss.")

    return {
        "match_id": int(clean_text(row.get("match_id"))),
        "date": clean_text(row.get("date")),
        "game": clean_text(row.get("game")),
        "mode": clean_text(row.get("mode")),
        "map_name": clean_text(row.get("map_name")),
        "hero": clean_text(row.get("hero")),
        "result": result,
        "kills": int(clean_text(row.get("kills"))),
        "deaths": int(clean_text(row.get("deaths"))),
        "assists": int(clean_text(row.get("assists"))),
        "notes": clean_text(row.get("notes")),
    }


def load_matches(path):
    """Load saved matches. A missing file means the season has not started.

    Returns the match list and a warning string. One damaged row is skipped
    so a single bad line does not throw away the rest of the season.
    """
    if not os.path.exists(path):
        return [], ""

    matches = []
    skipped = 0

    try:
        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                # DictReader can yield a blank line as an empty row.
                if not row or not any(clean_text(value) for value in row.values()):
                    continue
                try:
                    matches.append(convert_row(row))
                except (ValueError, KeyError, TypeError):
                    skipped += 1
    except OSError as error:
        return [], f"Could not read saved matches.\n{error}"

    warning = ""
    if skipped:
        warning = (
            f"Skipped {skipped} saved row(s) that could not be read. "
            "The rest of the matches were loaded."
        )
    return matches, warning


def save_matches(path, matches):
    """Write the full match list back to the CSV file.

    The whole file is rewritten so deleted matches stay deleted
    the next time the program opens.
    """
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=MATCH_FIELDS)
        writer.writeheader()
        for match in matches:
            writer.writerow(match)


def next_match_id(matches):
    """Pick an id that is not already used."""
    if not matches:
        return 1
    return max(match["match_id"] for match in matches) + 1


# ============================================================
# FORM VALIDATION
# ============================================================

def parse_non_negative_int(text, label):
    """Read a kills, deaths, or assists box.

    String values are used on purpose. An empty number box stays blank
    until the player fills it in, instead of crashing on a blank number.
    """
    cleaned = text.strip()
    if cleaned == "":
        return None, f"{label} is required. Enter 0 if you had none."
    if not cleaned.isdigit():
        return None, f"{label} must be a whole number, 0 or higher."
    return int(cleaned), ""


def validate_match_fields(form):
    """Check the form and return (True, "") or (False, error message)."""
    date_text = form["date"].strip()
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
    except ValueError:
        return False, "Enter the date as YYYY-MM-DD, for example 2026-11-27."

    if form["game"].strip() == "":
        return False, "Enter the game you played."

    if form["mode"].strip() == "":
        return False, "Enter the mode, such as Competitive or Tournament."

    if form["hero"].strip() == "":
        return False, "Enter the hero, agent, or champion you played."

    result = form["result"].strip().title()
    if result not in ("Win", "Loss"):
        return False, "Choose Win or Loss."

    for label, key in (("Kills", "kills"), ("Deaths", "deaths"), ("Assists", "assists")):
        value, error = parse_non_negative_int(form[key], label)
        if value is None:
            return False, error

    return True, ""


def build_match_record(form, match_id):
    """Build a match dictionary after the form has already been checked."""
    return {
        "match_id": match_id,
        "date": form["date"].strip(),
        "game": form["game"].strip(),
        "mode": form["mode"].strip(),
        "map_name": form["map_name"].strip(),
        "hero": form["hero"].strip(),
        "result": form["result"].strip().title(),
        "kills": int(form["kills"].strip()),
        "deaths": int(form["deaths"].strip()),
        "assists": int(form["assists"].strip()),
        "notes": form["notes"].strip(),
    }


# ============================================================
# STATISTICS
# ============================================================

def kda_ratio(kills, deaths, assists):
    """Calculate (kills + assists) / deaths.

    Zero deaths cannot be used as a divisor. In that case the ratio is
    kills plus assists, which still shows how much impact the player had.
    """
    if deaths == 0:
        return float(kills + assists)
    return (kills + assists) / deaths


def calculate_record(matches):
    """Count wins, losses, and the overall win percentage."""
    wins = sum(1 for match in matches if match["result"] == "Win")
    losses = sum(1 for match in matches if match["result"] == "Loss")
    decided = wins + losses
    win_rate = (wins / decided * 100) if decided else 0
    return {
        "wins": wins,
        "losses": losses,
        "total": len(matches),
        "win_rate": win_rate,
    }


def calculate_totals(matches):
    """Add up kills, deaths, assists, and the overall KDA."""
    kills = sum(match["kills"] for match in matches)
    deaths = sum(match["deaths"] for match in matches)
    assists = sum(match["assists"] for match in matches)
    return {
        "kills": kills,
        "deaths": deaths,
        "assists": assists,
        "kda": kda_ratio(kills, deaths, assists),
    }


def calculate_streak(matches):
    """Count how many of the latest matches share the same result.

    Dates are stored as YYYY-MM-DD so sorting them as text is the same
    as sorting them in calendar order. The match id breaks ties on one day.
    """
    if not matches:
        return {"count": 0, "result": "", "label": "N/A"}

    ordered = sorted(matches, key=lambda match: (match["date"], match["match_id"]))
    latest_result = ordered[-1]["result"]
    count = 0

    for match in reversed(ordered):
        if match["result"] != latest_result:
            break
        count += 1

    if latest_result == "Win":
        word = "Win" if count == 1 else "Wins"
    else:
        word = "Loss" if count == 1 else "Losses"

    return {"count": count, "result": latest_result, "label": f"{count} {word}"}


def format_percent(percent, has_matches):
    """Show one decimal, or N/A when there is nothing to divide."""
    if not has_matches:
        return "N/A"
    return f"{percent:.1f}%"


def format_kda(kda, has_matches):
    """Show KDA with two decimals, or N/A when there are no matches."""
    if not has_matches:
        return "N/A"
    return f"{kda:.2f}"


def group_performance(matches, field_name):
    """Group matches by hero, map, or another text field.

    Names are grouped without caring about capitalization, so "tracer"
    and "Tracer" stay one hero. The first spelling the user typed is
    the spelling shown in the tables.
    """
    groups = {}

    for match in matches:
        raw_name = clean_text(match.get(field_name))
        if raw_name == "":
            raw_name = "Unknown"

        key = raw_name.casefold()
        if key not in groups:
            groups[key] = {
                "name": raw_name,
                "games": 0,
                "wins": 0,
                "losses": 0,
                "kills": 0,
                "deaths": 0,
                "assists": 0,
            }

        group = groups[key]
        group["games"] += 1
        if match["result"] == "Win":
            group["wins"] += 1
        else:
            group["losses"] += 1
        group["kills"] += match["kills"]
        group["deaths"] += match["deaths"]
        group["assists"] += match["assists"]

    rows = []
    for group in groups.values():
        decided = group["wins"] + group["losses"]
        group["win_rate"] = (group["wins"] / decided * 100) if decided else 0
        group["kda"] = kda_ratio(group["kills"], group["deaths"], group["assists"])
        rows.append(group)

    # Most played names come first. Win rate breaks a tie.
    rows.sort(key=lambda row: (-row["games"], -row["win_rate"], row["name"].casefold()))
    return rows


def hero_pool(hero_rows):
    """Prefer heroes with enough games for a meaningful win rate."""
    qualified = [row for row in hero_rows if row["games"] >= MIN_HERO_GAMES]
    if qualified:
        return qualified
    return list(hero_rows)


def strongest_hero(hero_rows):
    """Return the hero with the best win rate in the comparison pool."""
    pool = hero_pool(hero_rows)
    if not pool:
        return None
    return max(pool, key=lambda row: (row["win_rate"], row["games"]))


def weakest_hero(hero_rows):
    """Return the hero who most needs practice, when there is someone else to compare."""
    pool = hero_pool(hero_rows)
    if len(pool) < 2:
        return None
    return min(pool, key=lambda row: (row["win_rate"], -row["games"]))


def build_hero_insight(matches):
    """Write the dashboard sentence that tells the player what to practice."""
    heroes = group_performance(matches, "hero")
    best = strongest_hero(heroes)
    worst = weakest_hero(heroes)

    if best is None:
        return (
            "Record a few matches and this panel will name your strongest hero "
            "and the hero that needs practice."
        )

    message = (
        f"{best['name']} is your strongest hero right now, with a "
        f"{best['win_rate']:.1f}% win rate over {best['games']} games."
    )
    if worst is not None and worst["name"].casefold() != best["name"].casefold():
        message += (
            f" {worst['name']} is the hero to practice next, with a "
            f"{worst['win_rate']:.1f}% win rate over {worst['games']} games."
        )
    return message


def build_trend(matches):
    """Build the running win rate after each match, oldest first."""
    ordered = sorted(matches, key=lambda match: (match["date"], match["match_id"]))
    points = []
    wins = 0

    for index, match in enumerate(ordered, start=1):
        if match["result"] == "Win":
            wins += 1
        points.append({
            "date": match["date"],
            "result": match["result"],
            "win_rate": wins / index * 100,
        })

    return points


def unique_values(matches, field_name):
    """List the distinct names in a field, ignoring capitalization."""
    seen = {}
    for match in matches:
        value = clean_text(match.get(field_name))
        if value == "":
            continue
        seen.setdefault(value.casefold(), value)
    return [seen[key] for key in sorted(seen)]


def sort_newest_first(matches):
    """Return matches with the latest date at the top of a table."""
    return sorted(matches, key=lambda match: (match["date"], match["match_id"]), reverse=True)


# ============================================================
# EXAMPLE SEASON
# ============================================================

def build_example_matches():
    """Create a fictional Overwatch season for previewing the app.

    These are sample records, not real matches. The results are spread
    across heroes on purpose: Tracer wins often, and Reinhardt does not,
    so the charts have a clear story to show in a demonstration.
    """
    # date, map, hero, result, kills, deaths, assists, notes
    rows = [
        ("2026-11-02", "King's Row", "Reinhardt", "Loss", 8, 12, 10, "Shields broke before the fight started"),
        ("2026-11-02", "Dorado", "Reinhardt", "Loss", 6, 11, 14, ""),
        ("2026-11-03", "Ilios", "Tracer", "Win", 22, 8, 3, ""),
        ("2026-11-04", "Eichenwalde", "Ana", "Win", 6, 7, 18, ""),
        ("2026-11-05", "Junkertown", "Tracer", "Win", 19, 6, 5, ""),
        ("2026-11-06", "Rialto", "Sojourn", "Win", 21, 9, 2, ""),
        ("2026-11-07", "King's Row", "Kiriko", "Win", 4, 6, 20, ""),
        ("2026-11-08", "Dorado", "Tracer", "Loss", 14, 11, 4, "Caught out of position on the flank"),
        ("2026-11-09", "Ilios", "Ana", "Loss", 3, 9, 15, ""),
        ("2026-11-10", "Eichenwalde", "Reinhardt", "Win", 11, 8, 16, ""),
        ("2026-11-12", "Junkertown", "Tracer", "Win", 27, 5, 6, ""),
        ("2026-11-13", "Rialto", "Sojourn", "Win", 18, 7, 3, ""),
        ("2026-11-15", "King's Row", "Ana", "Win", 5, 6, 22, ""),
        ("2026-11-16", "Dorado", "Sojourn", "Loss", 15, 12, 1, ""),
        ("2026-11-18", "Ilios", "Kiriko", "Loss", 2, 8, 17, ""),
        ("2026-11-20", "Eichenwalde", "Reinhardt", "Loss", 7, 13, 11, ""),
        ("2026-11-22", "Junkertown", "Ana", "Loss", 4, 10, 12, ""),
        ("2026-11-24", "Rialto", "Tracer", "Win", 21, 7, 4, ""),
        ("2026-11-26", "King's Row", "Tracer", "Win", 23, 5, 6, ""),
        ("2026-11-27", "Dorado", "Tracer", "Win", 26, 4, 5, "Strong ultimate timing on the last fight"),
    ]

    matches = []
    for index, row in enumerate(rows, start=1):
        date, map_name, hero, result, kills, deaths, assists, notes = row
        matches.append({
            "match_id": index,
            "date": date,
            "game": "Overwatch 2",
            "mode": "Competitive",
            "map_name": map_name,
            "hero": hero,
            "result": result,
            "kills": kills,
            "deaths": deaths,
            "assists": assists,
            "notes": notes,
        })
    return matches


# ============================================================
# MAIN APPLICATION CLASS
# ============================================================

class EsportsTracker:
    """Create and manage the graphical esports tracker."""

    def __init__(self, root):
        # Save the main Tkinter window for the other methods.
        self.root = root
        self.data_path = get_data_file_path()
        self.matches, self.load_warning = load_matches(self.data_path)

        # These stay empty until the player opens a page that needs them.
        self.figure = None
        self.chart_canvas = None
        self.history_tree = None
        self.nav_buttons = {}

        self.root.title(APP_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(1000, 660)
        self.root.configure(bg=BACKGROUND_COLOR)

        self.configure_styles()
        self.create_header()
        self.create_status_bar()
        self.create_body()
        self.show_page("dashboard")
        self.update_status()

        # Show a dialog only after the window exists, so the warning
        # is part of the interface instead of a terminal traceback.
        if self.load_warning:
            messagebox.showwarning("Saved matches", self.load_warning)

    def configure_styles(self):
        """Style the tables so they match the dark dashboard."""
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=PANEL_COLOR,
            fieldbackground=PANEL_COLOR,
            foreground=TEXT_COLOR,
            rowheight=28,
            borderwidth=0,
            font=("Arial", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=BUTTON_COLOR,
            foreground=ACCENT_COLOR,
            font=("Arial", 10, "bold"),
            relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", "#164E63")],
            foreground=[("selected", TEXT_COLOR)],
        )
        style.configure(
            "Vertical.TScrollbar",
            background=BUTTON_COLOR,
            troughcolor=BACKGROUND_COLOR,
            arrowcolor=TEXT_COLOR,
            borderwidth=0,
        )

        # The dropdown list for a combo box is a separate listbox.
        self.root.option_add("*TCombobox*Listbox.background", FIELD_COLOR)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT_COLOR)
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#164E63")
        self.root.option_add("*TCombobox*Listbox.selectForeground", TEXT_COLOR)

    def create_header(self):
        """Build the title bar across the top of the window."""
        self.header = tk.Frame(self.root, bg=PANEL_COLOR, height=74)
        self.header.pack(side="top", fill="x")
        self.header.pack_propagate(False)

        title = tk.Label(
            self.header,
            text="ESPORTS PERFORMANCE TRACKER",
            font=("Arial", 18, "bold"),
            fg=ACCENT_COLOR,
            bg=PANEL_COLOR,
        )
        title.pack(side="left", padx=22, pady=18)

        subtitle = tk.Label(
            self.header,
            text="COMPETITIVE PERFORMANCE ANALYTICS",
            font=("Arial", 9),
            fg=TEXT_COLOR,
            bg=PANEL_COLOR,
        )
        subtitle.pack(side="right", padx=22)

        # A thin accent line separates the title from the pages below it.
        accent_line = tk.Frame(self.root, bg=ACCENT_COLOR, height=3)
        accent_line.pack(side="top", fill="x")

    def create_status_bar(self):
        """Build the line at the bottom that reports how many matches are saved."""
        self.status_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 9),
            fg=MUTED_COLOR,
            bg="#0B1020",
            anchor="w",
            padx=12,
            pady=6,
        )
        # Pack the status bar before the body so it stays visible
        # while the pages expand to fill the leftover space.
        self.status_label.pack(side="bottom", fill="x")

    def create_body(self):
        """Build the side navigation and the area where pages are drawn."""
        self.body = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        self.body.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.body, bg=PANEL_COLOR, width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        menu_label = tk.Label(
            self.sidebar,
            text="NAVIGATE",
            font=("Arial", 9, "bold"),
            fg=MUTED_COLOR,
            bg=PANEL_COLOR,
        )
        menu_label.pack(anchor="w", padx=18, pady=(18, 8))

        # Each tuple is the internal page name and the button text.
        pages = [
            ("dashboard", "Dashboard"),
            ("record", "Record Match"),
            ("history", "Match History"),
            ("statistics", "Statistics"),
            ("charts", "Charts"),
        ]
        for page_name, label in pages:
            button = tk.Button(
                self.sidebar,
                text=label,
                command=lambda page_name=page_name: self.show_page(page_name),
                font=("Arial", 11, "bold"),
                bg=BUTTON_COLOR,
                fg=TEXT_COLOR,
                activebackground=ACCENT_COLOR,
                activeforeground="#0B1220",
                relief="flat",
                bd=0,
                anchor="w",
                padx=16,
                pady=10,
                cursor="hand2",
            )
            button.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[page_name] = button

        self.content = tk.Frame(self.body, bg=BACKGROUND_COLOR)
        self.content.pack(side="left", fill="both", expand=True, padx=24, pady=18)

    def update_status(self):
        """Refresh the saved-match count shown along the bottom."""
        count = len(self.matches)
        noun = "match" if count == 1 else "matches"
        self.status_label.configure(
            text=f"  {count} {noun} saved in data/matches.csv"
        )

    def set_active_nav(self, page_name):
        """Highlight the button for the page that is open."""
        for name, button in self.nav_buttons.items():
            if name == page_name:
                button.configure(bg=ACCENT_COLOR, fg="#0B1220")
            else:
                button.configure(bg=BUTTON_COLOR, fg=TEXT_COLOR)

    def show_page(self, page_name):
        """Clear the content area and build the requested page.

        Pages are rebuilt from self.matches every time they open, so a
        match saved on the form shows up on the dashboard, statistics,
        and charts without a separate refresh step.
        """
        self.figure = None
        self.chart_canvas = None
        self.history_tree = None

        for child in self.content.winfo_children():
            child.destroy()

        self.set_active_nav(page_name)

        pages = {
            "dashboard": self.build_dashboard,
            "record": self.build_record_page,
            "history": self.build_history_page,
            "statistics": self.build_statistics_page,
            "charts": self.build_charts_page,
        }
        pages[page_name]()

    def make_button(self, parent, text, command, primary=False, danger=False):
        """Create a flat button in one of the app's three styles."""
        if primary:
            background = ACCENT_COLOR
            foreground = "#0B1220"
            active = "#7DD3FC"
        elif danger:
            background = "#3F1D24"
            foreground = LOSS_COLOR
            active = "#7F1D1D"
        else:
            background = BUTTON_COLOR
            foreground = TEXT_COLOR
            active = "#334155"

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 11, "bold"),
            bg=background,
            fg=foreground,
            activebackground=active,
            activeforeground=foreground if not primary else "#0B1220",
            relief="flat",
            bd=0,
            padx=14,
            pady=8,
            cursor="hand2",
        )

    def add_page_title(self, title, subtitle):
        """Place the heading and short description at the top of a page."""
        heading = tk.Label(
            self.content,
            text=title,
            font=("Arial", 22, "bold"),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR,
        )
        heading.pack(anchor="w")

        description = tk.Label(
            self.content,
            text=subtitle,
            font=("Arial", 11),
            fg=MUTED_COLOR,
            bg=BACKGROUND_COLOR,
            wraplength=820,
            justify="left",
        )
        description.pack(anchor="w", pady=(4, 14))

    def create_table(self, parent, columns, height, selectmode):
        """Build a dark table and color wins green and losses red."""
        tree = ttk.Treeview(
            parent,
            columns=[column[0] for column in columns],
            show="headings",
            height=height,
            selectmode=selectmode,
        )
        for column_id, heading, width, anchor in columns:
            tree.heading(column_id, text=heading)
            tree.column(column_id, width=width, anchor=anchor, stretch=True)

        tree.tag_configure("Win", foreground=WIN_COLOR)
        tree.tag_configure("Loss", foreground=LOSS_COLOR)
        return tree

    # --------------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------------

    def build_dashboard(self):
        """Show the season summary, recent matches, and what to practice."""
        self.add_page_title(
            "Performance Dashboard",
            "A snapshot of the matches saved on this computer. "
            "Record a match and these numbers update the next time you open this page.",
        )

        record = calculate_record(self.matches)
        totals = calculate_totals(self.matches)
        streak = calculate_streak(self.matches)
        has_matches = record["total"] > 0

        cards = tk.Frame(self.content, bg=BACKGROUND_COLOR)
        cards.pack(fill="x")

        card_values = [
            ("PLAYED", str(record["total"]) if has_matches else "0"),
            ("WINS", str(record["wins"]) if has_matches else "0"),
            ("LOSSES", str(record["losses"]) if has_matches else "0"),
            ("WIN RATE", format_percent(record["win_rate"], has_matches)),
            ("STREAK", streak["label"]),
            ("KDA", format_kda(totals["kda"], has_matches)),
        ]
        for column, (label, value) in enumerate(card_values):
            self.create_stat_card(cards, label, value, column)

        lower = tk.Frame(self.content, bg=BACKGROUND_COLOR)
        lower.pack(fill="both", expand=True, pady=(16, 8))

        self.build_recent_panel(lower)
        self.build_insight_panel(lower)
        self.build_dashboard_actions()

    def create_stat_card(self, parent, label, value, column):
        """Draw one summary number, such as win rate or KDA."""
        card = tk.Frame(parent, bg=PANEL_COLOR, padx=12, pady=12)
        card.grid(row=0, column=column, padx=5, sticky="nsew")
        parent.grid_columnconfigure(column, weight=1)

        label_widget = tk.Label(
            card,
            text=label,
            font=("Arial", 8, "bold"),
            fg=MUTED_COLOR,
            bg=PANEL_COLOR,
        )
        label_widget.pack(anchor="w")

        value_widget = tk.Label(
            card,
            text=value,
            font=("Arial", 18, "bold"),
            fg=ACCENT_COLOR,
            bg=PANEL_COLOR,
        )
        value_widget.pack(anchor="w", pady=(6, 0))

    def build_recent_panel(self, parent):
        """List the five newest matches on the dashboard."""
        panel = tk.Frame(parent, bg=PANEL_COLOR, padx=14, pady=12)
        panel.pack(side="left", fill="both", expand=True)

        title = tk.Label(
            panel,
            text="RECENT MATCHES",
            font=("Arial", 9, "bold"),
            fg=MUTED_COLOR,
            bg=PANEL_COLOR,
        )
        title.pack(anchor="w", pady=(0, 8))

        if not self.matches:
            empty = tk.Label(
                panel,
                text="No matches yet. Record one, or load the example season.",
                font=("Arial", 11),
                fg=TEXT_COLOR,
                bg=PANEL_COLOR,
                wraplength=420,
                justify="left",
            )
            empty.pack(anchor="w", pady=12)
            return

        columns = [
            ("date", "Date", 100, "center"),
            ("game", "Game", 120, "w"),
            ("hero", "Hero", 110, "w"),
            ("result", "Result", 80, "center"),
            ("map_name", "Map", 120, "w"),
        ]
        # The dashboard preview does not select rows. Deleting happens
        # on the Match History page, where that action is labeled.
        tree = self.create_table(panel, columns, height=6, selectmode="none")
        tree.pack(fill="both", expand=True)

        for match in sort_newest_first(self.matches)[:5]:
            map_name = match["map_name"] if match["map_name"] else "-"
            tree.insert(
                "",
                "end",
                values=(match["date"], match["game"], match["hero"], match["result"], map_name),
                tags=(match["result"],),
            )

    def build_insight_panel(self, parent):
        """Explain the strongest hero and the hero that needs practice."""
        panel = tk.Frame(parent, bg=PANEL_COLOR, padx=16, pady=12, width=320)
        panel.pack(side="right", fill="y", padx=(12, 0))

        title = tk.Label(
            panel,
            text="WHAT TO PRACTICE",
            font=("Arial", 9, "bold"),
            fg=MUTED_COLOR,
            bg=PANEL_COLOR,
        )
        title.pack(anchor="w", pady=(0, 8))

        insight = tk.Label(
            panel,
            text=build_hero_insight(self.matches),
            font=("Arial", 12),
            fg=TEXT_COLOR,
            bg=PANEL_COLOR,
            wraplength=290,
            justify="left",
        )
        insight.pack(anchor="w")

        rule = tk.Label(
            panel,
            text=(
                f"Heroes with at least {MIN_HERO_GAMES} games are compared first, "
                "so one lucky game does not decide the result."
            ),
            font=("Arial", 9),
            fg=MUTED_COLOR,
            bg=PANEL_COLOR,
            wraplength=290,
            justify="left",
        )
        rule.pack(anchor="w", pady=(12, 0))

    def build_dashboard_actions(self):
        """Offer the next useful actions without leaving the dashboard."""
        actions = tk.Frame(self.content, bg=BACKGROUND_COLOR)
        actions.pack(fill="x", pady=(8, 0))

        record_button = self.make_button(
            actions,
            "Record a Match",
            lambda: self.show_page("record"),
            primary=True,
        )
        record_button.pack(side="left", padx=(0, 8))

        example_button = self.make_button(
            actions,
            "Load Example Season",
            self.load_example_season,
        )
        example_button.pack(side="left", padx=8)

        clear_button = self.make_button(
            actions,
            "Clear Season",
            self.clear_season,
            danger=True,
        )
        clear_button.pack(side="left", padx=8)

    def load_example_season(self):
        """Replace saved matches with the fictional Overwatch season."""
        answer = messagebox.askyesno(
            "Load Example Season",
            "This replaces the matches currently saved on this computer "
            "with a fictional Overwatch 2 season, so you can preview the "
            "statistics and charts.\n\nContinue?",
        )
        if not answer:
            return

        self.matches = build_example_matches()
        try:
            save_matches(self.data_path, self.matches)
        except OSError as error:
            messagebox.showerror("Save failed", f"The example season could not be saved.\n{error}")
            return

        self.update_status()
        self.show_page("dashboard")

    def clear_season(self):
        """Delete every saved match after the player confirms it."""
        if not self.matches:
            messagebox.showinfo("Clear Season", "There are no saved matches to clear.")
            return

        answer = messagebox.askyesno(
            "Clear Season",
            "This permanently removes every saved match from this computer. Continue?",
        )
        if not answer:
            return

        previous = list(self.matches)
        self.matches = []
        try:
            save_matches(self.data_path, self.matches)
        except OSError as error:
            self.matches = previous
            messagebox.showerror("Save failed", f"The matches could not be cleared.\n{error}")
            return

        self.update_status()
        self.show_page("dashboard")

    # --------------------------------------------------------
    # RECORD A MATCH
    # --------------------------------------------------------

    def build_record_page(self):
        """Build the form that collects one match without using the terminal."""
        self.add_page_title(
            "Record a Match",
            "Fill in the boxes and save. The match is written to data/matches.csv "
            "and included in the dashboard, statistics, and charts.",
        )

        # Today's date is filled in because most matches are logged the day they are played.
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.game_var = tk.StringVar(value="Overwatch 2")
        self.mode_var = tk.StringVar(value="Competitive")
        self.map_var = tk.StringVar()
        self.hero_var = tk.StringVar()
        self.result_var = tk.StringVar(value="Win")
        self.kills_var = tk.StringVar()
        self.deaths_var = tk.StringVar()
        self.assists_var = tk.StringVar()
        self.notes_var = tk.StringVar()

        form = tk.Frame(self.content, bg=PANEL_COLOR, padx=20, pady=16)
        form.pack(fill="x")
        form.grid_columnconfigure(1, weight=1)

        self.add_labeled_entry(form, 0, "Date (YYYY-MM-DD)", self.date_var)
        self.add_labeled_combo(form, 1, "Game", self.game_var, GAME_SUGGESTIONS)
        self.add_labeled_combo(form, 2, "Mode", self.mode_var, MODE_SUGGESTIONS)
        self.add_labeled_entry(form, 3, "Map", self.map_var)
        self.hero_entry = self.add_labeled_entry(form, 4, "Hero / Agent", self.hero_var)
        self.add_result_selector(form, 5)
        self.add_score_row(form, 6)
        self.add_labeled_entry(form, 7, "Notes", self.notes_var)

        actions = tk.Frame(form, bg=PANEL_COLOR)
        actions.grid(row=8, column=1, sticky="w", pady=(12, 4))

        save_button = self.make_button(actions, "Save Match", self.save_new_match, primary=True)
        save_button.pack(side="left")

        # This message changes after a successful save. Errors use a dialog
        # so a mistake is hard to miss while recording a demonstration.
        self.form_message = tk.Label(
            form,
            text="",
            font=("Arial", 10),
            fg=WIN_COLOR,
            bg=PANEL_COLOR,
            wraplength=640,
            justify="left",
        )
        self.form_message.grid(row=9, column=1, sticky="w", pady=(8, 0))

    def add_labeled_entry(self, parent, row, label_text, variable):
        """Place a text label and a single-line box on the form."""
        label = tk.Label(
            parent,
            text=label_text,
            font=("Arial", 11),
            fg=TEXT_COLOR,
            bg=PANEL_COLOR,
        )
        label.grid(row=row, column=0, sticky="w", pady=6, padx=(0, 16))

        entry = tk.Entry(
            parent,
            textvariable=variable,
            font=("Arial", 11),
            bg=FIELD_COLOR,
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            relief="flat",
            highlightthickness=1,
            highlightbackground="#334155",
            highlightcolor=ACCENT_COLOR,
        )
        entry.grid(row=row, column=1, sticky="ew", pady=6, ipady=5)
        return entry

    def add_labeled_combo(self, parent, row, label_text, variable, suggestions):
        """Place a box that offers suggestions and still allows typing."""
        label = tk.Label(
            parent,
            text=label_text,
            font=("Arial", 11),
            fg=TEXT_COLOR,
            bg=PANEL_COLOR,
        )
        label.grid(row=row, column=0, sticky="w", pady=6, padx=(0, 16))

        combo = ttk.Combobox(
            parent,
            textvariable=variable,
            values=suggestions,
            font=("Arial", 11),
        )
        combo.grid(row=row, column=1, sticky="ew", pady=6, ipady=3)
        return combo

    def add_result_selector(self, parent, row):
        """Let the player choose Win or Loss with radio buttons."""
        label = tk.Label(
            parent,
            text="Result",
            font=("Arial", 11),
            fg=TEXT_COLOR,
            bg=PANEL_COLOR,
        )
        label.grid(row=row, column=0, sticky="w", pady=6, padx=(0, 16))

        choices = tk.Frame(parent, bg=PANEL_COLOR)
        choices.grid(row=row, column=1, sticky="w", pady=6)

        win_button = tk.Radiobutton(
            choices,
            text="Win",
            variable=self.result_var,
            value="Win",
            font=("Arial", 11, "bold"),
            bg=PANEL_COLOR,
            fg=WIN_COLOR,
            selectcolor=FIELD_COLOR,
            activebackground=PANEL_COLOR,
            activeforeground=WIN_COLOR,
            cursor="hand2",
        )
        win_button.pack(side="left", padx=(0, 18))

        loss_button = tk.Radiobutton(
            choices,
            text="Loss",
            variable=self.result_var,
            value="Loss",
            font=("Arial", 11, "bold"),
            bg=PANEL_COLOR,
            fg=LOSS_COLOR,
            selectcolor=FIELD_COLOR,
            activebackground=PANEL_COLOR,
            activeforeground=LOSS_COLOR,
            cursor="hand2",
        )
        loss_button.pack(side="left")

    def add_score_row(self, parent, row):
        """Place kills, deaths, and assists on one score line."""
        label = tk.Label(
            parent,
            text="Kills / Deaths / Assists",
            font=("Arial", 11),
            fg=TEXT_COLOR,
            bg=PANEL_COLOR,
        )
        label.grid(row=row, column=0, sticky="w", pady=6, padx=(0, 16))

        scores = tk.Frame(parent, bg=PANEL_COLOR)
        scores.grid(row=row, column=1, sticky="w", pady=6)

        for caption, variable in (
            ("Kills", self.kills_var),
            ("Deaths", self.deaths_var),
            ("Assists", self.assists_var),
        ):
            box = tk.Frame(scores, bg=PANEL_COLOR)
            box.pack(side="left", padx=(0, 16))

            caption_label = tk.Label(
                box,
                text=caption,
                font=("Arial", 8),
                fg=MUTED_COLOR,
                bg=PANEL_COLOR,
            )
            caption_label.pack(anchor="w")

            entry = tk.Entry(
                box,
                textvariable=variable,
                width=8,
                font=("Arial", 11),
                bg=FIELD_COLOR,
                fg=TEXT_COLOR,
                insertbackground=TEXT_COLOR,
                relief="flat",
                highlightthickness=1,
                highlightbackground="#334155",
                highlightcolor=ACCENT_COLOR,
            )
            entry.pack(ipady=5)

    def save_new_match(self):
        """Validate the form, add the match, and write the CSV file."""
        form = {
            "date": self.date_var.get(),
            "game": self.game_var.get(),
            "mode": self.mode_var.get(),
            "map_name": self.map_var.get(),
            "hero": self.hero_var.get(),
            "result": self.result_var.get(),
            "kills": self.kills_var.get(),
            "deaths": self.deaths_var.get(),
            "assists": self.assists_var.get(),
            "notes": self.notes_var.get(),
        }

        valid, message = validate_match_fields(form)
        if not valid:
            messagebox.showerror("Check the match form", message)
            return

        match = build_match_record(form, next_match_id(self.matches))
        self.matches.append(match)

        try:
            save_matches(self.data_path, self.matches)
        except OSError as error:
            # Drop the unsaved match so the screen matches the file.
            self.matches.pop()
            messagebox.showerror("Save failed", f"The match could not be saved.\n{error}")
            return

        self.update_status()
        self.reset_entry_fields()
        self.form_message.configure(
            text="Match saved. The dashboard, statistics, and charts now include it."
        )

    def reset_entry_fields(self):
        """Clear the boxes that usually change from match to match.

        Game and mode stay filled in so logging a series is faster.
        The date also stays, since a session is often the same day.
        """
        self.map_var.set("")
        self.hero_var.set("")
        self.kills_var.set("")
        self.deaths_var.set("")
        self.assists_var.set("")
        self.notes_var.set("")
        self.hero_entry.focus_set()

    # --------------------------------------------------------
    # MATCH HISTORY
    # --------------------------------------------------------

    def build_history_page(self):
        """Show every saved match, with filters and a delete action."""
        self.add_page_title(
            "Match History",
            "Filter the saved matches, or select one and delete it if it was entered by mistake. "
            "You can also press the Delete key while a row is selected.",
        )

        filters = tk.Frame(self.content, bg=BACKGROUND_COLOR)
        filters.pack(fill="x", pady=(0, 8))

        self.history_game_var = tk.StringVar(value="All Games")
        self.history_hero_var = tk.StringVar(value="All Heroes")
        self.history_result_var = tk.StringVar(value="All Results")

        self.history_game_filter = self.add_filter_box(
            filters, "Game", self.history_game_var
        )
        self.history_hero_filter = self.add_filter_box(
            filters, "Hero", self.history_hero_var
        )
        self.history_result_filter = self.add_filter_box(
            filters, "Result", self.history_result_var
        )

        table_frame = tk.Frame(self.content, bg=PANEL_COLOR)
        table_frame.pack(fill="both", expand=True)

        self.history_tree = self.create_table(
            table_frame,
            HISTORY_COLUMNS,
            height=12,
            selectmode="browse",
        )
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.history_tree.bind("<Delete>", lambda event: self.delete_selected_match())

        footer = tk.Frame(self.content, bg=BACKGROUND_COLOR)
        footer.pack(fill="x", pady=(10, 0))

        delete_button = self.make_button(
            footer,
            "Delete Selected",
            self.delete_selected_match,
            danger=True,
        )
        delete_button.pack(side="left")

        self.history_count_label = tk.Label(
            footer,
            text="",
            font=("Arial", 10),
            fg=MUTED_COLOR,
            bg=BACKGROUND_COLOR,
        )
        self.history_count_label.pack(side="left", padx=14)

        # Bind after the table exists so the first selection does not
        # try to refresh a table that has not been created yet.
        for combo in (
            self.history_game_filter,
            self.history_hero_filter,
            self.history_result_filter,
        ):
            combo.bind("<<ComboboxSelected>>", lambda event: self.refresh_history_table())

        self.refresh_history_table()

    def add_filter_box(self, parent, caption, variable):
        """Add one read-only filter dropdown to the history filters row."""
        block = tk.Frame(parent, bg=BACKGROUND_COLOR)
        block.pack(side="left", padx=(0, 16))

        label = tk.Label(
            block,
            text=caption,
            font=("Arial", 8, "bold"),
            fg=MUTED_COLOR,
            bg=BACKGROUND_COLOR,
        )
        label.pack(anchor="w")

        combo = ttk.Combobox(
            block,
            textvariable=variable,
            state="readonly",
            width=18,
            font=("Arial", 10),
        )
        combo.pack(anchor="w", pady=(2, 0))
        return combo

    def replace_filter_options(self, combo, variable, all_label, options):
        """Refresh a filter list and reset it if the current choice disappeared."""
        values = [all_label] + options
        combo["values"] = values
        if variable.get() not in values:
            variable.set(all_label)

    def refresh_history_table(self):
        """Fill the history table from the current filters."""
        self.replace_filter_options(
            self.history_game_filter,
            self.history_game_var,
            "All Games",
            unique_values(self.matches, "game"),
        )
        self.replace_filter_options(
            self.history_hero_filter,
            self.history_hero_var,
            "All Heroes",
            unique_values(self.matches, "hero"),
        )
        self.replace_filter_options(
            self.history_result_filter,
            self.history_result_var,
            "All Results",
            ["Win", "Loss"],
        )

        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        game_filter = self.history_game_var.get()
        hero_filter = self.history_hero_var.get()
        result_filter = self.history_result_var.get()
        shown = 0

        for match in sort_newest_first(self.matches):
            if game_filter != "All Games" and match["game"].casefold() != game_filter.casefold():
                continue
            if hero_filter != "All Heroes" and match["hero"].casefold() != hero_filter.casefold():
                continue
            if result_filter != "All Results" and match["result"] != result_filter:
                continue

            map_name = match["map_name"] if match["map_name"] else "-"
            # The row id is the match id, which makes Delete able to find it.
            self.history_tree.insert(
                "",
                "end",
                iid=str(match["match_id"]),
                values=(
                    match["date"],
                    match["game"],
                    match["mode"],
                    map_name,
                    match["hero"],
                    match["result"],
                    match["kills"],
                    match["deaths"],
                    match["assists"],
                    match["notes"],
                ),
                tags=(match["result"],),
            )
            shown += 1

        if shown == 0:
            text = "No matches fit these filters."
        elif shown == 1:
            text = "1 match shown."
        else:
            text = f"{shown} matches shown."
        self.history_count_label.configure(text=text)

    def delete_selected_match(self):
        """Remove the selected match from memory and from the CSV file."""
        if self.history_tree is None:
            return

        selected = self.history_tree.selection()
        if not selected:
            messagebox.showwarning("Delete Match", "Select a match in the table first.")
            return

        match_id = int(selected[0])
        match = next(item for item in self.matches if item["match_id"] == match_id)
        answer = messagebox.askyesno(
            "Delete Match",
            f"Delete the {match['date']} {match['hero']} {match['result'].lower()}?",
        )
        if not answer:
            return

        previous = list(self.matches)
        self.matches = [item for item in self.matches if item["match_id"] != match_id]
        try:
            save_matches(self.data_path, self.matches)
        except OSError as error:
            self.matches = previous
            messagebox.showerror("Save failed", f"The match could not be deleted.\n{error}")
            return

        self.update_status()
        self.refresh_history_table()

    # --------------------------------------------------------
    # STATISTICS
    # --------------------------------------------------------

    def build_statistics_page(self):
        """Show overall numbers plus a breakdown by hero and by map."""
        self.add_page_title(
            "Player Statistics",
            "Win rate is wins divided by matches. KDA is (kills + assists) / deaths. "
            "The same calculations feed the dashboard cards, so the numbers stay consistent.",
        )

        if not self.matches:
            empty = tk.Label(
                self.content,
                text="Record a match to start building your statistics.",
                font=("Arial", 12),
                fg=TEXT_COLOR,
                bg=BACKGROUND_COLOR,
            )
            empty.pack(anchor="w", pady=8)
            return

        record = calculate_record(self.matches)
        totals = calculate_totals(self.matches)
        summary = (
            f"{record['wins']} wins and {record['losses']} losses "
            f"in {record['total']} matches "
            f"({format_percent(record['win_rate'], True)} win rate). "
            f"Kills {totals['kills']}, deaths {totals['deaths']}, "
            f"assists {totals['assists']}, KDA {format_kda(totals['kda'], True)}."
        )
        summary_label = tk.Label(
            self.content,
            text=summary,
            font=("Arial", 12),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR,
            wraplength=860,
            justify="left",
        )
        summary_label.pack(anchor="w", pady=(0, 12))

        self.build_stat_table("HEROES", group_performance(self.matches, "hero"))
        self.build_stat_table("MAPS", group_performance(self.matches, "map_name"))

    def build_stat_table(self, title, rows):
        """Draw one grouped statistics table."""
        title_label = tk.Label(
            self.content,
            text=title,
            font=("Arial", 9, "bold"),
            fg=MUTED_COLOR,
            bg=BACKGROUND_COLOR,
        )
        title_label.pack(anchor="w", pady=(4, 4))

        table_frame = tk.Frame(self.content, bg=PANEL_COLOR)
        table_frame.pack(fill="x", pady=(0, 10))

        tree = self.create_table(table_frame, STAT_COLUMNS, height=min(6, max(len(rows), 1)), selectmode="none")
        tree.pack(fill="x")

        for row in rows:
            tree.insert(
                "",
                "end",
                values=(
                    row["name"],
                    row["games"],
                    row["wins"],
                    row["losses"],
                    format_percent(row["win_rate"], True),
                    format_kda(row["kda"], True),
                ),
            )

    # --------------------------------------------------------
    # CHARTS
    # --------------------------------------------------------

    def build_charts_page(self):
        """Build the chart page and draw the match-results chart first."""
        self.add_page_title(
            "Performance Charts",
            "These charts are drawn inside the window from the saved matches. "
            "You can also save the current chart as a PNG image.",
        )

        controls = tk.Frame(self.content, bg=BACKGROUND_COLOR)
        controls.pack(fill="x", pady=(0, 6))

        self.chart_buttons = {}
        chart_names = [
            ("results", "Win / Loss"),
            ("heroes", "Hero Win Rates"),
            ("trend", "Win Rate Over Time"),
        ]
        for chart_name, label in chart_names:
            button = self.make_button(
                controls,
                label,
                lambda chart_name=chart_name: self.render_chart(chart_name),
            )
            button.pack(side="left", padx=(0, 8))
            self.chart_buttons[chart_name] = button

        save_button = self.make_button(controls, "Save Chart as Image", self.save_chart_image)
        save_button.pack(side="right")

        self.chart_hint = tk.Label(
            self.content,
            text="",
            font=("Arial", 10),
            fg=MUTED_COLOR,
            bg=BACKGROUND_COLOR,
            anchor="w",
        )
        self.chart_hint.pack(fill="x", pady=(4, 8))

        self.chart_area = tk.Frame(self.content, bg=BACKGROUND_COLOR)
        self.chart_area.pack(fill="both", expand=True)

        self.render_chart("results")

    def render_chart(self, chart_name):
        """Draw the selected chart, or a short message when there is no data."""
        self.active_chart = chart_name
        for name, button in self.chart_buttons.items():
            if name == chart_name:
                button.configure(bg=ACCENT_COLOR, fg="#0B1220")
            else:
                button.configure(bg=BUTTON_COLOR, fg=TEXT_COLOR)

        hints = {
            "results": "The ring compares wins and losses for every saved match.",
            "heroes": "Bars show the win rate for the heroes you have played most. Green is 50% or better.",
            "trend": "Green dots are wins, red dots are losses, and the line is your running win rate.",
        }
        self.chart_hint.configure(text=hints[chart_name])

        for child in self.chart_area.winfo_children():
            child.destroy()
        self.chart_canvas = None
        self.figure = None

        if not MATPLOTLIB_READY:
            missing = tk.Label(
                self.chart_area,
                text=(
                    "Matplotlib is not installed, so charts cannot be drawn yet.\n"
                    "In the VS Code terminal, run:  py -3 -m pip install -r requirements.txt\n"
                    "That command installs the library. It does not ask you for match data."
                ),
                font=("Arial", 12),
                fg=TEXT_COLOR,
                bg=BACKGROUND_COLOR,
                justify="left",
            )
            missing.pack(anchor="w", pady=20)
            return

        figure = Figure(figsize=(8.4, 4.4), dpi=100)
        figure.patch.set_facecolor(BACKGROUND_COLOR)
        axis = figure.add_subplot(111)

        if chart_name == "results":
            self.draw_results_chart(axis)
        elif chart_name == "heroes":
            self.draw_hero_chart(axis)
        else:
            self.draw_trend_chart(axis)

        figure.tight_layout()
        canvas = FigureCanvasTkAgg(figure, master=self.chart_area)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self.chart_canvas = canvas
        self.figure = figure

    def style_chart_axis(self, axis):
        """Apply the dashboard colors to a normal bar or line chart."""
        axis.set_facecolor(PANEL_COLOR)
        axis.tick_params(colors=TEXT_COLOR, labelsize=9)
        axis.xaxis.label.set_color(TEXT_COLOR)
        axis.yaxis.label.set_color(TEXT_COLOR)
        axis.title.set_color(TEXT_COLOR)
        for spine in axis.spines.values():
            spine.set_color("#334155")
        axis.grid(axis="y", color="#334155", linestyle="--", linewidth=0.6)
        axis.set_axisbelow(True)

    def show_empty_chart(self, axis, message):
        """Replace a chart with a sentence when there is nothing to plot."""
        axis.set_facecolor(PANEL_COLOR)
        axis.set_axis_off()
        axis.text(
            0.5,
            0.5,
            message,
            ha="center",
            va="center",
            color=MUTED_COLOR,
            fontsize=13,
        )

    def draw_results_chart(self, axis):
        """Draw a donut chart of wins and losses."""
        record = calculate_record(self.matches)
        if record["total"] == 0:
            self.show_empty_chart(axis, "Record a match to see your win and loss split.")
            return

        # Skip a zero slice so the ring is only made of real results.
        sizes = []
        colors = []
        labels = []
        if record["wins"]:
            sizes.append(record["wins"])
            colors.append(WIN_COLOR)
            labels.append(f"Wins ({record['wins']})")
        if record["losses"]:
            sizes.append(record["losses"])
            colors.append(LOSS_COLOR)
            labels.append(f"Losses ({record['losses']})")

        axis.set_facecolor(PANEL_COLOR)
        axis.set_aspect("equal")
        wedges, _texts = axis.pie(
            sizes,
            colors=colors,
            startangle=90,
            wedgeprops={"width": 0.42, "edgecolor": BACKGROUND_COLOR, "linewidth": 2},
        )
        axis.text(
            0,
            0,
            f"{record['win_rate']:.0f}%\nWin Rate",
            ha="center",
            va="center",
            color=TEXT_COLOR,
            fontsize=14,
            fontweight="bold",
        )
        legend = axis.legend(
            wedges,
            labels,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.08),
            frameon=False,
            ncol=2,
        )
        for text in legend.get_texts():
            text.set_color(TEXT_COLOR)
        axis.set_title("Match Results", color=TEXT_COLOR, pad=8)

    def draw_hero_chart(self, axis):
        """Draw win-rate bars for the most played heroes."""
        heroes = group_performance(self.matches, "hero")
        if not heroes:
            self.show_empty_chart(axis, "Record a match to compare hero win rates.")
            return

        self.style_chart_axis(axis)
        # barh draws the first name at the bottom, so reverse the list
        # to put the most played hero at the top.
        shown = list(reversed(heroes[:8]))
        names = [row["name"] for row in shown]
        rates = [row["win_rate"] for row in shown]
        colors = [WIN_COLOR if row["win_rate"] >= 50 else LOSS_COLOR for row in shown]

        axis.barh(names, rates, color=colors, height=0.62)
        axis.set_xlim(0, 145)
        axis.set_xlabel("Win rate (%)")
        axis.set_title("Hero Win Rates", color=TEXT_COLOR, pad=8)
        axis.grid(axis="x", color="#334155", linestyle="--", linewidth=0.6)
        axis.grid(axis="y", visible=False)

        for index, row in enumerate(shown):
            axis.text(
                row["win_rate"] + 2,
                index,
                f"{row['win_rate']:.0f}%   {row['games']} games",
                va="center",
                ha="left",
                color=TEXT_COLOR,
                fontsize=8,
            )

    def draw_trend_chart(self, axis):
        """Draw the running win rate, with one dot per match."""
        points = build_trend(self.matches)
        if not points:
            self.show_empty_chart(axis, "Record a match to see your win rate over time.")
            return

        self.style_chart_axis(axis)
        rates = [point["win_rate"] for point in points]
        positions = list(range(len(points)))

        axis.plot(positions, rates, color=ACCENT_COLOR, linewidth=2.2, zorder=2)
        for index, point in enumerate(points):
            color = WIN_COLOR if point["result"] == "Win" else LOSS_COLOR
            axis.scatter(index, point["win_rate"], color=color, s=32, zorder=3)

        # A dashed line at 50% makes it easy to see when the season is above even.
        axis.axhline(50, color="#475569", linestyle="--", linewidth=1, zorder=1)
        axis.set_ylim(0, 100)
        axis.set_ylabel("Running win rate (%)")
        axis.set_title("Win Rate Over Time", color=TEXT_COLOR, pad=8)

        # MM-DD is enough on the axis because every saved date is in the same format.
        labels = [point["date"][5:] for point in points]
        axis.set_xticks(positions)
        axis.set_xticklabels(labels, rotation=40, ha="right", color=TEXT_COLOR, fontsize=8)
        axis.set_xlabel("Match date")

    def save_chart_image(self):
        """Save the chart that is currently on screen as a PNG file."""
        if self.figure is None:
            messagebox.showinfo(
                "Save Chart",
                "Open a chart before saving an image. If matplotlib is missing, install it first.",
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG image", "*.png")],
            initialfile="performance_chart.png",
            title="Save chart image",
        )
        if not path:
            return

        try:
            self.figure.savefig(
                path,
                facecolor=self.figure.get_facecolor(),
                bbox_inches="tight",
            )
        except OSError as error:
            messagebox.showerror("Save Chart", f"The image could not be saved.\n{error}")
            return

        messagebox.showinfo("Save Chart", "Chart image saved.")


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():
    """Launch the Esports Performance Tracker application."""

    # Initialize the main Tkinter window.
    root = tk.Tk()

    # Create the application. Loading saved matches happens here,
    # before the player sees the dashboard.
    app = EsportsTracker(root)

    # Keep the window running until the player closes it.
    # The variable is used so the application object stays alive
    # for the whole time the window is open.
    root.mainloop()
    return app


# Run the application only when this file is executed directly.
if __name__ == "__main__":
    main()
