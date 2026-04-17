#шаблон проектирования адаптер
import sys
from typing import List, Tuple

import curses


from framework import BaseAdapter

class CursesAdapter(BaseAdapter):
    def __init__(self):#основное окно
        self.stdscr = None
        self.colors_initialized = False
        self.screen_height = 24
        self.screen_width = 80

    def init(self):
        try:
            self.stdscr = curses.initscr()
            curses.noecho()
            curses.cbreak()
            self.stdscr.keypad(True)
            curses.curs_set(0)   # аппаратный курсор выключен

            try:
                curses.start_color()
                curses.use_default_colors()
                curses.init_pair(1, curses.COLOR_RED, -1)
                curses.init_pair(2, curses.COLOR_GREEN, -1)
                curses.init_pair(3, curses.COLOR_YELLOW, -1)
                curses.init_pair(4, curses.COLOR_BLUE, -1)
                curses.init_pair(5, curses.COLOR_CYAN, -1)
                # ← ОРАНЖЕВЫЙ КУРСОР
                curses.init_pair(6, curses.COLOR_YELLOW, curses.COLOR_BLACK)
                self.colors_initialized = True
            except:
                pass

            self.screen_height, self.screen_width = self.stdscr.getmaxyx()
        except Exception as e:
            print(f"curses init failed: {e}")

    def cleanup(self):  #Восстанавливает терминал в исходное состояние
        if self.stdscr:
            try:
                curses.curs_set(1)
                self.stdscr.keypad(False)
                curses.echo()
                curses.nocbreak()
                curses.endwin()
            except:
                pass

    def get_dimensions(self) -> Tuple[int, int]:    #получаем текущий размер окна
        if self.stdscr:
            try:
                return self.stdscr.getmaxyx()
            except:
                pass
        return self.screen_height, self.screen_width

    def draw_text(self, lines: List[str], cursor_pos: Tuple[int, int],
                  offset_row: int = 0, line_numbers: List[str] = None,
                  syntax_highlighting: bool = False):
        if not self.stdscr:
            return

        max_y, max_x = self.get_dimensions()
        line_numbers = line_numbers or [""] * len(lines)
        self.stdscr.erase()

        for i in range(max_y - 1):
            row_idx = offset_row + i
            if row_idx >= len(lines):
                break

            prefix = line_numbers[row_idx]
            text = lines[row_idx]
            full_line = (prefix + text)[:max_x]

            # Отрисовываем обычный текст
            try:
                self.stdscr.addstr(i, 0, full_line)
            except:
                pass

        sy, sx = cursor_pos
        if 0 <= sy < max_y - 1 and 0 <= sx < max_x:
            try:
                ch = self.stdscr.inch(sy, sx) & 0xff
                if ch == 0 or ch == 32:
                    ch = ord('_')

                # Ярко-оранжевый + жирный + подчёркивание
                attr = curses.color_pair(6) | curses.A_BOLD | curses.A_UNDERLINE
                self.stdscr.addch(sy, sx, ch, attr)
            except:
                pass

        self.stdscr.refresh()

        # Курсор и обновление
        sy, sx = cursor_pos
        if 0 <= sy < max_y - 1 and 0 <= sx < max_x:
            try:
                self.stdscr.move(sy, sx)
                curses.curs_set(1)  # ← переустанавливаем видимость каждый раз
            except:
                pass
        self.stdscr.refresh()

    def draw_status(self, status: str, mode: str = "NORMAL"): #Рисует строку состояния внизу экрана
        if not self.stdscr:
            return
        max_y, max_x = self.get_dimensions()
        try:
            color = curses.A_REVERSE
            if mode == "INSERT":
                color = curses.color_pair(2) | curses.A_REVERSE if self.colors_initialized else curses.A_REVERSE
            elif mode in ("CMD", "SEARCH"):
                color = curses.color_pair(3) | curses.A_REVERSE if self.colors_initialized else curses.A_REVERSE

            self.stdscr.addstr(max_y - 1, 0, status[:max_x-1].ljust(max_x-1), color)
        except:
            pass

    def get_key(self): #обрабатывает нажатия клавиш, преобразует спец. клавиши (стрелки, ESC и т.д.)
        if not self.stdscr:
            return '\x1b'
        try:
            ch = self.stdscr.getch()
            if ch == -1:
                return '\x1b'

            if ch == 27:  # ESC
                self.stdscr.nodelay(True)
                n = self.stdscr.getch()
                self.stdscr.nodelay(False)
                if n == -1:
                    return '\x1b'
                # стрелки и PgUp/PgDn
                if n == 91:
                    n2 = self.stdscr.getch()
                    if n2 == 65: return curses.KEY_UP
                    if n2 == 66: return curses.KEY_DOWN
                    if n2 == 68: return curses.KEY_LEFT
                    if n2 == 67: return curses.KEY_RIGHT
                    if n2 == 53: self.stdscr.getch(); return curses.KEY_PPAGE
                    if n2 == 54: self.stdscr.getch(); return curses.KEY_NPAGE
                return '\x1b'

            if ch in (10, 13): return '\n'
            if ch in (127, 8): return '\b'
            if ch == 9: return '\t'
            if 32 <= ch <= 126: return chr(ch)
            return ch
        except:
            return '\x1b'

    def show_message(self, message: str, timeout: int = 2): # показывает временное сообщение, например после сохранения
        if self.stdscr:
            max_y, max_x = self.get_dimensions()
            try:
                self.stdscr.addstr(max_y - 2, 0, message[:max_x-1].center(max_x-1), curses.A_BOLD)
                self.stdscr.clrtoeol()
                self.stdscr.refresh()
            except:
                pass