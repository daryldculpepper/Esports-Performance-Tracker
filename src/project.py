
"""
Esports Performance Tracker
Author: Daryl Culpepper

A graphical application for tracking esports match
history, player statistics, and competitive performance.
"""

import tkinter as tk
from tkinter import ttk


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

# Store the main application title in one place.
APP_TITLE = "Esports Performance Tracker"

# Define the initial window dimensions.
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 700

# Define the application's main background colors.
BACKGROUND_COLOR = "#10141F"
PANEL_COLOR = "#1A2233"
ACCENT_COLOR = "#38BDF8"
TEXT_COLOR = "#F8FAFC"


# ============================================================
# MAIN APPLICATION CLASS
# ============================================================

class EsportsTracker:
    """Create and manage the main graphical application."""

    def __init__(self, root):
        # Save the main Tkinter window for other methods.
        self.root = root

        # Configure the application window.
        self.root.title(APP_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(900, 600)
        self.root.configure(bg=BACKGROUND_COLOR)

        # Set up the application's visual components.
        self.create_header()
        self.create_main_content()

    def create_header(self):
        """Build the application's top navigation header."""

        # Create a header panel across the top of the window.
        self.header = tk.Frame(
            self.root,
            bg=PANEL_COLOR,
            height=85
        )
        self.header.pack(fill="x")

        # Prevent the header from shrinking to fit its children.
        self.header.pack_propagate(False)

        # Display the application's title.
        title = tk.Label(
            self.header,
            text="ESPORTS PERFORMANCE TRACKER",
            font=("Arial", 19, "bold"),
            fg=ACCENT_COLOR,
            bg=PANEL_COLOR
        )
        title.pack(side="left", padx=25, pady=20)

        # Display a short description in the header.
        subtitle = tk.Label(
            self.header,
            text="COMPETITIVE PERFORMANCE ANALYTICS",
            font=("Arial", 9),
            fg=TEXT_COLOR,
            bg=PANEL_COLOR
        )
        subtitle.pack(side="right", padx=25)

    def create_main_content(self):
        """Create the initial dashboard welcome section."""

        # Create the main content area beneath the header.
        self.main_frame = tk.Frame(
            self.root,
            bg=BACKGROUND_COLOR
        )
        self.main_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=30
        )

        # Add a welcome heading to the dashboard.
        welcome = tk.Label(
            self.main_frame,
            text="Welcome to Your Performance Dashboard",
            font=("Arial", 22, "bold"),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR
        )
        welcome.pack(anchor="w", pady=(10, 5))

        # Explain what the dashboard will eventually display.
        description = tk.Label(
            self.main_frame,
            text="Track your matches, analyze your statistics, "
                 "and improve your competitive performance.",
            font=("Arial", 11),
            fg="#AAB4C5",
            bg=BACKGROUND_COLOR
        )
        description.pack(anchor="w", pady=5)

        # Create a panel to hold future performance statistics.
        self.stats_frame = tk.Frame(
            self.main_frame,
            bg=PANEL_COLOR,
            height=180
        )
        self.stats_frame.pack(
            fill="x",
            pady=30
        )
        self.stats_frame.pack_propagate(False)

        # Show a placeholder until actual match data is implemented.
        placeholder = tk.Label(
            self.stats_frame,
            text="YOUR MATCH STATISTICS WILL APPEAR HERE",
            font=("Arial", 12, "bold"),
            fg=ACCENT_COLOR,
            bg=PANEL_COLOR
        )
        placeholder.pack(expand=True)


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():
    """Launch the Esports Performance Tracker application."""

    # Initialize the main Tkinter window.
    root = tk.Tk()

    # Create the application and its dashboard.
    app = EsportsTracker(root)

    # Start Tkinter's event loop to keep the window running.
    root.mainloop()


# Run the application only when this file is executed directly.
if __name__ == "__main__":
    main()
