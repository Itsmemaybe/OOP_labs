# два приложения на одном движке:
# textРедактор → main.py
# Таймер   → demomain.py
from abc import ABC, abstractmethod

class BaseModel(ABC): #пустой абстрактный класс,любая модель наследуется от него, нельзя создать объект напрямую
    pass

class BaseView(ABC): #любой вью должен уметь отрисовывать и выводить сообщение
    @abstractmethod #любой класс, который наследуется от BaseView обязан иметь эти функции
    def render(self, model): pass
    @abstractmethod
    def show_message(self, msg: str): pass

class BaseController(ABC):
    def __init__(self):
        self.model = None
        self.view = None
        self.adapter = None
        self.running = True #работает пока цикл не закончится

    @abstractmethod
    def run(self): pass #у любого контроллера должна быть точка входа

class BaseAdapter(ABC): #любой адаптер должен умень инициироваться очищаться и считыывать клавиши
    @abstractmethod
    def init(self): pass
    @abstractmethod
    def cleanup(self): pass
    @abstractmethod
    def get_key(self): pass


#шаблон строитель, всё берет и собирает
class AppBuilder:
    def __init__(self):
        self._model = None
        self._view = None
        self._controller = None
        self._adapter = None

    def with_model(self, model):
        self._model = model  # Сохраняем модель
        return self  # Возвращаем self для цепочки
    def with_view(self, view):
        self._view = view;
        return self
    def with_controller(self, ctrl):
        self._controller = ctrl;
        return self
    def with_adapter(self, adapter):
        self._adapter = adapter;
        return self

    def build(self): #всё собирает
        if not all([self._model, self._view, self._controller, self._adapter]):
            raise ValueError("Все компоненты MVC должны быть указаны!")

        # Автоматическая связка, а не вручную как было ранее
        self._controller.model = self._model
        self._controller.view = self._view
        self._controller.adapter = self._adapter
        self._view.adapter = self._adapter

        return MVCApplication(self._controller)

class MVCApplication: #контроллер запускает
    def __init__(self, controller):
        self.controller = controller
    def start(self):
        self.controller.run()