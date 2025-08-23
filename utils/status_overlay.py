"""
Standardized StatusBox for the bottom-right corner using Tkinter.
Thread-safe updates are supported.
"""

import tkinter as tk


class StatusBox:
    """
    A tkinter-based status box displayed in the bottom-right corner of the screen.
    Provides methods to create, update, and manage a small window for status messages.
    """

    def __init__(self, root: tk.Tk, title: str = "Status", width: int = 250, height: int = 80):
        """
        Initializes the StatusBox with a title and dimensions.

        Args:
            root (tk.Tk): Existing Tk root (must be created in main thread).
            title (str): Window title.
            width (int): Width of the box.
            height (int): Height of the box.
        """
        self.root = root
        self.root.title(title)

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = screen_width - width - 20
        y = screen_height - height - 60
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.attributes("-topmost", True)
        self.root.resizable(False, False)
        self.root.overrideredirect(True)

        self.label = tk.Label(
            self.root,
            text="Initializing...",
            font=("Arial", 12),
            wraplength=width - 20,
            justify="left",
            bg="black",
            fg="white",
        )
        self.label.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        self.update_status("🔄 Waiting for scan...", color="white", bg="black")

    def update_status(self, message: str, color: str = "white", bg: str = "black"):
        """
        Thread-safe update of the status box text and colors.

        Args:
            message (str): Message to display.
            color (str): Text color.
            bg (str): Background color.
        """
        self.root.after(0, lambda: self._apply_status(message, color, bg))

    def _apply_status(self, message: str, color: str, bg: str):
        """Applies the status update to the label (runs in main thread)."""
        self.label.config(text=message, fg=color, bg=bg)
        self.root.configure(bg=bg)

    def mainloop(self):
        """Starts the Tkinter main loop."""
        self.root.mainloop()

    def quit(self):
        """Closes the status box and stops Tkinter main loop."""
        self.root.quit()

    def get_root(self) -> tk.Tk:
        """Returns the root Tk instance."""
        return self.root
