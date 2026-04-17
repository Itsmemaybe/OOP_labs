import tempfile
import pytest
from model import Model
from mystring import MyString

#Базовые операции со строками - создание, вставка, удаление
def test_mystring_basic():
    s = MyString('hello')
    assert str(s) == 'hello'
    assert len(s) == 5

    s.insert(2, 'XXX')
    assert str(s) == 'heXXXllo'

    s.erase(2, 3)
    assert str(s) == 'hello'

# Основные операции редактора - ввод текста, создание строк, перемещение курсора
def test_model_operations():
    m = Model()
    assert m.num_lines() == 1

    # Вставка текста
    m.insert_char(b't')
    m.insert_char(b'e')
    m.insert_char(b's')
    m.insert_char(b't')
    assert str(m.lines[0]) == 'test'
    assert m.cursor_col == 4  # Курсор после последнего символа

    # Новая строка
    m.newline()
    assert m.num_lines() == 2
    assert m.cursor_row == 1

    # Навигация
    m.move_up()
    assert m.cursor_row == 0
    m.move_to_line_end()
    assert m.cursor_col == 4

#Чтение/запись файлов, корректность сохранения изменений
def test_file_operations(tmp_path):
    test_file = tmp_path / "test.txt"
    test_file.write_bytes(b"line1\nline2\nline3")

    m = Model()
    m.load(str(test_file))
    assert m.num_lines() == 3
    assert str(m.lines[0]) == "line1"

    # Перемещаем курсор в конец первой строки перед вставкой
    m.cursor_row = 0
    m.cursor_col = len(m.lines[0])  # Курсор в конец строки

    # Сохранение
    m.insert_char(b'!')
    save_file = tmp_path / "saved.txt"
    m.save(str(save_file))

    #проверяем что символ добавился в конец строки
    assert save_file.read_bytes() == b"line1!\nline2\nline3"

#Алгоритмы поиска текста, граничные случаи, позиционирование курсора
def test_search():
    m = Model()
    m.lines = [MyString(b"find this pattern"), MyString(b"another pattern here")]

    #поиск вперед - должен найти в первой строке
    m.cursor_row = 0
    m.cursor_col = 0
    assert m.search_forward("pattern") == True
    assert m.cursor_row == 0  # Должен остаться в первой строке
    assert m.cursor_col == 10  # Позиция начала "pattern" в "find this pattern"

    #поиск назад - из второй строки должен найти в первой
    m.cursor_row = 1
    m.cursor_col = 8  # Позиция после "another"
    assert m.search_backward("pattern") == True
    assert m.cursor_row == 0  # Должен найти в первой строке
    assert m.cursor_col == 10

#Систему отмены действий, восстановление состояния
def test_undo_redo():
    m = Model()
    m.insert_char(b'a')
    m.insert_char(b'b')
    assert str(m.lines[0]) == 'ab'
    assert m.cursor_col == 2

    m.undo()
    assert str(m.lines[0]) == 'a'
    assert m.cursor_col == 1

    m.redo()
    assert str(m.lines[0]) == 'ab'
    assert m.cursor_col == 2


def test_cursor_position_after_insert():
    #тест позиции курсора после вставки
    m = Model()

    # Вставка в начало
    m.cursor_col = 0
    m.insert_char(b'X')
    assert str(m.lines[0]) == 'X'
    assert m.cursor_col == 1

    # Вставка в конец
    m.insert_char(b'Y')
    assert str(m.lines[0]) == 'XY'
    assert m.cursor_col == 2

    # Вставка в середину
    m.cursor_col = 1
    m.insert_char(b'Z')
    assert str(m.lines[0]) == 'XZY'
    assert m.cursor_col == 2  # Курсор после вставленного символа

def test_search_edge_cases():
    #Тест граничных случаев поиска"""
    m = Model()
    m.lines = [
        MyString(b"test pattern test"),
        MyString(b"another line"),
        MyString(b"pattern here")
    ]

    # Поиск с начала
    m.cursor_row = 0
    m.cursor_col = 0
    assert m.search_forward("pattern") == True
    assert m.cursor_row == 0
    assert m.cursor_col == 5

    # Поиск следующего вхождения
    m.cursor_col += 1  # Сдвигаем курсор
    assert m.search_forward("pattern") == True
    assert m.cursor_row == 2  # Должен найти в третьей строке

    # Поиск назад с конца - должен найти в текущей строке
    m.cursor_row = 2
    m.cursor_col = len(m.lines[2])  # Конец третьей строки
    assert m.search_backward("pattern") == True
    assert m.cursor_row == 2  # Находит в текущей строке
    assert m.cursor_col == 0  # Начало "pattern" в "pattern here"

    # Поиск еще дальше назад - должен найти в первой строке
    m.cursor_col += 1  # Сдвигаем курсор
    assert m.search_backward("pattern") == True
    assert m.cursor_row == 0  # Должен найти в первой строке
    assert m.cursor_col == 5


if __name__ == '__main__':
    pytest.main([__file__])