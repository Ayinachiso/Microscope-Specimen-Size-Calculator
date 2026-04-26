"""Tkinter desktop app for the microscope calculator."""

from __future__ import annotations

from pathlib import Path
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from uuid import uuid4

from PIL import Image, ImageTk

from core import calculate_real_size, format_breakdown, get_supported_microscopes, get_supported_units
from database import fetch_records, init_db, save_record

PROJECT_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = PROJECT_DIR / "static" / "uploads"
PREVIEW_BOX_SIZE = (260, 220)


class MicroscopeCalculatorGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        # Main window settings.
        self.title("Microscope Specimen Size Calculator")
        self.geometry("1040x760")
        self.minsize(920, 680)

        # I keep these two so image upload + preview stay in sync.
        self.chosen_image_path: Path | None = None
        self.preview_photo_image: ImageTk.PhotoImage | None = None

        self.user_name_var = tk.StringVar()
        self.measured_mm_var = tk.StringVar()
        self.scope_var = tk.StringVar(value=get_supported_microscopes()[0])
        self.unit_choice_var = tk.StringVar(value="um")
        self.image_label_var = tk.StringVar(value="No image selected")

        self._build_styles()
        self._build_layout()
        self.reload_records_table()

    def _build_styles(self) -> None:
        # I used a calm style so this still looks clean but not too plain.
        style_pack = ttk.Style(self)
        style_pack.theme_use("clam")

        style_pack.configure("Main.TFrame", background="#f4fbfb")
        style_pack.configure("Card.TFrame", background="#ffffff")
        style_pack.configure("Header.TLabel", font=("Segoe UI", 17, "bold"), background="#f4fbfb", foreground="#0e3b43")
        style_pack.configure("Sub.TLabel", font=("Segoe UI", 10), background="#f4fbfb", foreground="#4d6870")
        style_pack.configure("Field.TLabel", font=("Segoe UI", 10, "bold"), background="#ffffff", foreground="#0e3b43")

        style_pack.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=8)

    def _build_layout(self) -> None:
        # Big container for the whole page.
        page = ttk.Frame(self, style="Main.TFrame", padding=16)
        page.pack(fill=tk.BOTH, expand=True)

        top_block = ttk.Frame(page, style="Main.TFrame")
        top_block.pack(fill=tk.X, pady=(0, 14))

        ttk.Label(top_block, text="Microscope Specimen Size Calculator", style="Header.TLabel").pack(anchor=tk.W)
        ttk.Label(
            top_block,
            text="Desktop interface for entering specimen data, computing real size, and viewing saved records.",
            style="Sub.TLabel",
        ).pack(anchor=tk.W)

        body = ttk.Frame(page, style="Main.TFrame")
        body.pack(fill=tk.BOTH, expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_input_panel(body)
        self._build_output_panel(body)

    def _build_input_panel(self, parent: ttk.Frame) -> None:
        # Left side card: all user inputs live here.
        left_card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        for row_number in range(10):
            left_card.rowconfigure(row_number, pad=6)

        ttk.Label(left_card, text="Username", style="Field.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Entry(left_card, textvariable=self.user_name_var, width=40).grid(row=1, column=0, sticky="ew")

        ttk.Label(left_card, text="Measured Size (mm)", style="Field.TLabel").grid(row=2, column=0, sticky="w")
        ttk.Entry(left_card, textvariable=self.measured_mm_var, width=40).grid(row=3, column=0, sticky="ew")

        ttk.Label(left_card, text="Microscope Type", style="Field.TLabel").grid(row=4, column=0, sticky="w")
        scope_menu = ttk.Combobox(
            left_card,
            textvariable=self.scope_var,
            values=get_supported_microscopes(),
            state="readonly",
            width=37,
        )
        scope_menu.grid(row=5, column=0, sticky="ew")

        ttk.Label(left_card, text="Output Unit", style="Field.TLabel").grid(row=6, column=0, sticky="w")
        unit_menu = ttk.Combobox(
            left_card,
            textvariable=self.unit_choice_var,
            values=get_supported_units(),
            state="readonly",
            width=37,
        )
        unit_menu.grid(row=7, column=0, sticky="ew")

        image_tools = ttk.Frame(left_card, style="Card.TFrame")
        image_tools.grid(row=8, column=0, sticky="ew", pady=(6, 0))
        image_tools.columnconfigure(0, weight=1)

        ttk.Button(image_tools, text="Upload Image", command=self.choose_image_file).grid(row=0, column=0, sticky="w")
        ttk.Label(image_tools, textvariable=self.image_label_var, foreground="#4d6870").grid(row=1, column=0, sticky="w", pady=(6, 0))

        self.preview_label = ttk.Label(left_card, text="Image preview appears here", foreground="#6f7f85")
        self.preview_label.grid(row=9, column=0, sticky="nsew", pady=(10, 8))

        ttk.Button(left_card, text="Calculate and Save", style="Action.TButton", command=self.run_calculation).grid(
            row=10,
            column=0,
            sticky="ew",
            pady=(8, 0),
        )

        left_card.columnconfigure(0, weight=1)

    def _build_output_panel(self, parent: ttk.Frame) -> None:
        # Right side card: result text + records table.
        right_card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        right_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        right_card.columnconfigure(0, weight=1)
        right_card.rowconfigure(2, weight=1)

        ttk.Label(right_card, text="Result Breakdown", style="Field.TLabel").grid(row=0, column=0, sticky="w")

        self.output_box = tk.Text(right_card, height=10, wrap=tk.WORD, font=("Consolas", 10), bg="#f8fcfc", relief=tk.FLAT)
        self.output_box.grid(row=1, column=0, sticky="ew", pady=(6, 10))
        self.output_box.insert(tk.END, "Run a calculation to see result details.")
        self.output_box.config(state=tk.DISABLED)

        ttk.Label(right_card, text="Saved Records", style="Field.TLabel").grid(row=2, column=0, sticky="sw")

        table_columns = ("id", "username", "measured", "real", "microscope", "unit", "created_at")
        self.records_table = ttk.Treeview(right_card, columns=table_columns, show="headings", height=12)

        self.records_table.heading("id", text="ID")
        self.records_table.heading("username", text="Username")
        self.records_table.heading("measured", text="Measured (mm)")
        self.records_table.heading("real", text="Real (mm)")
        self.records_table.heading("microscope", text="Microscope")
        self.records_table.heading("unit", text="Unit")
        self.records_table.heading("created_at", text="Created At")

        self.records_table.column("id", width=42, anchor=tk.CENTER)
        self.records_table.column("username", width=120)
        self.records_table.column("measured", width=105, anchor=tk.E)
        self.records_table.column("real", width=105, anchor=tk.E)
        self.records_table.column("microscope", width=150)
        self.records_table.column("unit", width=60, anchor=tk.CENTER)
        self.records_table.column("created_at", width=125)

        self.records_table.grid(row=3, column=0, sticky="nsew")

        y_scroll = ttk.Scrollbar(right_card, orient=tk.VERTICAL, command=self.records_table.yview)
        self.records_table.configure(yscrollcommand=y_scroll.set)
        y_scroll.grid(row=3, column=1, sticky="ns")

        ttk.Button(right_card, text="Refresh Records", command=self.reload_records_table).grid(row=4, column=0, sticky="ew", pady=(10, 0))

        right_card.rowconfigure(3, weight=1)

    def choose_image_file(self) -> None:
        # Open a file picker so the user can attach a specimen image.
        picked_file = filedialog.askopenfilename(
            title="Choose specimen image",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"),
                ("All Files", "*.*"),
            ],
        )

        if not picked_file:
            return

        self.chosen_image_path = Path(picked_file)
        self.image_label_var.set(self.chosen_image_path.name)
        self._load_preview_image(self.chosen_image_path)

    def _load_preview_image(self, image_path: Path) -> None:
        # If image opens fine, show a small preview in the form.
        try:
            with Image.open(image_path) as opened_image:
                opened_image.thumbnail(PREVIEW_BOX_SIZE)
                self.preview_photo_image = ImageTk.PhotoImage(opened_image)
                self.preview_label.configure(image=self.preview_photo_image, text="")
        except OSError:
            self.preview_photo_image = None
            self.preview_label.configure(image="", text="Unable to load image preview")

    def _copy_image_to_uploads(self) -> str | None:
        if self.chosen_image_path is None:
            return None

        # I make a unique name so files do not overwrite each other.
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        image_suffix = self.chosen_image_path.suffix.lower() or ".png"
        new_file_name = f"{uuid4().hex}{image_suffix}"
        final_path = UPLOAD_FOLDER / new_file_name

        shutil.copy2(self.chosen_image_path, final_path)
        return f"uploads/{new_file_name}"

    def run_calculation(self) -> None:
        # Username is required because every record is tied to a user.
        user_name = self.user_name_var.get().strip()
        if not user_name:
            messagebox.showerror("Missing username", "Please enter a username before calculating.")
            return

        try:
            # Convert text to float and run the main calculation.
            measured_mm = float(self.measured_mm_var.get().strip())
            calc_result = calculate_real_size(measured_mm, self.scope_var.get(), self.unit_choice_var.get())
        except ValueError as err:
            messagebox.showerror("Invalid input", str(err))
            return

        saved_image_rel_path = self._copy_image_to_uploads()

        save_record(
            username=user_name,
            measured_size_mm=calc_result.measured_size_mm,
            real_size_mm=calc_result.real_size_mm,
            microscope_type=calc_result.microscope_type,
            output_unit=calc_result.output_unit,
            image_path=saved_image_rel_path,
        )

        output_text = format_breakdown(calc_result)
        if saved_image_rel_path:
            output_text += f"\nImage Saved: {saved_image_rel_path}"

        self.output_box.config(state=tk.NORMAL)
        self.output_box.delete("1.0", tk.END)
        self.output_box.insert(tk.END, output_text)
        self.output_box.config(state=tk.DISABLED)

        self.reload_records_table()
        messagebox.showinfo("Saved", "Calculation done and saved to your records.")

    def reload_records_table(self) -> None:
        # Clear old rows first so table refresh is clean.
        for row_id in self.records_table.get_children():
            self.records_table.delete(row_id)

        for saved_row in fetch_records(limit=200):
            self.records_table.insert(
                "",
                tk.END,
                values=(
                    saved_row["id"],
                    saved_row["username"],
                    f"{saved_row['measured']:.6f}",
                    f"{saved_row['real']:.10f}",
                    saved_row["microscope"],
                    saved_row["unit"],
                    saved_row["created_at"],
                ),
            )


def main() -> None:
    init_db()
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    window = MicroscopeCalculatorGUI()
    window.mainloop()


if __name__ == "__main__":
    main()
