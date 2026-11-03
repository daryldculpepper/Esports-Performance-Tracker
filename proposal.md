# Esports Performance Tracker

## Repository

**Public GitHub repository:** https://github.com/daryldculpepper/Esports-Performance-Tracker

## Description

Esports Performance Tracker is a Python program that allows players to record match results, track which heroes they play, and view their performance over time through summaries and visual charts. It connects programming with digital arts and media by turning esports gameplay data into clear, useful visualizations for competitive players and content creators.

## Features

- **Match entry and validation**
  - Players will enter a hero name, match result (win or loss), and optional notes through a simple text-based menu. Python functions and conditional statements will check that required inputs are valid.
- **Save and load match history**
  - The program will use Python's built-in `csv` module to save each match to a CSV file and load previous results when the program starts.
- **Overall and hero-specific statistics**
  - Using lists, dictionaries, loops, and functions, the program will calculate total games, wins, losses, and win rates, including separate win rates for each hero.
- **Visual performance charts**
  - The program will use `matplotlib` to create a bar chart comparing hero win rates or match counts. The chart can be displayed and, if time permits, saved as an image for use in a personal esports portfolio or content post.
- **Simple navigation menu**
  - Players will be able to choose whether to add a match, view statistics, generate a chart, or exit the program using a loop-based menu.

## Challenges

- I will need to practice organizing a larger Python program into smaller, reusable functions so the code stays easy to understand and test.
- I will need to research how to read, write, and validate CSV data so saved match history is not lost between sessions.
- I will need to learn the basics of `matplotlib` and how to turn match statistics into readable charts, including what to show when there is not enough data yet.

## Outcomes

**Ideal Outcome:** A working Python esports tracker that lets users record and save matches, review both overall and hero-specific statistics, and generate visual charts from their performance data. I would like it to be useful beyond this class for reviewing my own competitive gameplay and sharing progress visually.

**Minimal Viable Outcome:** A reliable text-based Python program that lets a user enter match wins and losses, saves and loads them from a CSV file, and correctly calculates total games and overall win rate. This version will still provide a useful performance-tracking tool even if the more advanced hero comparisons and charts are not finished.

## Milestones

*These are estimated weekly goals and can be adjusted to match the course's actual final-project deadline.*

- **Week 1 (November 3–9)**
  1. Create the public GitHub repository and submit the `proposal.md` file.
  2. Plan the CSV data format and build a basic Python menu.
- **Week 2 (November 10–16)**
  1. Implement match entry with input validation.
  2. Add CSV saving and loading, then test that previous matches remain available.
- **Week 3 (November 17–23)**
  1. Implement calculations for overall wins, losses, total matches, and win rate.
  2. Add statistics grouped by hero and test with sample match data.
- **Week 4 (November 24–30)**
  1. Research and implement a basic performance chart with `matplotlib`.
  2. Improve error handling and menu messages.
- **Week 5 (December 1–7, final preparation)**
  1. Test the complete program, fix bugs, and add clear explanatory comments.
  2. Update the README with instructions and push the final working version to GitHub before the actual course deadline.
