# Esports Performance Tracker

**Author:** Daryl Culpepper

**Video Demonstration:** Add your YouTube or video submission link here after recording.

**GitHub Repository:** [Esports Performance Tracker](https://github.com/daryldculpepper/Esports-Performance-Tracker)

## Project Overview

Esports Performance Tracker is a Python desktop application designed for competitive esports players who want to track, analyze, and improve their in-game performance.

Instead of relying on memory to evaluate performance, players can record individual matches and review their results through statistics, match history, and visual charts.

The project was originally designed around Overwatch 2 but supports recording matches from other games as well.

The application saves match information locally so that players can close the program and return later without losing their recorded match history.

## Features

The main application contains five sections:

### 1. Dashboard
- Displays total matches played.
- Tracks wins and losses.
- Calculates overall win rate.
- Displays current win or loss streak.
- Calculates KDA.
- Shows recent matches.
- Provides hero performance comparisons.

### 2. Record Match
Players can enter match information through a graphical form, including:
- Date
- Game
- Game mode
- Map
- Hero
- Match result
- Kills
- Deaths
- Assists
- Optional notes

The application validates match information before saving it.

### 3. Match History
- Displays previously recorded matches.
- Allows filtering by game, hero, and result.
- Supports deleting incorrectly entered matches.

### 4. Statistics
- Calculates overall performance statistics.
- Breaks down performance by hero.
- Compares performance across maps.
- Helps players identify strengths and areas for improvement.

### 5. Charts
Uses Matplotlib to display visual performance data, including:
- Win/loss distribution.
- Hero win-rate comparisons.
- Win-rate trends over time.
- Ability to save charts as PNG images.

## Additional Development: Screenshot OCR Importer

An additional screenshot-importing component was developed as an experimental feature.

It uses Optical Character Recognition (OCR) to attempt to extract match statistics from Overwatch 2 screenshots.

The component includes:
- Screenshot uploading.
- Manually selecting regions of an image.
- OCR text recognition using Tesseract.
- Image processing with Pillow and OpenCV.
- An editable review window for checking extracted values.

**Important:** The screenshot importer is currently a separate component and is not integrated into the main Esports Performance Tracker workflow. Its extracted values are not automatically saved to the main match history.

## Technologies Used

- **Python:** Main programming language.
- **Tkinter:** Desktop graphical user interface.
- **CSV:** Local match-history storage.
- **Matplotlib:** Performance charts and visualizations.
- **Pillow:** Image loading and processing for the OCR component.
- **OpenCV:** Image processing for OCR.
- **pytesseract:** Python interface for Tesseract OCR.
- **Tesseract OCR:** External text-recognition engine.

## Project Structure

```text
Esports-Performance-Tracker/
│
├── src/
│   ├── project.py
│   └── screenshot_importer.py
│
├── requirements.txt
├── README.md
├── proposal.md
└── .gitignore
```

The application automatically creates a `data` folder and a `matches.csv` file when match information is saved.

## Installation

### Requirements

- Python 3 installed.
- Visual Studio Code or another Python-compatible editor.
- Internet access for installing Python dependencies.

### Step 1: Install dependencies

Open a terminal in the project directory and run:

```bash
py -m pip install -r requirements.txt
```

### Step 2: Launch the application

Run:
<<<<<<< HEAD
=======

```bash
py src/project.py
```

The Esports Performance Tracker graphical interface should open.

### Optional: OCR component

The separate screenshot importer also requires the Tesseract OCR engine to be installed on the computer.

After installing the Python dependencies and Tesseract, the component can be launched separately from the project directory using:

```bash
py -c "import tkinter as tk; from src.screenshot_importer import ScreenshotImporter; root=tk.Tk(); root.withdraw(); app=ScreenshotImporter(root); app.protocol('WM_DELETE_WINDOW', root.destroy); root.mainloop()"
```

## Data Storage and Calculations

Match information is stored locally in a CSV file.

The application loads previously saved matches when it starts, allowing performance statistics and charts to update based on recorded match history.

The main calculations include:

- **Win Rate:** Wins divided by total matches, multiplied by 100.
- **KDA:** Kills plus assists divided by deaths.
- **Hero Performance:** Compares recorded results across different heroes.

Hero performance recommendations use a minimum of three games when enough match data is available, helping prevent a single match from determining a player's performance comparison.

The application also includes an example-season feature for previewing statistics and charts using fictional match data. A clear-season option allows the saved match history to be reset after confirmation.

## Design Considerations

The original project proposal described a text-based menu. After receiving feedback that a graphical user interface was critical, the project was developed into a Tkinter desktop application.

The application uses graphical forms, buttons, tables, and dialogs instead of requiring players to enter match information through the VS Code terminal.

CSV storage was selected because it provides a simple way to save and reload match history. Matplotlib was integrated into the Charts section so that players can view performance information without leaving the application.

The project focuses on making performance tracking accessible and useful for competitive players who want to make more informed decisions about their gameplay.

## Future Improvements

Potential future improvements include:

- Integrating screenshot OCR directly into the main match-recording form.
- Tracking competitive rank and player role.
- Comparing performance across different seasons.
- Adding more detailed performance trends.
- Supporting automatic match-data imports.

## Author

**Daryl Culpepper**

Esports Performance Tracker was developed as a final project for Programming for Digital Arts.
>>>>>>> 08fd2962959d9d1eb697771a71bdb5ee0c2be93b

```bash
py src/project.py
```

The Esports Performance Tracker graphical interface should open.

### Optional: OCR component

The separate screenshot importer also requires the Tesseract OCR engine to be installed on the computer.

After installing the Python dependencies and Tesseract, the component can be launched separately from the project directory using:

```bash
py -c "import tkinter as tk; from src.screenshot_importer import ScreenshotImporter; root=tk.Tk(); root.withdraw(); app=ScreenshotImporter(root); app.protocol('WM_DELETE_WINDOW', root.destroy); root.mainloop()"
```

## Data Storage and Calculations

Match information is stored locally in a CSV file.

The application loads previously saved matches when it starts, allowing performance statistics and charts to update based on recorded match history.

The main calculations include:

- **Win Rate:** Wins divided by total matches, multiplied by 100.
- **KDA:** Kills plus assists divided by deaths.
- **Hero Performance:** Compares recorded results across different heroes.

Hero performance recommendations use a minimum of three games when enough match data is available, helping prevent a single match from determining a player's performance comparison.

The application also includes an example-season feature for previewing statistics and charts using fictional match data. A clear-season option allows the saved match history to be reset after confirmation.

## Design Considerations

The original project proposal described a text-based menu. After receiving feedback that a graphical user interface was critical, the project was developed into a Tkinter desktop application.

The application uses graphical forms, buttons, tables, and dialogs instead of requiring players to enter match information through the VS Code terminal.

CSV storage was selected because it provides a simple way to save and reload match history. Matplotlib was integrated into the Charts section so that players can view performance information without leaving the application.

The project focuses on making performance tracking accessible and useful for competitive players who want to make more informed decisions about their gameplay.

## Future Improvements

Potential future improvements include:

- Integrating screenshot OCR directly into the main match-recording form.
- Tracking competitive rank and player role.
- Comparing performance across different seasons.
- Adding more detailed performance trends.
- Supporting automatic match-data imports.

## Author

**Daryl Culpepper**

Esports Performance Tracker was developed as a final project for Programming for Digital Arts.
