from typing import List, Optional
from mystring import MyString
from framework import BaseModel

class Model(BaseModel):
    def __init__(self):
        self.lines: List[MyString] = [MyString("")]
        self.filename: Optional[str] = None
        self.cursor_row = 0
        self.cursor_col = 0
        self.clipboard: List[MyString] = []
        self.undo_stack = []
        self.redo_stack = []
        self.show_line_numbers = False
        self.syntax_highlighting = False

    def save_state(self, action: str):
        state = (action, self.cursor_row, self.cursor_col,
                 [MyString(line) for line in self.lines])
        self.undo_stack.append(state)
        self.redo_stack.clear()
        if len(self.undo_stack) > 100:
            self.undo_stack.pop(0)

    def load(self, filename: str):
        self.save_state("load")
        self.filename = filename
        try:
            with open(filename, 'rb') as f:
                data = f.read()
            raw_lines = data.split(b'\n')
            self.lines = [MyString(r.decode('latin-1', errors='replace')) for r in raw_lines]
            if not self.lines:
                self.lines = [MyString("")]
        except FileNotFoundError:
            self.lines = [MyString("")]
        self.cursor_row = 0
        self.cursor_col = 0

    def save(self, filename: Optional[str] = None):
        fname = filename or self.filename
        if not fname:
            raise ValueError('Filename not set')
        with open(fname, 'wb') as f:
            for i, line in enumerate(self.lines):
                f.write(line.c_str().encode('latin-1', errors='replace'))
                if i != len(self.lines) - 1:
                    f.write(b'\n')
        self.filename = fname

    def is_modified(self) -> bool:
        return len(self.undo_stack) > 1

    def insert_char(self, ch: bytes):
        self.save_state("insert")
        line = self.lines[self.cursor_row]
        line.insert(self.cursor_col, ch.decode('latin-1', errors='replace'))
        self.cursor_col += len(ch)

    # Методы специально для тестов
    def search_forward(self, pattern: str) -> bool:
        for r in range(self.cursor_row, len(self.lines)):
            line_str = str(self.lines[r])
            start_pos = self.cursor_col if r == self.cursor_row else 0
            pos = line_str.find(pattern, start_pos)
            if pos != -1:
                self.cursor_row = r
                self.cursor_col = pos
                return True
        return False

    def search_backward(self, pattern: str) -> bool:
        for r in range(self.cursor_row, -1, -1):
            line_str = str(self.lines[r])
            end_pos = self.cursor_col if r == self.cursor_row else None
            pos = line_str.rfind(pattern, 0, end_pos)
            if pos != -1:
                self.cursor_row = r
                self.cursor_col = pos
                return True
        return False

    def delete_char(self, forward: bool = True):
        self.save_state("delete")
        line = self.lines[self.cursor_row]
        if forward:
            if self.cursor_col < len(line):
                line.erase(self.cursor_col, 1)
        else:
            if self.cursor_col > 0:
                line.erase(self.cursor_col - 1, 1)
                self.cursor_col -= 1
            elif self.cursor_row > 0:
                prev = self.lines[self.cursor_row - 1]
                current = self.lines[self.cursor_row]
                prev.insert(len(prev), current.c_str())
                del self.lines[self.cursor_row]
                self.cursor_row -= 1
                self.cursor_col = len(prev)

    def newline(self):
        self.save_state("newline")
        line = self.lines[self.cursor_row]
        left = line.substr(0, self.cursor_col)
        right = line.substr(self.cursor_col, len(line) - self.cursor_col)
        self.lines[self.cursor_row] = left
        self.lines.insert(self.cursor_row + 1, right)
        self.cursor_row += 1
        self.cursor_col = 0

    # Навигация (полная реализация)
    def move_up(self):
        if self.cursor_row > 0:
            self.cursor_row -= 1
            self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_row]))

    def move_down(self):
        if self.cursor_row < len(self.lines) - 1:
            self.cursor_row += 1
            self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_row]))

    def move_left(self):
        if self.cursor_col > 0:
            self.cursor_col -= 1
        elif self.cursor_row > 0:
            self.cursor_row -= 1
            self.cursor_col = len(self.lines[self.cursor_row])

    def move_right(self):
        if self.cursor_col < len(self.lines[self.cursor_row]):
            self.cursor_col += 1
        elif self.cursor_row < len(self.lines) - 1:
            self.cursor_row += 1
            self.cursor_col = 0

    def move_to_line_start(self):
        self.cursor_col = 0

    def move_to_line_end(self):
        self.cursor_col = len(self.lines[self.cursor_row])

    def move_to_file_start(self):
        self.cursor_row = 0
        self.cursor_col = 0

    def move_to_file_end(self):
        self.cursor_row = len(self.lines) - 1
        self.cursor_col = len(self.lines[self.cursor_row])

    def move_to_line(self, line_num: int):
        if 1 <= line_num <= len(self.lines):
            self.cursor_row = line_num - 1
            self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_row]))

    def move_word_forward(self):
        line_str = str(self.lines[self.cursor_row])
        pos = self.cursor_col
        while pos < len(line_str) and line_str[pos].isspace():
            pos += 1
        while pos < len(line_str) and not line_str[pos].isspace():
            pos += 1
        while pos < len(line_str) and line_str[pos].isspace():
            pos += 1
        self.cursor_col = min(pos, len(line_str))

    def move_word_backward(self):
        line_str = str(self.lines[self.cursor_row])
        pos = self.cursor_col - 1
        while pos >= 0 and line_str[pos].isspace():
            pos -= 1
        while pos >= 0 and not line_str[pos].isspace():
            pos -= 1
        self.cursor_col = max(pos + 1, 0)

    # Остальные методы редактирования (полные)
    def delete_line(self):
        if len(self.lines) > 1:
            self.save_state("delete_line")
            self.clipboard = [MyString(self.lines[self.cursor_row])]
            del self.lines[self.cursor_row]
            if self.cursor_row >= len(self.lines):
                self.cursor_row = len(self.lines) - 1
            self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_row]))

    def yank_line(self):
        self.clipboard = [MyString(self.lines[self.cursor_row])]

    def yank_word(self):
        line = self.lines[self.cursor_row]
        start = self.cursor_col
        end = start
        line_str = str(line)
        while end < len(line_str) and not line_str[end].isspace():
            end += 1
        self.clipboard = [line.substr(start, end - start)]

    def paste(self, after: bool = True):
        if not self.clipboard:
            return
        self.save_state("paste")
        if after:
            self.cursor_col += 1
        for clip in self.clipboard:
            self.lines[self.cursor_row].insert(self.cursor_col, clip)
            self.cursor_col += len(clip)

    def delete_word(self):
        self.save_state("delete_word")
        line = self.lines[self.cursor_row]
        start = self.cursor_col
        end = start
        line_str = str(line)
        while end < len(line_str) and not line_str[end].isspace():
            end += 1
        if end < len(line_str) and line_str[end].isspace():
            end += 1
        clip = line.substr(start, end - start)
        line.erase(start, end - start)
        self.clipboard = [clip]

    def clear_line(self):
        self.save_state("clear_line")
        self.lines[self.cursor_row] = MyString("")
        self.cursor_col = 0

    def replace_char(self, ch: bytes):
        self.save_state("replace_char")
        line = self.lines[self.cursor_row]
        if self.cursor_col < len(line):
            line.erase(self.cursor_col, 1)
            line.insert(self.cursor_col, ch.decode('latin-1', errors='replace'))

    def search(self, pattern: str, forward: bool = True) -> bool:
        if not pattern:
            return False

        line_strs = [str(line) for line in self.lines]

        if forward:
            # поиск вперёд (/)
            start_row = self.cursor_row
            start_col = self.cursor_col + 1
            for row in range(start_row, len(self.lines)):
                col_start = start_col if row == start_row else 0
                col = line_strs[row].find(pattern, col_start)
                if col != -1:
                    self.cursor_row = row
                    self.cursor_col = col
                    return True
        else:
            # поиск назад (?)
            start_row = self.cursor_row
            start_col = self.cursor_col
            for row in range(start_row, -1, -1):
                col_end = start_col if row == start_row else None
                col = line_strs[row].rfind(pattern, 0, col_end)
                if col != -1:
                    self.cursor_row = row
                    self.cursor_col = col
                    return True
        return False


    def move_page_up(self, height):
        self.cursor_row = max(0, self.cursor_row - height)
        self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_row]))

    def move_page_down(self, height):
        self.cursor_row = min(len(self.lines) - 1, self.cursor_row + height)
        self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_row]))