"""Reversible edits with undo, redo and line-range changes."""

from dataclasses import dataclass

@dataclass(frozen=True)
class Revision:
    before: tuple
    after: tuple
    line: int

class History:
    def __init__(self, text):
        self.lines = text.splitlines()
        self.undo_stack, self.redo_stack = [], []
    def apply(self, edit):
        operation, index = edit["operation"], edit["line"] - 1
        before = tuple(self.lines)
        if operation == "insert" and 0 <= index <= len(self.lines):
            self.lines.insert(index, edit["text"])
        elif operation == "replace" and 0 <= index < len(self.lines):
            self.lines[index] = edit["text"]
        elif operation == "delete" and 0 <= index < len(self.lines):
            self.lines.pop(index)
        else:
            raise ValueError("Invalid edit")
        self.undo_stack.append(Revision(before, tuple(self.lines), index))
        self.redo_stack.clear()
    def undo(self):
        if self.undo_stack:
            edit = self.undo_stack.pop()
            self.lines = list(edit.before)
            self.redo_stack.append(edit)
    def redo(self):
        if self.redo_stack:
            edit = self.redo_stack.pop()
            self.lines = list(edit.after)
            self.undo_stack.append(edit)

def analyze(data):
    history = History(data["text"])
    for edit in data["edits"]:
        history.apply(edit)
    final = list(history.lines)
    count = len(history.undo_stack)
    for _ in range(count):
        history.undo()
    original = history.lines == data["text"].splitlines()
    for _ in range(count):
        history.redo()
    return {"revisions": count, "undo_verified": original, "redo_verified": history.lines == final, "text": "\n".join(final)}
