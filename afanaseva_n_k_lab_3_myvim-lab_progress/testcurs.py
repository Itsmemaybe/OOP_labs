
try:
    import curses

    print("windows-curses imported successfully!")


    def main(stdscr):
        curses.curs_set(1)  # Включаем курсор
        stdscr.clear()
        stdscr.addstr(5, 10, "Курсор должен мигать здесь!")
        stdscr.refresh()
        stdscr.getch()


    curses.wrapper(main)
    print("Test completed successfully!")

except ImportError as e:
    print(f"Failed to import windows-curses: {e}")
except Exception as e:
    print(f"Error during test: {e}")