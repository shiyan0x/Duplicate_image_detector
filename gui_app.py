import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
from duplicate_detector import find_duplicates

ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class DuplicateDetectorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Duplicate Image Detector")
        self.geometry("900x700")

        # Configure grid layout (4x4)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=140, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Duplicate\nDetector", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Appearance Mode:", anchor="w")
        self.appearance_mode_label.grid(row=5, column=0, padx=20, pady=(10, 0))
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar_frame, values=["Light", "Dark", "System"],
                                                                       command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.grid(row=6, column=0, padx=20, pady=(10, 10))
        
        # Main Content
        self.entry_label = ctk.CTkLabel(self, text="Select Folder to Scan:", anchor="w")
        self.entry_label.grid(row=0, column=1, padx=20, pady=(20, 0), sticky="w")
        
        self.folder_path_entry = ctk.CTkEntry(self, placeholder_text="Path to folder...")
        self.folder_path_entry.grid(row=1, column=1, padx=(20, 0), pady=(0, 20), sticky="ew")
        
        self.browse_button = ctk.CTkButton(self, text="Browse", command=self.browse_folder, width=100)
        self.browse_button.grid(row=1, column=2, padx=20, pady=(0, 20))
        
        self.scan_button = ctk.CTkButton(self, text="Start Scan", command=self.start_scan_thread)
        self.scan_button.grid(row=1, column=3, padx=20, pady=(0, 20))

        # Results Area
        self.results_frame = ctk.CTkScrollableFrame(self, label_text="Scan Results")
        self.results_frame.grid(row=2, column=1, columnspan=3, padx=20, pady=20, sticky="nsew")
        
        # Action Area
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.grid(row=3, column=1, columnspan=3, padx=20, pady=(0, 20), sticky="ew")
        
        self.status_label = ctk.CTkLabel(self.action_frame, text="Ready", anchor="w")
        self.status_label.pack(side="left")
        
        self.delete_button = ctk.CTkButton(self.action_frame, text="Delete Selected", command=self.delete_selected, fg_color="red", hover_color="darkred", state="disabled")
        self.delete_button.pack(side="right")

        self.checkboxes = []

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.folder_path_entry.delete(0, tk.END)
            self.folder_path_entry.insert(0, folder_selected)

    def start_scan_thread(self):
        folder_path = self.folder_path_entry.get()
        if not folder_path or not os.path.exists(folder_path):
            messagebox.showerror("Error", "Please select a valid folder.")
            return

        self.scan_button.configure(state="disabled", text="Scanning...")
        self.delete_button.configure(state="disabled")
        self.status_label.configure(text="Scanning... This may take a while.")
        
        # Clear previous results
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        self.checkboxes = []

        # Run in separate thread to keep UI responsive
        threading.Thread(target=self.run_scan, args=(folder_path,), daemon=True).start()

    def run_scan(self, folder_path):
        try:
            duplicates, scanned_count = find_duplicates(folder_path)
            self.after(0, self.display_results, duplicates, scanned_count)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
        finally:
            self.after(0, self.reset_ui)

    def display_results(self, duplicates, scanned_count):
        self.status_label.configure(text=f"Scan complete. Scanned {scanned_count} groups. Found {len(duplicates)} sets of duplicates.")
        
        if not duplicates:
            lbl = ctk.CTkLabel(self.results_frame, text="No duplicates found.")
            lbl.pack(pady=10)
            return

        self.delete_button.configure(state="normal")

        for file_hash, file_list in duplicates.items():
            group_frame = ctk.CTkFrame(self.results_frame)
            group_frame.pack(fill="x", padx=5, pady=5)
            
            header = ctk.CTkLabel(group_frame, text=f"Hash: {file_hash}", font=ctk.CTkFont(weight="bold"))
            header.pack(anchor="w", padx=5, pady=2)
            
            # Sort file list to ensure consistent ordering (e.g., keep shortest path or first found)
            file_list.sort()

            for i, filepath in enumerate(file_list):
                row_frame = ctk.CTkFrame(group_frame, fg_color="transparent")
                row_frame.pack(fill="x", padx=10, pady=1)
                
                # Checkbox
                var = ctk.BooleanVar()
                chk = ctk.CTkCheckBox(row_frame, text=filepath, variable=var, onvalue=True, offvalue=False)
                chk.pack(anchor="w")
                
                # Auto-select all except the first one
                if i > 0:
                    chk.select()
                
                self.checkboxes.append((filepath, var, chk))

    def delete_selected(self):
        files_to_delete = [path for path, var, chk in self.checkboxes if var.get()]
        
        if not files_to_delete:
            messagebox.showinfo("Info", "No files selected for deletion.")
            return

        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete {len(files_to_delete)} files?"):
            return

        deleted_count = 0
        errors = []

        for filepath in files_to_delete:
            try:
                os.remove(filepath)
                deleted_count += 1
            except Exception as e:
                errors.append(f"{filepath}: {e}")

        # Refresh results (simple way: just re-scan or remove widgets)
        # For now, let's just update status and disable deleted checkboxes
        self.status_label.configure(text=f"Deleted {deleted_count} files.")
        
        if errors:
            messagebox.showerror("Errors", "\n".join(errors))
        
        # Trigger a re-scan to clean up the UI
        self.start_scan_thread()

    def reset_ui(self):
        self.scan_button.configure(state="normal", text="Start Scan")

if __name__ == "__main__":
    app = DuplicateDetectorApp()
    app.mainloop()
