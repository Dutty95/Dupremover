import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox
import os
from pathlib import Path

def remove_duplicates(input_path, output_path, ignore_case=False, progress_callback=None):
    seen = set()
    output_lines = []
    total_lines = 0
    
    # First pass: count lines for progress
    with open(input_path, 'r', encoding='utf-8') as f:
        total_lines = sum(1 for _ in f)
    
    processed = 0
    with open(input_path, 'r', encoding='utf-8') as f:
        for line in f:
            key = line.strip().lower() if ignore_case else line.strip()
            if key not in seen:
                seen.add(key)
                output_lines.append(line)  # keep original line (with original \n)
            processed += 1
            if progress_callback and processed % 1000 == 0:
                progress_callback(processed / total_lines * 100)
    
    if progress_callback:
        progress_callback(100)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(output_lines)
    
    return len(output_lines), total_lines - len(output_lines)

class DuplicateRemoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Duplicate Line Remover")
        self.root.geometry("700x500")
        self.root.minsize(600, 400)

        self.input_file = None
        self.output_file = None

        self.create_widgets()

    def create_widgets(self):
        # Header
        header = ttk.Label(self.root, text="Duplicate Line Remover", font=("Helvetica", 20, "bold"))
        header.pack(pady=20)

        # File selection frame
        file_frame = ttk.Frame(self.root)
        file_frame.pack(pady=10, padx=40, fill=X)

        self.file_label = ttk.Label(file_frame, text="No file selected", foreground="gray")
        self.file_label.pack(side=LEFT, expand=True, fill=X)

        ttk.Button(file_frame, text="Browse TXT File", bootstyle=PRIMARY, command=self.load_file).pack(side=RIGHT)

        # Options
        options_frame = ttk.Labelframe(self.root, text=" Options ", padding=15)
        options_frame.pack(pady=15, padx=40, fill=X)

        self.ignore_case_var = ttk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Ignore case (treat 'Hello' and 'hello' as same)", 
                       variable=self.ignore_case_var).pack(anchor=W)

        # Progress bar
        self.progress = ttk.Progressbar(self.root, mode='determinate', bootstyle=INFO)
        self.progress.pack(pady=15, padx=40, fill=X)
        self.progress.pack_forget()  # hidden initially

        # Status label
        self.status_label = ttk.Label(self.root, text="", foreground="green")
        self.status_label.pack(pady=10)

        # Action buttons
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=20)

        ttk.Button(btn_frame, text="Remove Duplicates & Save", 
                  bootstyle=SUCCESS, command=self.process_file).pack(side=LEFT, padx=10)
        ttk.Button(btn_frame, text="Save As...", bootstyle=SECONDARY, 
                  command=self.choose_output).pack(side=LEFT, padx=10)

    def load_file(self):
        path = filedialog.askopenfilename(
            title="Select Text File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if path:
            self.input_file = path
            filename = Path(path).name
            filesize = os.path.getsize(path) / (1024*1024)
            self.file_label.config(
                text=f"{filename} ({filesize:.2f} MB)",
                foreground="black"
            )
            self.status_label.config(text="File loaded successfully!", foreground="green")

    def choose_output(self):
        if not self.input_file:
            messagebox.showwarning("No file", "Please load a file first!")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=Path(self.input_file).stem + "_cleaned.txt",
            filetypes=[("Text files", "*.txt")]
        )
        if path:
            self.output_file = path
            self.status_label.config(text=f"Output will be saved to: {Path(path).name}", foreground="blue")

    def update_progress(self, value):
        self.progress['value'] = value
        self.root.update_idletasks()

    def process_file(self):
        if not self.input_file:
            messagebox.showerror("Error", "Please load a text file first!")
            return
        if not self.output_file:
            self.choose_output()
            if not self.output_file:
                return

        try:
            self.progress.pack(pady=15, padx=40, fill=X)
            self.progress['value'] = 0
            self.status_label.config(text="Processing... Please wait", foreground="orange")

            kept, removed = remove_duplicates(
                self.input_file,
                self.output_file,
                ignore_case=self.ignore_case_var.get(),
                progress_callback=self.update_progress
            )

            self.progress.pack_forget()
            self.status_label.config(
                text=f"Done! Kept {kept:,} unique lines • Removed {removed:,} duplicates",
                foreground="green"
            )
            messagebox.showinfo("Success", 
                              f"Duplicate removal complete!\n\n"
                              f"Unique lines: {kept:,}\n"
                              f"Duplicates removed: {removed:,}\n\n"
                              f"Saved to:\n{self.output_file}")

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
            self.status_label.config(text="Error occurred", foreground="red")

if __name__ == "__main__":
    app = ttk.Window(themename="superhero")  # Try: darkly, superhero, cyborg, vapor, solar
    DuplicateRemoverApp(app)
    app.mainloop()