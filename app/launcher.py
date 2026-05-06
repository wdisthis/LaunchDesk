import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
import os
import subprocess
import threading
from pathlib import Path

class ConfigManager:
    def __init__(self, config_path=None):
        if config_path is None:
            # Use path relative to the script location
            base_path = os.path.dirname(os.path.abspath(__file__))
            self.config_path = os.path.join(base_path, "config.json")
        else:
            self.config_path = config_path
        self.config = self.load_config()

    def load_config(self):
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"groups": [], "theme": {}}

    def save_config(self):
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

class AppCard(tk.Frame):
    def __init__(self, parent, app_data, theme, on_launch, on_delete_callback):
        super().__init__(parent, bg=theme['card'], padx=10, pady=10)
        self.app_data = app_data
        self.theme = theme
        self.on_delete_callback = on_delete_callback
        
        # Icon/Emoji
        self.icon_lbl = tk.Label(self, text=app_data.get('icon', '🚀'), 
                                font=("Segoe UI Emoji", 32),
                                bg=theme['card'], fg=theme['accent'])
        self.icon_lbl.pack(pady=(5, 0))
        
        # Name
        self.name_lbl = tk.Label(self, text=app_data['name'], 
                                font=("Inter", 12, "bold"),
                                bg=theme['card'], fg=theme['text'])
        self.name_lbl.pack()
        
        # Button Frame for Launch and Delete
        self.btn_frame = tk.Frame(self, bg=theme['card'])
        self.btn_frame.pack(pady=10, fill="x")

        self.btn = tk.Button(self.btn_frame, text="Launch", command=lambda: on_launch(app_data['path']),
                            bg=theme['accent'], fg=theme['bg'], 
                            font=("Inter", 10, "bold"),
                            relief="flat", cursor="hand2", padx=10)
        self.btn.pack(side="left", fill="x", expand=True)

        self.del_btn = tk.Button(self.btn_frame, text="×", command=lambda: self.on_delete(),
                                bg="#ef4444", fg="white",
                                font=("Inter", 10, "bold"),
                                relief="flat", cursor="hand2", width=2)
        self.del_btn.pack(side="right", padx=(5, 0))
        
        # Hover effects
        self.bind("<Enter>", self.on_hover)
        self.bind("<Leave>", self.on_leave)

    def on_hover(self, event):
        self.configure(bg="#475569")
        self.icon_lbl.configure(bg="#475569")
        self.name_lbl.configure(bg="#475569")

    def on_leave(self, event):
        self.configure(bg=self.theme['card'])
        self.icon_lbl.configure(bg=self.theme['card'])
        self.name_lbl.configure(bg=self.theme['card'])
        self.btn_frame.configure(bg=self.theme['card'])

    def on_delete(self):
        if messagebox.askyesno("Delete", f"Remove {self.app_data['name']}?"):
            self.on_delete_callback(self.app_data)

