#ОБРАБОТКА ВВОДА
from model import Model
from view import View
from adapter_curses import CursesAdapter
from mystring import MyString
from typing import Optional
import sys
try:
    if sys.platform == "win32":
        import curses
    else:
        import curses
except ImportError:
    curses = None

from framework import BaseController

class Controller(BaseController):
    def __init__(self):
        #self.model = model
        #self.view = view
        #self.adapter = adapter
        self.mode = 'NORMAL'
        self.cmd_buffer = ''
        self.search_buffer = ''
        self.search_direction = 'forward'
        self.last_search = ''
        self.running = True
        self.pending_g = False
        self.last_search_pattern = ""
        self.last_search_forward = True  # True = /, False = ?
        self.help_text = """
        
VIM-LIKE EDITOR HELP
Basic Navigation:
  h, j, k, l    - Left, Down, Up, Right
  ^, 0          - Start of line
  $             - End of line
  w, b          - Next word, Previous word
  gg, G         - Start of file, End of file
  N G           - Go to line N

Editing:
  i, I, A, S    - Insert modes
  x, dw, dd     - Delete char, word, line
  yy, yw        - Yank line, word
  p, P          - Paste after, before
  u, U          - Undo, Redo line
  r             - Replace char

Search:
  /pattern      - Search forward
  ?pattern      - Search backward
  n, N          - Repeat search

Commands (:):
  w, w file     - Save, Save as
  q, q!         - Quit, Force quit
  wq, wq!       - Save and quit
  e!            - Reload file
  set num       - Toggle line numbers
  sy            - Toggle syntax highlight
  h             - This help

Press any key to continue...
"""
    #Бесконечно рисует интерфейс и обрабатывает клавиши, пока пользователь не выйдет
    def run(self):
        self.adapter.init()
        try:
            while self.running:
                self.view.set_mode(self.mode)
                self.view.render(self.model)
                self._process_input()
        finally:
            self.adapter.cleanup()

    #cмотрит в каком режиме находится редактор и отправляет нажатую клавишу в нужный обработчик
    def _process_input(self):
        try:
            k = self.adapter.get_key()
            if k is None:
                return

            if self.mode == 'NORMAL':
                self._handle_normal(k)
            elif self.mode == 'INSERT':
                self._handle_insert(k)
            elif self.mode == 'REPLACE':
                self._handle_replace(k)
            elif self.mode == 'CMD':
                self._handle_cmd(k)
            elif self.mode == 'SEARCH':
                self._handle_search(k)
            elif self.mode == 'HELP':
                self._handle_help(k)

        except Exception as e:
            self.view.show_message(f"Error: {str(e)}")

    def _handle_normal(self, k):    #Обрабатывает команды в нормальном режиме
        if isinstance(k, str):
            if k == 'i':
                self.mode = 'INSERT'
            elif k == 'I':
                self.model.move_to_line_start()
                self.mode = 'INSERT'
            elif k == 'a':
                self.model.move_right()
                self.mode = 'INSERT'
            elif k == 'A':
                self.model.move_to_line_end()
                self.mode = 'INSERT'
            elif k == 'o':
                self.mode = 'INSERT'

            elif k == 'O':
                self.model.lines.insert(self.model.cursor_row, MyString(""))
                self.mode = 'INSERT'
            elif k == 'S':
                self.model.clear_line()
                self.mode = 'INSERT'
            elif k == ':':
                self.mode = 'CMD'
                self.cmd_buffer = ''
            elif k == '/':
                self.mode = 'SEARCH'
                self.search_buffer = ''
                self.search_direction = 'forward'
                self.view.show_message("/")

            elif k == '?':
                self.mode = 'SEARCH'
                self.search_buffer = ''
                self.search_direction = 'backward'
                self.view.show_message("?")
            elif k == 'r':
                self.mode = 'REPLACE'

            # Навигация
            elif k == 'h':
                self.model.move_left()
            elif k == 'j':
                self.model.move_down()
            elif k == 'k':
                self.model.move_up()
            elif k == 'l':
                self.model.move_right()
            elif k == '0' or k == '^':
                self.model.move_to_line_start()
            elif k == '$':
                self.model.move_to_line_end()
            elif k == 'w':
                self.model.move_word_forward()
            elif k == 'b':
                self.model.move_word_backward()
            elif self.pending_g:  # уже нажали одну g
                if k == 'g':
                    self.model.move_to_file_start()
                    self.pending_g = False
                else:
                    # если не g — отменяем
                    self.pending_g = False
            elif k == 'g':
                self.pending_g = True  # ждём вторую g
            elif k in ('G', 71, 103):
                self._handle_G()

            # Редактирование
            elif k == 'x':
                self.model.delete_char(forward=True)
            elif k == 'X':
                self.model.delete_char(forward=False)
            elif k == 'd':
                self._handle_delete()
            elif k == 'y':
                self._handle_yank()
            elif k == 'p':
                self.model.paste(after=True)
            elif k == 'P':
                self.model.paste(after=False)
            elif k == 'u':
                self.model.undo()
            elif k == 'U':
                self.model.redo()

            elif k == 'n':
                if self.last_search_pattern:
                    self.model.search(self.last_search_pattern, forward=self.last_search_forward)
            elif k == 'N':
                if self.last_search_pattern:
                    self.model.search(self.last_search_pattern, forward=not self.last_search_forward)

            elif k == '\x1b':  # ESC
                pass

        else:  # Special keys
            self._handle_special(k)

    def _handle_G(self):
        line_num_str = ""
        while True:
            k = self.adapter.get_key()
            if k in ('G', 71, 103):
                if line_num_str == "":
                    #просто G — в конец файла
                    self.model.move_to_file_end()
                else:
                    #на конкретную строку
                    try:
                        line = int(line_num_str) - 1
                        if 0 <= line < len(self.model.lines):
                            self.model.cursor_row = line
                            self.model.cursor_col = 0
                    except:
                        pass
                break
            elif isinstance(k, str) and k.isdigit():
                line_num_str += k
            else:
                break

    def _handle_delete(self):
        k2 = self.adapter.get_key()
        if k2 == 'd':
            self.model.delete_line()
        elif k2 == 'w':
            self.model.delete_word()
        elif k2.isdigit():
            #обработка удаления N символов/строк
            count = k2
            while True:
                k3 = self.adapter.get_key()
                if k3 == 'd':
                    for _ in range(int(count)):
                        self.model.delete_line()
                    break
                elif k3 == 'w':
                    for _ in range(int(count)):
                        self.model.delete_word()
                    break
                elif k3.isdigit():
                    count += k3
                else:
                    break

    def _handle_yank(self):
        #копир
        k2 = self.adapter.get_key()
        if k2 == 'y':
            self.model.yank_line()
        elif k2 == 'w':
            self.model.yank_word()

    def _handle_insert(self, k): #Обрабатывает ввод текста
        if k == '\x1b':  # ESC
            self.mode = 'NORMAL'
            return
        elif k == '\n':
            self.model.newline()
        elif k == '\t':
            self.model.insert_char(b'    ')
        elif isinstance(k, str):
            self.model.insert_char(k.encode('latin-1', errors='replace'))

    def _handle_replace(self, k):
        if isinstance(k, str) and len(k) == 1:
            self.model.replace_char(k.encode('latin-1'))
        self.mode = 'NORMAL'

    def _handle_cmd(self, k):
        if k == '\x1b':  # ESC
            self.mode = 'NORMAL'
            self.cmd_buffer = ''
            self.view.show_message("", 0)  # очищаем сообщение
            return
        elif k == '\n':
            self._execute_command(self.cmd_buffer.strip())
            self.cmd_buffer = ''
            self.view.show_message("", 0)
            self.mode = 'NORMAL'
        elif k in ('\b', '\x7f'):  # Backspace
            self.cmd_buffer = self.cmd_buffer[:-1]
        elif isinstance(k, str):
            self.cmd_buffer += k

        # ← САМОЕ ГЛАВНОЕ: показываем то, что вводим
        if self.mode == 'CMD':
            self.view.show_message(":" + self.cmd_buffer + "_", duration=999)

    def _handle_search(self, k):# Обрабатывает поиск
        if k == '\x1b':  # ESC
            self.mode = 'NORMAL'
            self.view.show_message("Search cancelled")
        elif k in ('\n', '\r'):
            if self.search_buffer:
                self.last_search_pattern = self.search_buffer
                self.last_search_forward = (self.search_direction == 'forward')
                found = self.model.search(
                    self.search_buffer,
                    forward=self.last_search_forward
                )
                if found:
                    self.view.show_message(f"Found: {self.search_buffer}")
                else:
                    self.view.show_message(f"Not found: {self.search_buffer}")
            self.mode = 'NORMAL'
        elif k == '\b':  # Backspace
            self.search_buffer = self.search_buffer[:-1]
            self.view.show_message(f"{'/' if self.search_direction == 'forward' else '?'}{self.search_buffer}_")
        else:
            self.search_buffer += str(k)
            self.view.show_message(f"{'/' if self.search_direction == 'forward' else '?'}{self.search_buffer}_")

    def _handle_help(self, k):
        self.mode = 'NORMAL'

    def _handle_special(self, k):
        try:
            if k == curses.KEY_UP:
                self.model.move_up()
            elif k == curses.KEY_DOWN:
                self.model.move_down()
            elif k == curses.KEY_LEFT:
                self.model.move_left()
            elif k == curses.KEY_RIGHT:
                self.model.move_right()

            elif k == curses.KEY_HOME:
                self.model.move_to_line_start()
            elif k == curses.KEY_END:
                self.model.move_to_line_end()

            elif k == curses.KEY_PPAGE:  # Page Up
                self.model.move_to_line_start()
            elif k == curses.KEY_NPAGE:  # Page Down
                self.model.move_to_file_end()
        except Exception:
            pass

    def _execute_command(self, cmd: str):
        try:
            if cmd == 'w':
                if self.model.filename:
                    self.model.save()
                    self.view.show_message(f"Saved {self.model.filename}")
                else:
                    self.view.show_message("No filename - use :w filename")
            elif cmd.startswith('w '):
                filename = cmd[2:].strip()
                self.model.save(filename)
                self.view.show_message(f"Saved as {filename}")
            elif cmd == 'q':
                if self.model.is_modified():  # ← добавь этот метод в Model!
                    self.view.show_message("No write since last change (add ! to override)")
                else:
                    self.running = False
            elif cmd == 'q!':
                self.running = False
            elif cmd == 'x':
                if self.model.filename:
                    self.model.save()
                    self.running = False
                else:
                    self.view.show_message("No filename - use :w filename first")
            elif cmd == 'wq!':
                if self.model.filename:
                    self.model.save()
                self.running = False
            elif cmd == 'e!':
                if self.model.filename:
                    self.model.load(self.model.filename)
                    self.view.show_message(f"Reloaded {self.model.filename}")
            elif cmd.startswith('e '):
                filename = cmd[2:].strip()
                self.model.load(filename)
                self.view.show_message(f"Opened {filename}")
            elif cmd == 'set num':
                self.model.show_line_numbers = not self.model.show_line_numbers
                status = "on" if self.model.show_line_numbers else "off"
                self.view.show_message(f"Line numbers {status}")
            elif cmd == 'sy':
                self.model.syntax_highlighting = not self.model.syntax_highlighting
                status = "on" if self.model.syntax_highlighting else "off"
                self.view.show_message(f"Syntax highlighting {status}")
            elif cmd == 'h':
                self._show_help()
            elif cmd.isdigit():
                line_num = int(cmd)
                self.model.move_to_line(line_num)
                self.view.show_message(f"Jumped to line {line_num}")
            else:
                self.view.show_message(f"Unknown command: {cmd}")

        except Exception as e:
            self.view.show_message(f"Command error: {str(e)}")

    def _show_help(self):
        self.mode = 'HELP'
        self.view.show_message("Press any key to close help", 999)

        max_y, max_x = self.adapter.get_dimensions()
        lines = self.help_text.split('\n')

        for i, line in enumerate(lines[:max_y - 1]):
            try:
                self.adapter.stdscr.addstr(i, 0, line[:max_x - 1])
            except curses.error:
                pass

        self.adapter.stdscr.refresh()

        # Ждем любую клавишу
        self.adapter.get_key()