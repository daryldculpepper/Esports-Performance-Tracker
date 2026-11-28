
"""
Overwatch 2 Screenshot Importer
Author: Daryl Culpepper

This module provides a graphical screenshot-importing tool
for the Esports Performance Tracker.

Users can upload an Overwatch 2 screenshot, preview the image,
and manually draw boxes around statistics they want to extract
using Optical Character Recognition (OCR).
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import os
import pytesseract

from PIL import Image, ImageTk, ImageEnhance, ImageFilter


# ---------------------------------------------------------
# OCR CONFIGURATION
# ---------------------------------------------------------

# These are the statistics that users can select regions for.
# Each selected region will eventually be processed separately
# by our OCR system.

# Tell Python where the Tesseract OCR program is installed.
# This is the Windows installation path verified on this computer.
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if os.path.isfile(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


AVAILABLE_FIELDS = [
    "Eliminations",
    "Deaths",
    "Assists",
    "Hero",
    "Match Result",
    "Match Duration"
]

AVAILABLE_FIELDS = [
    "Eliminations",
    "Deaths",
    "Assists",
    "Hero",
    "Match Result",
    "Match Duration"
]


class ScreenshotImporter(tk.Toplevel):
    """
    Creates a separate window for importing Overwatch 2
    screenshots and selecting regions for OCR processing.

    Toplevel allows this feature to open as a secondary
    window without replacing the main tracker application.
    """

    def __init__(self, master):
        super().__init__(master)

        # Configure the screenshot importer window.
        self.title("Overwatch 2 Screenshot Importer")
        self.geometry("1100x800")
        self.minsize(850, 650)

        # Store the original screenshot separately from the
        # resized preview so OCR can eventually use full quality.
        self.original_image = None

        # Tkinter needs a persistent reference to PhotoImage.
        # Otherwise, Python may garbage-collect the preview.
        self.preview_image = None

        # These variables track how the original screenshot
        # is positioned and scaled inside the preview canvas.
        self.display_scale = 1.0
        self.image_left = 0
        self.image_top = 0

        # Store the manually selected OCR regions.
        # Each region contains its label and original image coordinates.
        self.selected_regions = []

        # Mouse-drawing variables.
        self.start_x = None
        self.start_y = None
        self.current_rectangle = None

        # Build the graphical interface.
        self.create_interface()

    # -----------------------------------------------------
    # INTERFACE CREATION
    # -----------------------------------------------------

    def create_interface(self):
        """Builds the screenshot importer interface."""

        # Main application heading.
        heading = ttk.Label(
            self,
            text="Overwatch 2 Screenshot Importer",
            font=("Arial", 20, "bold")
        )
        heading.pack(pady=15)

        # Explain what the user should do.
        instructions = ttk.Label(
            self,
            text=(
                "Upload a screenshot, select a statistic, "
                "and drag a box around its location."
            ),
            font=("Arial", 10)
        )
        instructions.pack(pady=5)

        # This feature currently supports Overwatch 2 only.
        game_label = ttk.Label(
            self,
            text="Selected Game: Overwatch 2",
            font=("Arial", 11, "bold")
        )
        game_label.pack(pady=8)

        # Button used to select an image from the computer.
        upload_button = ttk.Button(
            self,
            text="Upload Screenshot",
            command=self.upload_screenshot
        )
        upload_button.pack(pady=8)

        # -------------------------------------------------
        # STATISTIC SELECTION
        # -------------------------------------------------

        selection_frame = ttk.Frame(self)
        selection_frame.pack(pady=10)

        ttk.Label(
            selection_frame,
            text="Statistic to Capture:"
        ).pack(side="left", padx=5)

        # The user chooses which statistic the next box
        # should represent before drawing on the screenshot.
        self.selected_field = tk.StringVar(
            value=AVAILABLE_FIELDS[0]
        )

        self.field_dropdown = ttk.Combobox(
            selection_frame,
            textvariable=self.selected_field,
            values=AVAILABLE_FIELDS,
            state="readonly",
            width=20
        )
        self.field_dropdown.pack(side="left", padx=5)

        # -------------------------------------------------
        # SCREENSHOT PREVIEW
        # -------------------------------------------------

        # The canvas is where the screenshot and selection
        # rectangles will be displayed.
        self.canvas = tk.Canvas(
            self,
            width=1000,
            height=520,
            background="#202020",
            highlightthickness=1,
            highlightbackground="#666666"
        )
        self.canvas.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        # Connect mouse actions to the drawing functions.
        self.canvas.bind(
            "<ButtonPress-1>",
            self.start_selection
        )

        self.canvas.bind(
            "<B1-Motion>",
            self.update_selection
        )

        self.canvas.bind(
            "<ButtonRelease-1>",
            self.finish_selection
        )

        # -------------------------------------------------
        # SELECTED REGION LIST
        # -------------------------------------------------

        region_frame = ttk.LabelFrame(
            self,
            text="Selected OCR Regions"
        )
        region_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        # This list shows the fields that the user has selected.
        self.region_list = tk.Listbox(
            region_frame,
            height=5,
            font=("Arial", 10)
        )
        self.region_list.pack(
            fill="x",
            padx=10,
            pady=10
        )

        # -------------------------------------------------
        # REGION MANAGEMENT BUTTONS
        # -------------------------------------------------

        button_frame = ttk.Frame(self)
        button_frame.pack(pady=10)

        ttk.Button(
            button_frame,
            text="Clear All Boxes",
            command=self.clear_regions
        ).pack(side="left", padx=5)
        ttk.Button(
         button_frame,
        text="Recognize Selected Regions",
        command=self.recognize_regions
        ).pack(side="left", padx=5)
        ttk.Button(
        
            button_frame,
            text="Close Importer",
            command=self.destroy
        ).pack(side="left", padx=5)

    # -----------------------------------------------------
    # SCREENSHOT UPLOAD
    # -----------------------------------------------------

    def upload_screenshot(self):
        """
        Opens a file dialog so the user can select an image.

        The original image is preserved for future OCR processing.
        A separate resized copy is used for the graphical preview.
        """

        file_path = filedialog.askopenfilename(
            title="Select an Overwatch 2 Screenshot",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp"),
                ("All Files", "*.*")
            ]
        )

        # If the user cancels the file dialog, do nothing.
        if not file_path:
            return

        try:
            # Open the screenshot and convert it to RGB.
            # RGB provides consistent image data for processing.
            self.original_image = Image.open(
                file_path
            ).convert("RGB")

            # Clear old selections when a new screenshot loads.
            self.clear_regions()

            # Display the uploaded screenshot.
            self.display_screenshot()

        except Exception as error:
            messagebox.showerror(
                "Screenshot Error",
                f"Could not open the selected image:\n{error}"
            )

    # -----------------------------------------------------
    # SCREENSHOT PREVIEW
    # -----------------------------------------------------

    def display_screenshot(self):
        """
        Resizes the screenshot to fit the preview canvas.

        The original screenshot is never resized or overwritten.
        This is important because OCR should eventually process
        the original image rather than a lower-quality preview.
        """

        if self.original_image is None:
            return

        # Update the canvas dimensions before calculating scaling.
        self.update_idletasks()

        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        # Calculate the largest scale that fits inside the canvas
        # while preserving the screenshot's original proportions.
        width_ratio = canvas_width / self.original_image.width
        height_ratio = canvas_height / self.original_image.height

        self.display_scale = min(
            width_ratio,
            height_ratio
        )

        # Calculate the preview dimensions.
        preview_width = int(
            self.original_image.width * self.display_scale
        )

        preview_height = int(
            self.original_image.height * self.display_scale
        )

        # Create a resized preview without modifying the original.
        resized_image = self.original_image.resize(
            (preview_width, preview_height),
            Image.Resampling.LANCZOS
        )

        # Convert the Pillow image into a Tkinter-compatible image.
        self.preview_image = ImageTk.PhotoImage(resized_image)

        # Center the screenshot inside the canvas.
        self.image_left = (canvas_width - preview_width) / 2
        self.image_top = (canvas_height - preview_height) / 2

        self.canvas.delete("all")

        self.canvas.create_image(
            self.image_left,
            self.image_top,
            image=self.preview_image,
            anchor="nw",
            tags="screenshot"
        )

    # -----------------------------------------------------
    # MANUAL REGION SELECTION
    # -----------------------------------------------------

    def start_selection(self, event):
        """
        Records where the user begins dragging the mouse.

        Selection is only allowed when a screenshot has been loaded.
        """

        if self.original_image is None:
            return

        # Make sure the starting point is inside the screenshot.
        if not self.is_inside_image(event.x, event.y):
            return

        self.start_x = event.x
        self.start_y = event.y

        # Remove any unfinished rectangle from an earlier attempt.
        if self.current_rectangle is not None:
            self.canvas.delete(self.current_rectangle)

        self.current_rectangle = self.canvas.create_rectangle(
            self.start_x,
            self.start_y,
            self.start_x,
            self.start_y,
            outline="#00FF88",
            width=3
        )

    def update_selection(self, event):
        """
        Updates the selection rectangle while the mouse moves.

        This creates the familiar click-and-drag box behavior.
        """

        if self.start_x is None or self.current_rectangle is None:
            return

        # Keep the rectangle inside the screenshot boundaries.
        current_x = max(
            self.image_left,
            min(event.x, self.image_left + self.original_image.width * self.display_scale)
        )

        current_y = max(
            self.image_top,
            min(event.y, self.image_top + self.original_image.height * self.display_scale)
        )

        self.canvas.coords(
            self.current_rectangle,
            self.start_x,
            self.start_y,
            current_x,
            current_y
        )

    def finish_selection(self, event):
        """
        Completes the selection when the user releases the mouse.

        Converts preview coordinates into original screenshot
        coordinates so future OCR processing uses the correct area.
        """

        if self.start_x is None or self.current_rectangle is None:
            return

        # Limit the ending point to the screenshot boundaries.
        end_x = max(
            self.image_left,
            min(event.x, self.image_left + self.original_image.width * self.display_scale)
        )

        end_y = max(
            self.image_top,
            min(event.y, self.image_top + self.original_image.height * self.display_scale)
        )

        # Calculate the rectangle's boundaries on the preview.
        left = min(self.start_x, end_x)
        top = min(self.start_y, end_y)
        right = max(self.start_x, end_x)
        bottom = max(self.start_y, end_y)

        # Convert preview coordinates back into original image
        # coordinates by removing the image offset and reversing
        # the scaling factor.
        original_left = int(
            (left - self.image_left) / self.display_scale
        )

        original_top = int(
            (top - self.image_top) / self.display_scale
        )

        original_right = int(
            (right - self.image_left) / self.display_scale
        )

        original_bottom = int(
            (bottom - self.image_top) / self.display_scale
        )

        # Ignore extremely small selections.
        if original_right - original_left < 5 or original_bottom - original_top < 5:
            self.canvas.delete(self.current_rectangle)
            self.reset_drawing()
            return

        # Save the selected region and its associated statistic.
        region = {
            "field": self.selected_field.get(),
            "coordinates": (
                original_left,
                original_top,
                original_right,
                original_bottom
            )
        }

        self.selected_regions.append(region)

        # Add a visible label to the selected rectangle.
        self.canvas.create_text(
            left + 5,
            top - 8,
            text=region["field"],
            fill="#00FF88",
            anchor="sw",
            font=("Arial", 10, "bold")
        )

        # Update the list of selected regions.
        self.region_list.insert(
            tk.END,
            f"{region['field']} - {region['coordinates']}"
        )

        self.reset_drawing()

    def is_inside_image(self, x, y):
        """Checks whether a mouse position is inside the screenshot."""

        if self.original_image is None:
            return False

        image_right = (
            self.image_left
            + self.original_image.width * self.display_scale
        )

        image_bottom = (
            self.image_top
            + self.original_image.height * self.display_scale
        )

        return (
            self.image_left <= x <= image_right
            and self.image_top <= y <= image_bottom
        )

    def reset_drawing(self):
        """Resets temporary mouse-selection variables."""

        self.start_x = None
        self.start_y = None
        self.current_rectangle = None

    # -----------------------------------------------------
    # REGION MANAGEMENT
    # -----------------------------------------------------

    def clear_regions(self):
        """
        Removes every selected OCR region.

        The uploaded screenshot itself is kept unless a new
        screenshot is uploaded.
        """

        self.selected_regions.clear()
        self.region_list.delete(0, tk.END)

        # Redraw the screenshot to remove old selection boxes.
        if self.original_image is not None:
            self.display_screenshot()
    # -----------------------------------------------------
    # OPTICAL CHARACTER RECOGNITION (OCR)
    # -----------------------------------------------------

    def recognize_regions(self):
        """
        Reads text from each manually selected screenshot region.

        Each region is cropped from the original screenshot so
        OCR receives the highest available image quality.

        The extracted text is displayed for the user to review.
        """

        # Make sure a screenshot has been uploaded.
        if self.original_image is None:
            messagebox.showwarning(
                "No Screenshot",
                "Please upload an Overwatch 2 screenshot first."
            )
            return

        # OCR cannot run without at least one selected region.
        if not self.selected_regions:
            messagebox.showwarning(
                "No Selected Regions",
                "Please draw at least one box around a statistic."
            )
            return

        # Verify that the Tesseract application is accessible.
        if not os.path.isfile(TESSERACT_PATH):
            messagebox.showerror(
                "OCR Installation Error",
                "Tesseract could not be found at:\n"
                f"{TESSERACT_PATH}"
            )
            return

        extracted_results = []

        try:
            # Process every region individually so each statistic
            # can be identified and reviewed separately.
            for region in self.selected_regions:

                field = region["field"]
                coordinates = region["coordinates"]

                # Crop the selected area from the original image.
                cropped_image = self.original_image.crop(
                    coordinates
                )

                # Enlarge the crop to help OCR recognize small text.
                enlarged_image = cropped_image.resize(
                    (
                        cropped_image.width * 3,
                        cropped_image.height * 3
                    ),
                    Image.Resampling.LANCZOS
                )

                # Convert the image to grayscale.
                processed_image = enlarged_image.convert("L")

                # Increase contrast to make text easier to recognize.
                processed_image = ImageEnhance.Contrast(
                    processed_image
                ).enhance(2.0)

                # Sharpen the image to improve text clarity.
                processed_image = processed_image.filter(
                    ImageFilter.SHARPEN
                )

                # Use numeric recognition for match statistics.
                if field in [
                    "Eliminations",
                    "Deaths",
                    "Assists"
                ]:
                    ocr_config = (
                        "--oem 3 --psm 7 "
                        "-c tessedit_char_whitelist=0123456789"
                    )

                elif field == "Match Duration":
                    ocr_config = (
                        "--oem 3 --psm 7 "
                        "-c tessedit_char_whitelist=0123456789:."
                    )

                else:
                    # Hero and Match Result require normal text recognition.
                    ocr_config = "--oem 3 --psm 7"

                # Ask Tesseract to recognize the text in the crop.
                recognized_text = pytesseract.image_to_string(
                    processed_image,
                    config=ocr_config
                ).strip()

                # Store the field name alongside its extracted text.
                extracted_results.append(
                    (field, recognized_text)
                )

                        # Open an editable review window so the user can
            # verify and correct the recognized statistics.
            self.open_review_window(extracted_results)

        except Exception as error:
            messagebox.showerror(
                "OCR Processing Error",
                f"Something went wrong during OCR:\n{error}"
            )
                # -----------------------------------------------------
    # OCR REVIEW AND EDIT WINDOW
    # -----------------------------------------------------

    def open_review_window(self, extracted_results):
        """
        Opens a separate window where users can review and
        correct statistics recognized by the OCR system.

        The editable fields allow users to fix OCR mistakes
        before eventually importing the statistics.
        """

        # Create a secondary window for reviewing OCR results.
        self.review_window = tk.Toplevel(self)
        self.review_window.title("Review Imported Statistics")
        self.review_window.geometry("500x650")
        self.review_window.minsize(400, 500)

        # Keep track of the editable values.
        self.review_entries = {}

        # Main heading.
        ttk.Label(
            self.review_window,
            text="Review Imported Match Statistics",
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        # Explain why the user should review the extracted values.
        ttk.Label(
            self.review_window,
            text=(
                "Check each recognized value and correct any "
                "mistakes before importing."
            ),
            wraplength=420,
            justify="center"
        ).pack(pady=5)

        # Create a container for the editable statistic fields.
        fields_frame = ttk.Frame(self.review_window)
        fields_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        # Create one editable input for every recognized statistic.
        for field, recognized_text in extracted_results:

            # Replace empty OCR results with a blank field.
            if not recognized_text:
                recognized_text = ""

            # Create a label for the statistic.
            ttk.Label(
                fields_frame,
                text=field,
                font=("Arial", 10, "bold")
            ).pack(
                anchor="w",
                pady=(8, 2)
            )

            # Create an editable input containing the OCR result.
            entry = ttk.Entry(
                fields_frame,
                font=("Arial", 11)
            )
            entry.pack(
                fill="x",
                pady=(0, 5)
            )

            # Insert the recognized text so users can edit it.
            entry.insert(0, recognized_text)

            # Store the entry using its statistic name.
            self.review_entries[field] = entry

        # -------------------------------------------------
        # REVIEW WINDOW BUTTONS
        # -------------------------------------------------

        button_frame = ttk.Frame(self.review_window)
        button_frame.pack(pady=15)

        # Allow the user to close the review without importing.
        ttk.Button(
            button_frame,
            text="Cancel",
            command=self.review_window.destroy
        ).pack(side="left", padx=5)

        # Collect the edited values for the next import stage.
        ttk.Button(
            button_frame,
            text="Confirm Values",
            command=self.confirm_review_values
        ).pack(side="left", padx=5)

    # -----------------------------------------------------
    # CONFIRM REVIEWED OCR VALUES
    # -----------------------------------------------------

    def confirm_review_values(self):
        """
        Collects the values after the user has reviewed them.

        For now, the confirmed values are displayed for testing.
        The next development stage will connect these values
        to the main Esports Performance Tracker.
        """

        confirmed_values = {}

        # Read the current contents of every editable field.
        for field, entry in self.review_entries.items():
            confirmed_values[field] = entry.get().strip()

        # Make sure the user has entered something.
        if not any(confirmed_values.values()):
            messagebox.showwarning(
                "Missing Statistics",
                "Please enter at least one statistic before confirming.",
                parent=self.review_window
            )
            return

        # Display the reviewed values for our current test.
        result_message = ""

        for field, value in confirmed_values.items():
            result_message += f"{field}: {value or 'Not provided'}\n"

        messagebox.showinfo(
            "Confirmed Statistics",
            result_message,
            parent=self.review_window
        )

        # Close the review window after confirmation.
        self.review_window.destroy()