class LaunchDesk(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("LaunchDesk - Premium App Launcher")
        self.geometry("1000x700")
        self.configure(bg="#0f172a")
        
        self.cm = ConfigManager()
        self.theme = self.cm.config['theme']
        self.current_group_idx = 0
        
        self.setup_ui()

    def setup_ui(self):
        # Grid Configuration (Inspired by layout.css 12x7 grid)
        for i in range(12): self.grid_columnconfigure(i, weight=1)
        for i in range(7): self.grid_rowconfigure(i, weight=1)

        # Div 3: Top Header (1/1 to 2/11)
        self.header = tk.Frame(self, bg=self.theme['bg'], pady=20)
        self.header.grid(row=0, column=0, columnspan=10, sticky="nsew")
        
        self.title_lbl = tk.Label(self.header, text="LAUNCH DESK", 
                                 font=("Inter", 24, "bold"), 
                                 bg=self.theme['bg'], fg=self.theme['text'])
        self.title_lbl.pack(side="left", padx=30)
        
        # Div 2: Right Sidebar (1/11 to 7/13)
        self.right_sidebar = tk.Frame(self, bg=self.theme['sidebar'], width=180)
        self.right_sidebar.grid(row=0, column=10, rowspan=7, columnspan=2, sticky="nsew")
        
        tk.Label(self.right_sidebar, text="QUICK ACTIONS", font=("Inter", 10, "bold"),
                 bg=self.theme['sidebar'], fg=self.theme['secondary_text']).pack(pady=(30, 10))
        
        self.launch_all_btn = tk.Button(self.right_sidebar, text="🚀 LAUNCH ALL", 
                                       command=self.launch_current_group,
                                       bg=self.theme['accent'], fg=self.theme['bg'],
                                       font=("Inter", 11, "bold"), relief="flat", padx=20, pady=10)
        self.launch_all_btn.pack(pady=10, padx=20, fill="x")

        tk.Label(self.right_sidebar, text="MANAGEMENT", font=("Inter", 10, "bold"),
                 bg=self.theme['sidebar'], fg=self.theme['secondary_text']).pack(pady=(20, 10))

        self.add_app_btn = tk.Button(self.right_sidebar, text="+ Add Application", 
                                    command=self.show_add_app_dialog,
                                    bg=self.theme['card'], fg=self.theme['text'],
                                    font=("Inter", 10), relief="flat", padx=15, pady=8)
        self.add_app_btn.pack(pady=5, padx=20, fill="x")

        self.add_group_btn = tk.Button(self.right_sidebar, text="+ Add Category", 
                                      command=self.show_add_group_dialog,
                                      bg=self.theme['card'], fg=self.theme['text'],
                                      font=("Inter", 10), relief="flat", padx=15, pady=8)
        self.add_group_btn.pack(pady=5, padx=20, fill="x")

        self.del_group_btn = tk.Button(self.right_sidebar, text="- Remove Category", 
                                      command=self.delete_current_group,
                                      bg="#ef4444", fg="white",
                                      font=("Inter", 10), relief="flat", padx=15, pady=8)
        self.del_group_btn.pack(pady=5, padx=20, fill="x")

        tk.Label(self.right_sidebar, text="THEME", font=("Inter", 10, "bold"),
                 bg=self.theme['sidebar'], fg=self.theme['secondary_text']).pack(pady=(20, 10))

        self.theme_btn = tk.Button(self.right_sidebar, text="Toggle Theme", 
                                  command=self.toggle_theme,
                                  bg=self.theme['card'], fg=self.theme['text'],
                                  font=("Inter", 10), relief="flat", padx=15, pady=8)
        self.theme_btn.pack(pady=5, padx=20, fill="x")

        # Div 7: Left Sidebar (2/1 to 6/4) -> Used for Groups
        self.left_sidebar = tk.Frame(self, bg=self.theme['sidebar'], width=200)
        self.left_sidebar.grid(row=1, column=0, rowspan=5, columnspan=3, sticky="nsew", padx=(0, 5))
        
        tk.Label(self.left_sidebar, text="CATEGORIES", font=("Inter", 10, "bold"),
                 bg=self.theme['sidebar'], fg=self.theme['secondary_text']).pack(pady=(20, 10))
        
        self.group_list_frame = tk.Frame(self.left_sidebar, bg=self.theme['sidebar'])
        self.group_list_frame.pack(fill="both", expand=True)
        self.refresh_group_list()

        # Div 6: Main Content (2/4 to 7/10)
        self.main_content = tk.Frame(self, bg=self.theme['bg'])
        self.main_content.grid(row=1, column=3, rowspan=5, columnspan=7, sticky="nsew", padx=10, pady=10)
        
        self.group_title = tk.Label(self.main_content, text="Select a Category", 
                                   font=("Inter", 18, "bold"), 
                                   bg=self.theme['bg'], fg=self.theme['text'])
        self.group_title.pack(anchor="w", pady=(0, 20))
        
        self.cards_container = tk.Canvas(self.main_content, bg=self.theme['bg'], highlightthickness=0)
        self.cards_container.pack(fill="both", expand=True)
        
        self.cards_frame = tk.Frame(self.cards_container, bg=self.theme['bg'])
        self.cards_container.create_window((0, 0), window=self.cards_frame, anchor="nw")
        
        # Div 8: Bottom Left (6/1 to 8/4) -> Info/Status
        self.status_bar = tk.Frame(self, bg=self.theme['sidebar'], height=40)
        self.status_bar.grid(row=6, column=0, columnspan=3, sticky="nsew")
        self.status_lbl = tk.Label(self.status_bar, text="Ready", font=("Inter", 9),
                                  bg=self.theme['sidebar'], fg=self.theme['secondary_text'])
        self.status_lbl.pack(side="left", padx=20, pady=10)

        self.refresh_apps()

    def refresh_group_list(self):
        for widget in self.group_list_frame.winfo_children():
            widget.destroy()
            
        for i, group in enumerate(self.cm.config['groups']):
            btn = tk.Button(self.group_list_frame, text=group['name'].upper(),
                            command=lambda idx=i: self.select_group(idx),
                            bg=self.theme['sidebar'], fg=self.theme['text'],
                            font=("Inter", 11), relief="flat", anchor="w",
                            padx=30, pady=12, activebackground=self.theme['accent'])
            btn.pack(fill="x")
            if i == self.current_group_idx:
                btn.configure(fg=self.theme['accent'])

    def select_group(self, idx):
        self.current_group_idx = idx
        self.refresh_group_list()
        self.refresh_apps()

    def refresh_apps(self):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()
            
        if not self.cm.config['groups']:
            self.group_title.configure(text="No Categories Found")
            return

        group = self.cm.config['groups'][self.current_group_idx]
        self.group_title.configure(text=group['name'])
        
        cols = 3
        for i, app in enumerate(group['apps']):
            card = AppCard(self.cards_frame, app, self.theme, self.launch_app, self.delete_app)
            card.grid(row=i // cols, column=i % cols, padx=15, pady=15, sticky="nsew")

    def delete_app(self, app_data):
        group = self.cm.config['groups'][self.current_group_idx]
        group['apps'].remove(app_data)
        self.cm.save_config()
        self.refresh_apps()

    def show_add_app_dialog(self):
        if not self.cm.config['groups']:
            messagebox.showwarning("Warning", "Create a category first!")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Add Application")
        dialog.geometry("400x400")
        dialog.configure(bg=self.theme['sidebar'])
        
        tk.Label(dialog, text="Add New Application", font=("Inter", 14, "bold"), 
                 bg=self.theme['sidebar'], fg=self.theme['text']).pack(pady=20)
        
        tk.Label(dialog, text="App Name:", bg=self.theme['sidebar'], fg=self.theme['secondary_text']).pack()
        name_ent = tk.Entry(dialog, bg=self.theme['card'], fg=self.theme['text'], relief="flat", insertbackground="white")
        name_ent.pack(pady=5, padx=30, fill="x")
        
        tk.Label(dialog, text="Emoji Icon:", bg=self.theme['sidebar'], fg=self.theme['secondary_text']).pack()
        icon_ent = tk.Entry(dialog, bg=self.theme['card'], fg=self.theme['text'], relief="flat", insertbackground="white")
        icon_ent.insert(0, "🚀")
        icon_ent.pack(pady=5, padx=30, fill="x")
        
        tk.Label(dialog, text="App Path:", bg=self.theme['sidebar'], fg=self.theme['secondary_text']).pack()
        path_frame = tk.Frame(dialog, bg=self.theme['sidebar'])
        path_frame.pack(fill="x", padx=30)
        path_ent = tk.Entry(path_frame, bg=self.theme['card'], fg=self.theme['text'], relief="flat", insertbackground="white")
        path_ent.pack(side="left", fill="x", expand=True, pady=5)
        
        def browse():
            p = filedialog.askopenfilename()
            if p:
                path_ent.delete(0, tk.END)
                path_ent.insert(0, p)
        
        tk.Button(path_frame, text="...", command=browse, bg=self.theme['card'], fg=self.theme['text'], relief="flat").pack(side="right", padx=5)
        
        def save():
            name = name_ent.get()
            path = path_ent.get()
            icon = icon_ent.get()
            if name and path:
                self.cm.config['groups'][self.current_group_idx]['apps'].append({
                    "name": name, "path": path, "icon": icon
                })
                self.cm.save_config()
                self.refresh_apps()
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Name and Path are required")

        tk.Button(dialog, text="SAVE", command=save, bg=self.theme['accent'], fg=self.theme['bg'],
                  font=("Inter", 10, "bold"), relief="flat", padx=20, pady=10).pack(pady=20)

    def show_add_group_dialog(self):
        from tkinter import simpledialog
        name = simpledialog.askstring("New Category", "Enter category name:", parent=self)
        if name:
            self.cm.config['groups'].append({"name": name, "apps": []})
            self.cm.save_config()
            self.refresh_group_list()
            self.select_group(len(self.cm.config['groups']) - 1)

    def delete_current_group(self):
        if not self.cm.config['groups']:
            return
            
        group = self.cm.config['groups'][self.current_group_idx]
        if messagebox.askyesno("Delete Category", f"Are you sure you want to delete the category '{group['name']}' and all its applications?"):
            self.cm.config['groups'].pop(self.current_group_idx)
            self.cm.save_config()
            self.current_group_idx = max(0, self.current_group_idx - 1)
            self.refresh_group_list()
            self.refresh_apps()

    def toggle_theme(self):
        if self.theme['accent'] == "#38bdf8":
            self.theme.update({
                "bg": "#064e3b", "sidebar": "#065f46", "card": "#047857", "accent": "#10b981",
            })
        else:
            self.theme.update({
                "bg": "#0f172a", "sidebar": "#1e293b", "card": "#334155", "accent": "#38bdf8",
            })
        self.cm.save_config()
        for widget in self.winfo_children():
            widget.destroy()
        self.configure(bg=self.theme['bg'])
        self.setup_ui()

    def launch_app(self, path):
        def _run():
            try:
                self.set_status(f"Launching {path}...")
                # Use start on Windows to run as detached process
                subprocess.Popen(path, shell=True)
                self.set_status("App launched successfully")
            except Exception as e:
                self.set_status(f"Error: {str(e)}")
                messagebox.showerror("Error", f"Could not launch app: {e}")
        
        threading.Thread(target=_run).start()

    def launch_current_group(self):
        group = self.cm.config['groups'][self.current_group_idx]
        for app in group['apps']:
            self.launch_app(app['path'])
        self.set_status(f"Launched all apps in {group['name']}")

    def set_status(self, msg):
        self.status_lbl.configure(text=msg)

if __name__ == "__main__":
    app = LaunchDesk()
    app.mainloop()
