from typing import List
from adapter_curses import CursesAdapter
from framework import BaseView

class View(BaseView):
    def __init__(self, adapter = None):
        #self.adapter = adapter
        self.offset_row = 0  # Смещение для прокрутки
        self.mode = "NORMAL"  # Текущий режим
        self.status_message = ""  # Сообщение статуса
        self.message_timer = 0  # Таймер сообщения

    """Рассчитывает видимую область (прокрутка)
    Формирует номера строк
    Вызывает адаптер для отрисовки текста и статуса"""
    def render(self, model):
        lines = [str(line) for line in model.lines]
        line_numbers = model.get_line_numbers()

        max_y, max_x = self.adapter.get_dimensions()

        cur_row = model.cursor_row
        if cur_row < self.offset_row:
            self.offset_row = cur_row
        elif cur_row >= self.offset_row + (max_y - 2):
            self.offset_row = cur_row - (max_y - 3)

        prefix = line_numbers[model.cursor_row] if model.cursor_row < len(line_numbers) else ""
        cursor_screen_x = len(prefix) + model.cursor_col
        cursor_screen_y = model.cursor_row - self.offset_row

        self.adapter.draw_text(
            lines=lines,
            cursor_pos=(cursor_screen_y, cursor_screen_x),
            offset_row=self.offset_row,
            line_numbers=line_numbers,
            syntax_highlighting=model.syntax_highlighting
        )

        #cтатусная строка
        filename = model.filename or '[No Name]'
        modified = " [+]" if model.is_modified() else ""
        line_info = f"Line {model.cursor_row + 1}/{model.num_lines()} Col {model.cursor_col + 1}"

        status = f" {self.mode}{modified}  {filename}  {line_info} ".ljust(max_x - 1)

        if self.status_message and self.message_timer > 0:
            status = f"{self.status_message} | {status}"
            self.message_timer -= 1

        self.adapter.draw_status(status, self.mode)

    def set_mode(self, mode: str): # Устанавливает текущий режим
        self.mode = mode

    def show_message(self, message: str, duration: int = 3):    #показывает временное сообщение
        self.status_message = message
        self.message_timer = duration
        self.adapter.show_message(message)