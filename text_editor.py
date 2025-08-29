import tkinter as tk
from tkinter import filedialog, messagebox
import tkinter.font as tkfont
import keyword
import re


class TextEditor:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Simple Text Editor")
        self.root.geometry("900x600")

        # State
        self.current_file = None
        self.wrap_enabled = True
        self.base_font_size = 12
        self.font = tkfont.Font(family="Consolas", size=self.base_font_size)
        self._create_widgets()
        self._create_menus()
        self._bind_shortcuts()

        # Track modifications
        self.text.edit_modified(False)
        self.text.bind("<<Modified>>", self._on_modified)
        self.text.bind("<KeyRelease>", self._update_status_bar)
        self.text.bind("<ButtonRelease>", self._update_status_bar)
        self.root.protocol("WM_DELETE_WINDOW", self.exit_editor)

    #------ SYNTAX HIGHLIGHTING --------
    def highlight_syntax(self, event=None):
        # Clear old tags
        self.text.tag_remove("keyword", "1.0", "end")
        self.text.tag_remove("string", "1.0", "end")
        self.text.tag_remove("comment", "1.0", "end")

        content = self.text.get("1.0", "end-1c")

        # Highlight keywords
        for kw in keyword.kwlist:
            for match in re.finditer(rf"\b{kw}\b", content):
                start = f"1.0+{match.start()}c"
                end = f"1.0+{match.end()}c"
                self.text.tag_add("keyword", start, end)

        # Highlight strings
        for match in re.finditer(r"(\".*?\"|\'.*?\')", content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text.tag_add("string", start, end)

        # Highlight comments
        for match in re.finditer(r"#.*", content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text.tag_add("comment", start, end)

        # Styles
        self.text.tag_configure("keyword", foreground="blue")
        self.text.tag_configure("string", foreground="green")
        self.text.tag_configure("comment", foreground="gray")

    # -------- WORD COUNT -------
    def word_count(self):
        content = self.text.get("1.0", "end-1c")
        words = len(content.split())
        chars = len(content)
        messagebox.showinfo("Word Count", f"Words: {words}\nCharacters: {chars}")

    # ---------- UI ----------
    def _create_widgets(self):
        # Text area + scrollbars
        self.text = tk.Text(self.root, undo=True, wrap="word", font=self.font)
        self.v_scroll = tk.Scrollbar(self.root, command=self.text.yview)
        self.text.configure(yscrollcommand=self.v_scroll.set)

        self.text.pack(side="left", fill="both", expand=True)
        self.v_scroll.pack(side="right", fill="y")

        # Status bar
        self.status = tk.Label(self.root, text="Ln 1, Col 1 | 0 words", anchor="w")
        self.status.pack(side="bottom", fill="x")
        
        # Bind syntax highlighting
        self.text.bind("<KeyRelease>", self.highlight_syntax)

    def _create_menus(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="New", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Open…", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="Save", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label="Save As…", accelerator="Ctrl+Shift+S", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.exit_editor)
        menubar.add_cascade(label="File", menu=file_menu)

        # Edit
        edit_menu = tk.Menu(menubar, tearoff=False)
        edit_menu.add_command(label="Undo", accelerator="Ctrl+Z", command=lambda: self.text.event_generate("<<Undo>>"))
        edit_menu.add_command(label="Redo", accelerator="Ctrl+Y", command=lambda: self.text.event_generate("<<Redo>>"))
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", accelerator="Ctrl+X", command=lambda: self.text.event_generate("<<Cut>>"))
        edit_menu.add_command(label="Copy", accelerator="Ctrl+C", command=lambda: self.text.event_generate("<<Copy>>"))
        edit_menu.add_command(label="Paste", accelerator="Ctrl+V", command=lambda: self.text.event_generate("<<Paste>>"))
        edit_menu.add_command(label="Select All", accelerator="Ctrl+A", command=lambda: self.text.event_generate("<<SelectAll>>"))
        edit_menu.add_separator()
        edit_menu.add_command(label="Find…", accelerator="Ctrl+F", command=self.find_text)
        edit_menu.add_command(label="Replace…", accelerator="Ctrl+H", command=self.replace_text)
        menubar.add_cascade(label="Edit", menu=edit_menu)

        # View
        self.view_menu = tk.Menu(menubar, tearoff=False)
        self.view_menu.add_checkbutton(label="Word Wrap", command=self.toggle_wrap, onvalue=True, offvalue=False, variable=tk.BooleanVar(value=True))
        self.view_menu.add_separator()
        self.view_menu.add_command(label="Zoom In", accelerator="Ctrl++", command=self.zoom_in)
        self.view_menu.add_command(label="Zoom Out", accelerator="Ctrl+-", command=self.zoom_out)
        self.view_menu.add_command(label="Reset Zoom", accelerator="Ctrl+0", command=self.zoom_reset)
        menubar.add_cascade(label="View", menu=self.view_menu)

        # Help
        help_menu = tk.Menu(menubar, tearoff=False)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        
        # Tools
        tools_menu = tk.Menu(menubar, tearoff=False)
        tools_menu.add_command(label="Word Count", command=self.word_count)
        menubar.add_cascade(label="Tools", menu=tools_menu)

    def _bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-S>", lambda e: self.save_as_file())  # Shift+Ctrl+S

        self.root.bind("<Control-f>", lambda e: self.find_text())
        self.root.bind("<Control-h>", lambda e: self.replace_text())
        self.root.bind("<Control-a>", lambda e: self.text.event_generate("<<SelectAll>>"))

        # Zoom
        self.root.bind("<Control-plus>", lambda e: self.zoom_in())
        self.root.bind("<Control-minus>", lambda e: self.zoom_out())
        self.root.bind("<Control-0>", lambda e: self.zoom_reset())

    # ---------- File ops ----------
    def new_file(self):
        if not self._maybe_save():
            return
        self.text.delete("1.0", "end")
        self.current_file = None
        self._set_title()
        self.text.edit_modified(False)
        self._update_status_bar()

    def open_file(self):
        if not self._maybe_save():
            return
        path = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("Python files", "*.py"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.text.delete("1.0", "end")
            self.text.insert("1.0", content)
            self.current_file = path
            self._set_title()
            self.text.edit_modified(False)
            self._update_status_bar()
            self.highlight_syntax()  # highlight immediately on open
        except Exception as e:
            messagebox.showerror("Open Error", f"Could not open file:\n{e}")

    def save_file(self):
        if self.current_file is None:
            return self.save_as_file()
        try:
            content = self.text.get("1.0", "end-1c")
            with open(self.current_file, "w", encoding="utf-8") as f:
                f.write(content)
            self.text.edit_modified(False)
            self._set_title()
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save file:\n{e}")

    def save_as_file(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("Python files", "*.py"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            content = self.text.get("1.0", "end-1c")
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self.current_file = path
            self.text.edit_modified(False)
            self._set_title()
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save file:\n{e}")

    def exit_editor(self):
        if not self._maybe_save():
            return
        self.root.destroy()

    def _maybe_save(self) -> bool:
        if self.text.edit_modified():
            choice = messagebox.askyesnocancel("Unsaved changes", "Save changes before continuing?")
            if choice is None:
                return False  # cancel
            if choice:
                self.save_file()
        return True

    def _set_title(self):
        name = self.current_file if self.current_file else "Untitled"
        self.root.title(f"{name} - Simple Text Editor")

    # ---------- Edit ops ----------
    def find_text(self):
        FindDialog(self, replace=False)

    def replace_text(self):
        FindDialog(self, replace=True)

    # ---------- View ops ----------
    def toggle_wrap(self):
        self.wrap_enabled = not self.wrap_enabled
        self.text.config(wrap="word" if self.wrap_enabled else "none")

    def zoom_in(self):
        self.base_font_size += 1
        self.font.configure(size=self.base_font_size)

    def zoom_out(self):
        if self.base_font_size > 6:
            self.base_font_size -= 1
            self.font.configure(size=self.base_font_size)

    def zoom_reset(self):
        self.base_font_size = 12
        self.font.configure(size=self.base_font_size)

    # ---------- Status ----------
    def _on_modified(self, event=None):
        self._update_status_bar()

    def _update_status_bar(self, event=None):
        try:
            index = self.text.index("insert")
            line, col = map(int, index.split("."))
        except Exception:
            line, col = 1, 0
        content = self.text.get("1.0", "end-1c")
        words = len(content.split())
        self.status.config(text=f"Ln {line}, Col {col+1} | {words} words")

    def show_about(self):
        messagebox.showinfo("About", "Simple Text Editor\nBuilt with Tkinter (Python standard library).")


# ---------- Find/Replace Dialog ----------
class FindDialog(tk.Toplevel):
    def __init__(self, editor: TextEditor, replace: bool = False):
        super().__init__(editor.root)
        self.editor = editor
        self.replace_mode = replace
        self.title("Replace" if replace else "Find")
        self.resizable(False, False)
        self.transient(editor.root)
        self.grab_set()

        # UI
        tk.Label(self, text="Find:").grid(row=0, column=0, padx=8, pady=6, sticky="e")
        self.find_entry = tk.Entry(self, width=32)
        self.find_entry.grid(row=0, column=1, padx=8, pady=6)
        self.case_var = tk.BooleanVar(value=False)
        tk.Checkbutton(self, text="Case sensitive", variable=self.case_var).grid(row=0, column=2, padx=8, pady=6)

        if replace:
            tk.Label(self, text="Replace:").grid(row=1, column=0, padx=8, pady=6, sticky="e")
            self.replace_entry = tk.Entry(self, width=32)
            self.replace_entry.grid(row=1, column=1, padx=8, pady=6)

        btn_frame = tk.Frame(self)
        btn_frame.grid(row=2 if replace else 1, column=0, columnspan=3, pady=8)
        tk.Button(btn_frame, text="Find Next", command=self.find_next).pack(side="left", padx=4)
        if replace:
            tk.Button(btn_frame, text="Replace", command=self.replace_one).pack(side="left", padx=4)
            tk.Button(btn_frame, text="Replace All", command=self.replace_all).pack(side="left", padx=4)
        tk.Button(btn_frame, text="Close", command=self.destroy).pack(side="left", padx=4)

        self.find_entry.focus_set()

    def _search(self, pattern, start="insert"):
        if not pattern:
            return None
        nocase = not self.case_var.get()
        idx = self.editor.text.search(pattern, start, stopindex="end", nocase=nocase)
        return idx

    def find_next(self):
        pattern = self.find_entry.get()
        start = self.editor.text.index("insert + 1c")
        idx = self._search(pattern, start=start)
        if idx:
            end = f"{idx}+{len(pattern)}c"
            self.editor.text.tag_remove("sel", "1.0", "end")
            self.editor.text.tag_add("sel", idx, end)
            self.editor.text.mark_set("insert", end)
            self.editor.text.see("insert")
        else:
            messagebox.showinfo("Find", "No further matches.")

    def replace_one(self):
        if not self.replace_mode:
            return
        sel = self.editor.text.tag_ranges("sel")
        if sel:
            self.editor.text.delete(sel[0], sel[1])
            self.editor.text.insert(sel[0], self.replace_entry.get())
        else:
            self.find_next()
            sel = self.editor.text.tag_ranges("sel")
            if sel:
                self.editor.text.delete(sel[0], sel[1])
                self.editor.text.insert(sel[0], self.replace_entry.get())

    def replace_all(self):
        if not self.replace_mode:
            return
        pattern = self.find_entry.get()
        repl = self.replace_entry.get()
        if not pattern:
            return
        count = 0
        start = "1.0"
        nocase = not self.case_var.get()
        while True:
            idx = self.editor.text.search(pattern, start, stopindex="end", nocase=nocase)
            if not idx:
                break
            end = f"{idx}+{len(pattern)}c"
            self.editor.text.delete(idx, end)
            self.editor.text.insert(idx, repl)
            start = f"{idx}+{len(repl)}c"
            count += 1
        messagebox.showinfo("Replace All", f"Replaced {count} occurrence(s).")


if __name__ == "__main__":
    root = tk.Tk()
    app = TextEditor(root)
    root.mainloop()
