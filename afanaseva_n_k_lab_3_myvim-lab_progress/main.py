import sys
from framework import AppBuilder
from model import Model
from view import View
from controller import Controller
from adapter_curses import CursesAdapter

def main():
    model = Model()
    if len(sys.argv) > 1:
        try:
            model.load(sys.argv[1])
        except Exception as e:
            print(f"Ошибка загрузки: {e}")
            return

    app = (AppBuilder()
           .with_model(model)
           .with_view(View())                    # adapter поставит Builder
           .with_controller(Controller())
           .with_adapter(CursesAdapter())
           .build())

    app.start() #запуск controller

if __name__ == '__main__':
    main()