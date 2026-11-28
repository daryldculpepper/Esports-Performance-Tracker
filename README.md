# Esports Performance Tracker

**Author:** Daryl Culpepper

**Video demonstration:** Paste the YouTube link here after the demo is uploaded.

**GitHub repository:** https://github.com/daryldculpepper/Esports-Performance-Tracker

Esports Performance Tracker is a Python desktop app for competitive players who want a record of how they are actually playing. Instead of remembering a night of matches and guessing whether they improved, a player can log each game, then look at win rate, KDA, hero performance, and charts that update from that history.

The idea started with Overwatch, but the form accepts other games too. A player enters the date, game, mode, map, hero, result, kills, deaths, assists, and an optional note. Those matches stay on the computer, so closing the window does not erase the season. The next time the app opens, the dashboard, statistics, and charts are built from the saved file.

## What you can do in the app

The window has five sections. Dashboard shows matches played, wins, losses, win rate, the current streak, KDA, the latest matches, and a short note about which hero is strongest and which hero needs practice. Record Match is the form that adds a game. Match History lists every saved match and can filter by game, hero, or result, and it can delete a match that was entered by mistake. Statistics breaks the same numbers down by hero and by map. Charts draws a win/loss ring, hero win-rate bars, and a running win rate over time. The chart on screen can be saved as a PNG image.

Win rate is wins divided by matches. KDA is (kills + assists) / deaths. Heroes are only called "strongest" or "needs practice" after 3 games, so one lucky match does not decide the comparison. If nobody has 3 games yet, the app uses whatever has been recorded.

Load Example Season replaces the saved file with a fictional Overwatch 2 season. That is there so the statistics and charts can be previewed before a real season is logged. Clear Season removes every saved match. Both actions ask for confirmation first.

## Files in this repository

`src/project.py` is the program. It has the required `main` function, the `EsportsTracker` window class, and separate functions for saving, validation, and statistics. `requirements.txt` lists matplotlib, which draws the charts. Tkinter comes with Python, so it is not listed there. `proposal.md` is the original project proposal. This README explains the finished program.

The app creates `data/matches.csv` the first time a match is saved. That folder is local match history, so it is not part of the git repository. The path is based on the project folder, not on whichever folder the terminal happens to start in.

## Design considerations

The proposal first described a text menu. After the proposal was approved, the feedback was that a user interface is critical and that match information should not be typed into the VS Code terminal. The finished program uses Tkinter for the window, buttons, form, tables, and dialogs. The terminal is only used to install matplotlib and to start the program. There is no `input()` call anywhere in the code.

Matches are stored in a CSV file because the proposal committed to saving and loading match history between sessions, and CSV is simple to open later in a spreadsheet. Charts use matplotlib, but they are embedded in the Charts page instead of popping up in a separate window, so the tracker feels like one tool. The hero comparison is the part meant to be useful after the course: the numbers point at a hero who is winning and a hero who is costing games.

## How to run it

Open this folder in Visual Studio Code. In the terminal, install the chart library once:

```
py -3 -m pip install -r requirements.txt
```

Then start the app:

```
py -3 src/project.py
```

You can also open `src/project.py` and press Run, as long as VS Code is using this computer's Python 3 interpreter. On this machine the `python` command is only the Microsoft Store alias, so `py -3` is the command that actually starts Python. After the window opens, do not type match data into the terminal. Use the form.

To confirm saving works, record a match, close the window, and run the program again. The match should still be on the dashboard.

## Future improvements

Later versions could track rank or role, compare one month with another, and import a match export from a game instead of typing every row. A season selector would also help once more than one competitive season is saved in the same file.
