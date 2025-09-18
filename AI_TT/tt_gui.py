import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
import tt_ai  # Import your engine

class TimetableGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Timetable AI Helper")
        self.root.geometry("700x500")

        # File input
        tk.Label(root, text="Dataset CSV:").pack(anchor="w", padx=10, pady=5)
        self.csv_entry = tk.Entry(root, width=60)
        self.csv_entry.pack(side="left", padx=10)
        tk.Button(root, text="Browse", command=self.browse_csv).pack(side="left")

        # Output directory
        tk.Label(root, text="Output Directory:").pack(anchor="w", padx=10, pady=5)
        self.outdir_entry = tk.Entry(root, width=60)
        self.outdir_entry.insert(0, "results")
        self.outdir_entry.pack(side="left", padx=10)
        tk.Button(root, text="Browse", command=self.browse_outdir).pack(side="left")

        # Run button
        tk.Button(root, text="Run Scheduler", command=self.run_scheduler).pack(pady=15)

        # Console output
        tk.Label(root, text="Console Output:").pack(anchor="w", padx=10)
        self.text_output = tk.Text(root, wrap="word", height=20, width=80, bg="black", fg="white")
        self.text_output.pack(padx=10, pady=5, fill="both", expand=True)

    def browse_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if file_path:
            self.csv_entry.delete(0, tk.END)
            self.csv_entry.insert(0, file_path)

    def browse_outdir(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.outdir_entry.delete(0, tk.END)
            self.outdir_entry.insert(0, dir_path)

    def run_scheduler(self):
        input_path = self.csv_entry.get().strip()
        outdir = self.outdir_entry.get().strip()

        if not input_path or not os.path.exists(input_path):
            messagebox.showerror("Error", "Please select a valid CSV file.")
            return
        if not outdir:
            messagebox.showerror("Error", "Please select an output directory.")
            return

        # Run in thread to keep GUI responsive
        def task():
            self.append_text("Running timetable processing...\n")
            try:
                output = tt_ai.run_from_gui(input_path, outdir)
                self.append_text(output)
                self.append_text(f"\n✅ Finished! Results saved to {outdir}\n")
            except Exception as e:
                self.append_text(f"\n❌ Error: {e}\n")

        threading.Thread(target=task, daemon=True).start()

    def append_text(self, text):
        self.text_output.insert(tk.END, text)
        self.text_output.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = TimetableGUI(root)
    root.mainloop()
