import tkinter as tk
from tkinter import ttk, messagebox
import os
import json
import subprocess

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "quickclip_config.json")

def load_config():
    default_config = {"tabs": {"Favorites": []}}
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default_config
    return default_config

def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4)

def copy_file_to_clipboard(item):
    try:
        with open(os.path.normpath(item["path"]), "r", encoding="utf-8") as f:
            content = f.read()
        header = item.get("note", "").strip()
        if header: content = f"{header}\n\n---\n\n{content}"
        root.clipboard_clear()
        root.clipboard_append(content)
        root.update()
        status_label.config(text=f"Copied: {item['name']}", foreground="green")
    except Exception as e:
        status_label.config(text=f"Error: {e}", foreground="red")

def open_file_in_editor(item):
    try:
        subprocess.Popen(f'notepad.exe /A "{os.path.normpath(item["path"])}"', shell=True)
    except Exception as e:
        status_label.config(text=f"Error: {e}", foreground="red")

def update_shortcuts_list(event=None):
    tab = combo_del_shortcut_tab.get()
    if tab in current_config["tabs"]:
        combo_del_shortcut_name['values'] = [s['name'] for s in current_config["tabs"][tab]]

def refresh_ui_tabs():
    for tab_name, frame in list(tab_frames.items()):
        notebook.forget(frame)
        frame.destroy()
    tab_frames.clear()
    for tab_name, items in current_config["tabs"].items():
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=tab_name)
        tab_frames[tab_name] = frame
        for item in items:
            row = ttk.Frame(frame)
            row.pack(pady=4, fill="x", padx=10)
            ttk.Button(row, text=item["name"], command=lambda i=item: copy_file_to_clipboard(i)).pack(side="left", fill="x", expand=True)
            ttk.Button(row, text="Edit", width=6, command=lambda i=item: open_file_in_editor(i)).pack(side="right")
    combo_target_tab['values'] = list(current_config["tabs"].keys())
    combo_del_tab['values'] = list(current_config["tabs"].keys())
    combo_del_shortcut_tab['values'] = list(current_config["tabs"].keys())

def add_new():
    tab = combo_target_tab.get()
    if entry_btn.get() and entry_path.get() and tab:
        current_config["tabs"][tab].append({"name": entry_btn.get(), "path": entry_path.get(), "note": entry_note.get()})
        save_config(current_config); refresh_ui_tabs()

current_config = load_config()
root = tk.Tk(); root.title("QuickClip Pro"); root.geometry("380x650")
notebook = ttk.Notebook(root); notebook.pack(expand=True, fill="both")
tab_frames = {}; mgmt_tab = ttk.Frame(notebook); notebook.add(mgmt_tab, text="Manage")

# Creator
lbl_f = ttk.LabelFrame(mgmt_tab, text=" Add Shortcut "); lbl_f.pack(fill="x", padx=10, pady=5)
ttk.Label(lbl_f, text="Name:").pack(); entry_btn = ttk.Entry(lbl_f); entry_btn.pack(fill="x")
ttk.Label(lbl_f, text="Path:").pack(); entry_path = ttk.Entry(lbl_f); entry_path.pack(fill="x")
ttk.Label(lbl_f, text="Note:").pack(); entry_note = ttk.Entry(lbl_f); entry_note.pack(fill="x")
combo_target_tab = ttk.Combobox(lbl_f, state="readonly"); combo_target_tab.pack(fill="x")
ttk.Button(lbl_f, text="Add Shortcut", command=add_new).pack(pady=5)

# Deleter
lbl_d = ttk.LabelFrame(mgmt_tab, text=" Delete Items "); lbl_d.pack(fill="x", padx=10, pady=5)
combo_del_tab = ttk.Combobox(lbl_d, state="readonly"); combo_del_tab.pack(fill="x")
ttk.Button(lbl_d, text="Delete Tab", command=lambda: [current_config["tabs"].pop(combo_del_tab.get()), save_config(current_config), refresh_ui_tabs()]).pack()
combo_del_shortcut_tab = ttk.Combobox(lbl_d, state="readonly"); combo_del_shortcut_tab.pack(fill="x")
combo_del_shortcut_tab.bind("<<ComboboxSelected>>", update_shortcuts_list)
combo_del_shortcut_name = ttk.Combobox(lbl_d, state="readonly"); combo_del_shortcut_name.pack(fill="x")
ttk.Button(lbl_d, text="Delete Shortcut", command=lambda: [current_config["tabs"][combo_del_shortcut_tab.get()].remove(next(s for s in current_config["tabs"][combo_del_shortcut_tab.get()] if s['name'] == combo_del_shortcut_name.get())), save_config(current_config), refresh_ui_tabs()]).pack()

status_label = ttk.Label(root, text="Ready"); status_label.pack(side="bottom")
refresh_ui_tabs(); root.mainloop()