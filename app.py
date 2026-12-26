from pathlib import Path
import re
import keyword

def find_lines(text, query):
    return [i for i, line in enumerate(text.splitlines(), 1) if query.lower() in line.lower()]

def keyword_spans(text):
    return [(m.start(), m.end()) for m in re.finditer('\\b\\w+\\b', text) if keyword.iskeyword(m.group())]

def run():
    import tkinter as tk
    from tkinter import filedialog, simpledialog, messagebox
    root = tk.Tk()
    root.title('Code Editor')
    root.geometry('800x520')
    editor = tk.Text(root, undo=True, font=('Consolas', 12))
    editor.pack(expand=True, fill='both')
    editor.tag_configure('keyword', foreground='#316dc8')

    def highlight(event=None):
        editor.tag_remove('keyword', '1.0', 'end')
        for a, b in keyword_spans(editor.get('1.0', 'end-1c')):
            editor.tag_add('keyword', f'1.0+{a}c', f'1.0+{b}c')

    def open_file():
        path = filedialog.askopenfilename()
        if path:
            editor.delete('1.0', 'end')
            editor.insert('1.0', Path(path).read_text(encoding='utf-8'))
            highlight()

    def save():
        path = filedialog.asksaveasfilename()
        if path:
            Path(path).write_text(editor.get('1.0', 'end-1c'), encoding='utf-8')

    def search():
        query = simpledialog.askstring('Search', 'Text')
        if query:
            messagebox.showinfo('Matches', str(find_lines(editor.get('1.0', 'end'), query)))
    menu = tk.Menu(root)
    menu.add_command(label='Open', command=open_file)
    menu.add_command(label='Save As', command=save)
    menu.add_command(label='Search', command=search)
    root.config(menu=menu)
    editor.bind('<KeyRelease>', highlight)
    root.mainloop()
if __name__ == '__main__':
    run()
