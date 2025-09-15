#!/usr/bin/env python3
from tkinter import *
from tkinter import filedialog, messagebox, font
import os
import sys

# --- Window setup ---
root = Tk()
root.geometry("900x600")
root.title("Untitled - Mini Notepad")

# try to set icon (works on Windows if an .ico is present)
try:
    ic = os.path.join(os.path.dirname(__file__), "notepad_icon.ico")
    if os.path.exists(ic):
        root.iconbitmap(ic)
except Exception:
    pass

# --- State ---
file_path = None
default_family = "Consolas" if sys.platform.startswith("win") else "Arial"
default_size = 14
text_font = font.Font(family=default_family, size=default_size)

# --- Main text widget + scrollbar ---
text_area = Text(root, wrap="word", undo=True, font=text_font)
scrollbar = Scrollbar(root, command=text_area.yview)
text_area.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side=RIGHT, fill=Y)
text_area.pack(expand=True, fill=BOTH)

# ensure modified flag is reset at start
text_area.edit_modified(False)

# --- Helpers ---
def set_title():
    if file_path:
        root.title(f"{os.path.basename(file_path)} - Mini Notepad")
    else:
        root.title("Untitled - Mini Notepad")

def prompt_save_if_modified():
    """Return True to continue operator, False to cancel (user pressed Cancel)."""
    if text_area.edit_modified():
        ans = messagebox.askyesnocancel("Save", "Do you want to save changes?")
        if ans is True:      # Yes -> try to save
            ok = save_file()
            return ok        # True if saved, False if user cancelled save dialog
        elif ans is None:    # Cancel
            return False
        else:                # No -> proceed without saving
            return True
    return True

# --- File operations ---
def new_file(event=None):
    global file_path
    if not prompt_save_if_modified():
        return
    file_path = None
    text_area.delete("1.0", END)
    text_area.edit_modified(False)
    set_title()

def open_file(event=None):
    global file_path
    if not prompt_save_if_modified():
        return
    path = filedialog.askopenfilename(defaultextension=".txt",
                                      filetypes=[("Text Files","*.txt"), ("All Files","*.*")])
    if path:
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            messagebox.showerror("Open file", f"Could not open file:\n{e}")
            return
        file_path = path
        text_area.delete("1.0", END)
        text_area.insert("1.0", content)
        text_area.edit_modified(False)
        set_title()

def save_file(event=None):
    global file_path
    if not file_path:
        return save_as()
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(text_area.get("1.0", END))
    except Exception as e:
        messagebox.showerror("Save file", f"Could not save file:\n{e}")
        return False
    text_area.edit_modified(False)
    set_title()
    return True

def save_as(event=None):
    global file_path
    path = filedialog.asksaveasfilename(defaultextension=".txt",
                                        filetypes=[("Text Files","*.txt"), ("All Files","*.*")])
    if not path:
        return False
    file_path = path
    return save_file()

def exit_app(event=None):
    if not prompt_save_if_modified():
        return
    root.destroy()

# --- Edit actions ---
def undo(event=None):
    try:
        text_area.edit_undo()
    except TclError:
        pass

def redo(event=None):
    try:
        text_area.edit_redo()
    except TclError:
        pass

def cut(event=None):
    text_area.event_generate("<<Cut>>")

def copy(event=None):
    text_area.event_generate("<<Copy>>")

def paste(event=None):
    text_area.event_generate("<<Paste>>")

def select_all(event=None):
    text_area.tag_add("sel", "1.0", "end")
    return "break"

# -- View / font --
wrap_var = IntVar(value=1)
def toggle_wrap():
    text_area.config(wrap="word" if wrap_var.get() else "none")

def change_font_size(delta):
    size = text_font["size"] + delta
    if size < 8:
        size = 8
    text_font.configure(size=size)

# --- Menu bar ---
menu_bar = Menu(root)
root.config(menu=menu_bar)

# File menu
file_menu = Menu(menu_bar, tearoff=0)
file_menu.add_command(label="New", accelerator="Ctrl+N", command=new_file)
file_menu.add_command(label="Open...", accelerator="Ctrl+O", command=open_file)
file_menu.add_command(label="Save", accelerator="Ctrl+S", command=save_file)
file_menu.add_command(label="Save As...", accelerator="Ctrl+Shift+S", command=save_as)
file_menu.add_separator()
file_menu.add_command(label="Exit", accelerator="Ctrl+Q", command=exit_app)
menu_bar.add_cascade(label="File", menu=file_menu)

# Edit menu
edit_menu = Menu(menu_bar, tearoff=0)
edit_menu.add_command(label="Undo", accelerator="Ctrl+Z", command=undo)
edit_menu.add_command(label="Redo", accelerator="Ctrl+Y", command=redo)
edit_menu.add_separator()
edit_menu.add_command(label="Cut", accelerator="Ctrl+X", command=cut)
edit_menu.add_command(label="Copy", accelerator="Ctrl+C", command=copy)
edit_menu.add_command(label="Paste", accelerator="Ctrl+V", command=paste)
edit_menu.add_separator()
edit_menu.add_command(label="Select All", accelerator="Ctrl+A", command=select_all)
menu_bar.add_cascade(label="Edit", menu=edit_menu)

# View menu
view_menu = Menu(menu_bar, tearoff=0)
view_menu.add_checkbutton(label="Word Wrap", variable=wrap_var, command=toggle_wrap)
view_menu.add_command(label="Increase Font", accelerator="Ctrl++", command=lambda: change_font_size(2))
view_menu.add_command(label="Decrease Font", accelerator="Ctrl+-", command=lambda: change_font_size(-2))
menu_bar.add_cascade(label="View", menu=view_menu)

# Help
def about():
    messagebox.showinfo("About", "Mini Notepad\nBuilt with Python + Tkinter")
help_menu = Menu(menu_bar, tearoff=0)
help_menu.add_command(label="About", command=about)
menu_bar.add_cascade(label="Help", menu=help_menu)

# --- Keyboard shortcuts ---
root.bind("<Control-n>", new_file)
root.bind("<Control-o>", open_file)
root.bind("<Control-s>", save_file)
root.bind("<Control-S>", save_as)    # sometimes Shift+S
root.bind("<Control-q>", exit_app)
root.bind("<Control-z>", undo)
root.bind("<Control-y>", redo)
root.bind("<Control-a>", select_all)
root.bind("<Control-plus>", lambda e: change_font_size(2))
root.bind("<Control-minus>", lambda e: change_font_size(-2))

set_title()
root.mainloop()
