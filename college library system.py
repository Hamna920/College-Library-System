import tkinter as tk
from tkinter import filedialog, messagebox
import csv
from pathlib import Path
import logging

logging.basicConfig(
    filename="library_errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

BUTTON_BG = "#4f81bd"
BUTTON_FG = "black"
BUTTON_ACTIVE_BG = "#3b6ea5"

class LibraryBook:
    def __init__(self, title, author, publisher, publication_date):
        self.title = title.strip()
        self.author = author.strip()
        self.publisher = publisher.strip()
        self.publication_date = publication_date.strip()

    def is_valid(self):
        return all([self.title, self.author, self.publisher, self.publication_date])

class IndexManager:
    def __init__(self, root):
        self.root = root
        self.root.title("College Library Index System")
        self.root.geometry("920x760")
        self.root.resizable(False, False)

        self.source_file = tk.StringVar()
        self.target_file = tk.StringVar()
        self.records = []
        self.preview_rows = []

        self.create_interface()

    def create_interface(self):
        main_area = tk.Frame(self.root, bg="#ffffff", bd=2, relief="solid")
        main_area.pack(fill="both", expand=True, padx=10, pady=10)

        title_bar = tk.Label(
            main_area,
            text="Library Book Indexing System",
            font=("Calibri", 22, "bold"),
            bg="white",
            pady=18
        )
        title_bar.pack(fill="x")

        file_section = tk.Frame(main_area, bg="white")
        file_section.pack(fill="x", padx=20, pady=15)

        file_section.columnconfigure(0, weight=1)
        file_section.columnconfigure(1, weight=2)
        file_section.columnconfigure(2, weight=1)

        self.add_row(file_section, "Input File", self.source_file, 0, self.pick_input)
        self.add_row(file_section, "Output File", self.target_file, 1, self.pick_output)

        preview_label = tk.Label(
            main_area,
            text="Preview of Input Data",
            font=("Calibri", 14),
            bg="white",
            anchor="w"
        )
        preview_label.pack(fill="x", padx=20, pady=(10, 5))

        preview_container = tk.Frame(main_area, bg="white", bd=1, relief="solid")
        preview_container.pack(fill="both", expand=False, padx=20)

        self.preview_canvas = tk.Canvas(preview_container, bg="white", highlightthickness=0, height=160)
        self.preview_canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(preview_container, orient="vertical", command=self.preview_canvas.yview)
        scrollbar.pack(side="right", fill="y")
        self.preview_canvas.configure(yscrollcommand=scrollbar.set)

        self.preview_frame = tk.Frame(self.preview_canvas, bg="white")
        self.preview_canvas.create_window((0, 0), window=self.preview_frame, anchor="nw")
        self.preview_frame.bind(
            "<Configure>",
            lambda e: self.preview_canvas.configure(scrollregion=self.preview_canvas.bbox("all"))
        )

        headers = ["Title", "Author", "Publisher", "Publication Date"]
        for i, heading in enumerate(headers):
            cell = tk.Label(
                self.preview_frame,
                text=heading,
                font=("Calibri", 12, "bold"),
                bg="white",
                padx=10,
                pady=14
            )
            cell.grid(row=0, column=i, sticky="nsew")
            self.preview_frame.columnconfigure(i, weight=1)

        control_bar = tk.Frame(main_area, bg="white")
        control_bar.pack(fill="x", padx=20, pady=18)

        self.make_button(control_bar, "Generate Index", self.generate_index).grid(row=0, column=0, padx=6, ipady=8)
        self.make_button(control_bar, "Clear", self.reset_form, width=12).grid(row=0, column=1, padx=6, ipady=8)
        self.make_button(control_bar, "Exit", self.root.destroy, width=10).grid(row=0, column=2, padx=6, ipady=8)

        status_frame = tk.Frame(main_area, bg="white", bd=1, relief="solid")
        status_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))

        self.status_text = tk.Label(
            status_frame,
            text="Status: Ready",
            font=("Calibri", 12),
            bg="white",
            justify="left",
            anchor="nw",
            padx=15,
            pady=15
        )
        self.status_text.pack(anchor="nw")

    def make_button(self, parent, text, command, width=18):
        return tk.Button(
            parent,
            text=text,
            width=width,
            font=("Calibri", 12),
            command=command,
            bd=1,
            relief="solid",
            bg=BUTTON_BG,
            fg=BUTTON_FG,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=BUTTON_FG,
            highlightthickness=0,
            cursor="hand2"
        )

    def add_row(self, parent, label_text, variable, row_number, browse_action):
        label = tk.Label(
            parent, text=f"{label_text}:", font=("Calibri", 12),
            bg="white", bd=1, relief="solid", width=16
        )
        label.grid(row=row_number, column=0, padx=8, pady=10, sticky="w")

        entry = tk.Entry(parent, textvariable=variable, font=("Calibri", 12), bd=1, relief="solid")
        entry.grid(row=row_number, column=1, padx=8, pady=10, sticky="ew", ipady=6)

        button = tk.Button(
            parent,
            text="Browse",
            font=("Calibri", 12),
            command=browse_action,
            bd=1,
            relief="solid",
            bg=BUTTON_BG,
            fg=BUTTON_FG,
            activebackground=BUTTON_ACTIVE_BG,
            activeforeground=BUTTON_FG,
            highlightthickness=0,
            cursor="hand2"
        )
        button.grid(row=row_number, column=2, padx=8, pady=10, ipadx=35, ipady=8)

    def clear_preview(self):
        for row in self.preview_rows:
            for cell in row:
                cell.destroy()
        self.preview_rows = []

    def pick_input(self):
        filename = filedialog.askopenfilename(
            title="Choose input file",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            self.source_file.set(filename)
            self.load_preview(filename)

    def pick_output(self):
        filename = filedialog.asksaveasfilename(
            title="Choose output file",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            self.target_file.set(filename)
            self.status_text.config(text=f"Status: Output file selected\n{filename}")

    def read_books(self, path):
        books = []
        try:
            with open(path, newline="", encoding="utf-8-sig") as file:
                if path.lower().endswith(".csv"):
                    reader = csv.DictReader(file)
                    for row in reader:
                        title = row.get("title", row.get("Title", ""))
                        author = row.get("author", row.get("Author", ""))
                        publisher = row.get("publisher", row.get("Publisher", ""))
                        publication_date = row.get(
                            "publicationDate",
                            row.get("publication_date", row.get("Publication Date", ""))
                        )
                        books.append(LibraryBook(title, author, publisher, publication_date))
                else:
                    for line in file:
                        parts = [part.strip() for part in line.strip().split(",")]
                        if len(parts) >= 4:
                            books.append(LibraryBook(parts[0], parts[1], parts[2], parts[3]))
        except FileNotFoundError as e:
            logging.error(f"File not found: {path} - {e}")
            messagebox.showerror("File Error", "Input file was not found.")
        except PermissionError as e:
            logging.error(f"Permission denied reading file: {path} - {e}")
            messagebox.showerror("Permission Error", "You do not have permission to read this file.")
        except Exception as e:
            logging.error(f"Unexpected read error for {path}: {e}")
            messagebox.showerror("Error", f"An error occurred while reading the file: {e}")
        return books

    def load_preview(self, path):
        if not Path(path).exists():
            messagebox.showerror("File Error", "Input file was not found.")
            return

        self.clear_preview()
        self.records = self.read_books(path)

        for i, book in enumerate(self.records, start=1):
            row = [
                tk.Label(self.preview_frame, text=book.title, bg="white", anchor="w", padx=10),
                tk.Label(self.preview_frame, text=book.author, bg="white", anchor="w", padx=10),
                tk.Label(self.preview_frame, text=book.publisher, bg="white", anchor="w", padx=10),
                tk.Label(self.preview_frame, text=book.publication_date, bg="white", anchor="w", padx=10),
            ]
            for j, cell in enumerate(row):
                cell.grid(row=i, column=j, sticky="nsew")
            self.preview_rows.append(row)

        self.status_text.config(text=f"Status: Preview loaded successfully\nRecords found: {len(self.records)}")

    def create_reference(self, title, number):
        letters = "".join(ch for ch in title if ch.isalpha()).lower()
        prefix = letters[:4] if letters else "book"
        return f"{prefix}{number:02d}"

    def generate_index(self):
        input_path = self.source_file.get().strip()
        output_path = self.target_file.get().strip()

        if not input_path or not Path(input_path).exists():
            messagebox.showerror("Error", "Please choose a valid input file.")
            return

        if not output_path:
            messagebox.showerror("Error", "Please choose an output file.")
            return

        books = self.read_books(input_path)
        if not books:
            messagebox.showerror("Error", "No valid records were found in the input file.")
            return

        invalid_rows = [book for book in books if not book.is_valid()]
        if invalid_rows:
            logging.error("Validation failed: missing data found in input file.")
            messagebox.showerror("Validation Error", "Records with missing data were found. Please fix the input file.")
            return

        output_lines = []
        for i, book in enumerate(books, start=1):
            ref = self.create_reference(book.title, i)
            output_lines.append(f"{ref}: {book.title}, {book.author}, {book.publisher}, {book.publication_date}")

        try:
            with open(output_path, "w", encoding="utf-8") as file:
                file.write("\n".join(output_lines))
        except PermissionError as e:
            logging.error(f"Permission denied writing file: {output_path} - {e}")
            messagebox.showerror("Permission Error", "You do not have permission to write to this file.")
            return
        except Exception as e:
            logging.error(f"Unexpected write error for {output_path}: {e}")
            messagebox.showerror("Error", f"An error occurred while writing the file: {e}")
            return

        self.status_text.config(text=f"Status: Index generation complete\n{len(output_lines)} records written successfully.")
        messagebox.showinfo("Success", "The indexed file has been created.")

    def reset_form(self):
        self.source_file.set("")
        self.target_file.set("")
        self.records = []
        self.clear_preview()
        self.status_text.config(text="Status: Ready")

if __name__ == "__main__":
    root = tk.Tk()
    app = IndexManager(root)
    root.mainloop()


