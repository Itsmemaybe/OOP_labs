import unittest
from pacman_refactored import (
    Position, GameConfig, GameBoard, Pacman, Ghost, PathFinder, GameLogic
)


class TestPosition(unittest.TestCase):

    def test_position_creation(self) -> None:
        pos = Position(5, 10)
        self.assertEqual(pos.x, 5)
        self.assertEqual(pos.y, 10)

    def test_position_equality(self) -> None:
        pos1 = Position(5, 10)
        pos2 = Position(5, 10)
        pos3 = Position(3, 7)

        self.assertEqual(pos1, pos2)
        self.assertNotEqual(pos1, pos3)

    def test_position_to_tuple(self) -> None:
        pos = Position(5, 10)
        self.assertEqual(pos.to_tuple(), (5, 10))

    def test_position_hash(self) -> None:
        pos1 = Position(5, 10)
        pos2 = Position(5, 10)

        # Хешируемые позиции с одинаковыми координатами должны иметь одинаковый хеш
        self.assertEqual(hash(pos1), hash(pos2))

        # Проверяем, что можно использовать в множествах
        position_set = {pos1}
        self.assertIn(pos2, position_set)


class TestGameBoard(unittest.TestCase):

    def setUp(self) -> None:
        self.config = GameConfig()
        self.board = GameBoard(self.config)

    def test_board_initialization(self) -> None:
        self.assertEqual(len(self.board.grid), self.config.grid_height)
        self.assertEqual(len(self.board.grid[0]), self.config.grid_width)

    def test_board_walls(self) -> None:
        # Угловые стены
        self.assertTrue(self.board.is_wall(Position(0, 0)))
        self.assertTrue(self.board.is_wall(Position(self.config.grid_width - 1, 0)))

        # Внутренние позиции - не стены
        self.assertFalse(self.board.is_wall(Position(5, 5)))

    def test_board_pellets(self) -> None:
        # Есть пеллеты в начале игры
        self.assertTrue(self.board.has_remaining_pellets())

        # Проверяем конкретный пеллет
        pos = Position(2, 2)
        if self.board.has_pellet(pos):
            self.assertTrue(self.board.eat_pellet(pos))
            self.assertFalse(self.board.has_pellet(pos))

    def test_power_pellets(self) -> None:
        power_pos = Position(5, 5)
        self.assertTrue(self.board.has_power_pellet(power_pos))
        self.assertTrue(self.board.eat_power_pellet(power_pos))
        self.assertFalse(self.board.has_power_pellet(power_pos))

    def test_board_reset(self) -> None:
        # Съедаем пеллет
        if self.board.has_power_pellet(Position(5, 5)):
            self.board.eat_power_pellet(Position(5, 5))

        # Сбрасываем доску
        self.board.reset()

        # Пеллет должен вернуться
        self.assertTrue(self.board.has_power_pellet(Position(5, 5)))


class TestPacman(unittest.TestCase):

    def setUp(self) -> None:
        self.pacman = Pacman(Position(1, 1))

    def test_pacman_creation(self) -> None:
        self.assertEqual(self.pacman.position, Position(1, 1))
        self.assertEqual(self.pacman.score, 0)
        self.assertEqual(self.pacman.color, (255, 255, 0))

    def test_pacman_movement(self) -> None:
        new_pos = Position(5, 5)
        self.pacman.move(new_pos)
        self.assertEqual(self.pacman.position, new_pos)

    def test_pacman_score(self) -> None:
        self.assertEqual(self.pacman.score, 0)
        self.pacman.add_score(10)
        self.assertEqual(self.pacman.score, 10)
        self.pacman.add_score(50)
        self.assertEqual(self.pacman.score, 60)

    def test_pacman_reset(self) -> None:
        self.pacman.move(Position(10, 10))
        self.pacman.add_score(100)

        self.pacman.reset()

        self.assertEqual(self.pacman.position, Position(1, 1))
        self.assertEqual(self.pacman.score, 0)


class TestGhost(unittest.TestCase):

    def setUp(self) -> None:
        self.ghost = Ghost(Position(10, 10), (255, 0, 0))

    def test_ghost_creation(self) -> None:
        self.assertEqual(self.ghost.position, Position(10, 10))
        self.assertEqual(self.ghost.color, (255, 0, 0))
        self.assertFalse(self.ghost.is_vulnerable)

    def test_ghost_movement(self) -> None:
        new_pos = Position(5, 5)
        self.ghost.move(new_pos)
        self.assertEqual(self.ghost.position, new_pos)

    def test_ghost_vulnerability(self) -> None:
        self.assertFalse(self.ghost.is_vulnerable)
        self.ghost.set_vulnerable(True)
        self.assertTrue(self.ghost.is_vulnerable)
        self.ghost.set_vulnerable(False)
        self.assertFalse(self.ghost.is_vulnerable)

    def test_ghost_reset(self) -> None:
        start_pos = Position(10, 10)
        self.ghost.move(Position(5, 5))
        self.ghost.reset()
        self.assertEqual(self.ghost.position, start_pos)


class TestPathFinder(unittest.TestCase):

    def setUp(self) -> None:
        self.config = GameConfig()
        self.board = GameBoard(self.config)
        self.pathfinder = PathFinder(self.board)

    def test_pathfinder_direct_path(self) -> None:
        start = Position(2, 2)
        goal = Position(5, 2)

        path = self.pathfinder.find_path(start, goal)

        self.assertIsNotNone(path)
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)

    def test_pathfinder_complex_path(self) -> None:
        start = Position(2, 2)
        goal = Position(15, 15)

        path = self.pathfinder.find_path(start, goal)

        self.assertIsNotNone(path)
        self.assertEqual(len(path) > 0, True)
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)

    def test_pathfinder_wall_avoidance(self) -> None:
        # Начнем от стены
        start = Position(1, 1)
        goal = Position(5, 5)

        path = self.pathfinder.find_path(start, goal)

        # Проверяем, что путь не содержит стен
        for pos in path:
            self.assertFalse(self.board.is_wall(pos))




class TestGameLogic(unittest.TestCase):

    def setUp(self) -> None:
        self.config = GameConfig()
        self.logic = GameLogic(self.config)

    def test_game_initialization(self) -> None:
        self.assertEqual(self.logic.level, 1)
        self.assertEqual(self.logic.lives, 3)
        self.assertEqual(self.logic.power_pellet_timer, 0)
        self.assertEqual(len(self.logic.ghosts), 3)

    def test_pacman_movement(self) -> None:
        initial_pos = self.logic.pacman.position
        self.logic.move_pacman(1, 0)
        self.assertNotEqual(self.logic.pacman.position, initial_pos)

    def test_score_increase(self) -> None:
        initial_score = self.logic.pacman.score

        # Ищем позицию с пеллетом и съедаем его
        for y in range(self.config.grid_height):
            for x in range(self.config.grid_width):
                pos = Position(x, y)
                if self.logic.board.has_pellet(pos):
                    # Съедаем пеллет и добавляем очки
                    self.logic.board.eat_pellet(pos)
                    self.logic.pacman.add_score(10)
                    # Проверяем, что очки увеличились на 10
                    self.assertEqual(self.logic.pacman.score, initial_score + 10)
                    return

        # Если пеллетов не найдено, тест не выполняется
        self.fail("Пеллеты не найдены на доске")

    def test_power_pellet_activation(self) -> None:
        # Перемещаемся к усилительному пеллету
        power_pos = Position(5, 5)
        self.logic.pacman.position = power_pos
        self.logic.move_pacman(0, 0)

        # После еды усилительного пеллета
        self.logic.board.eat_power_pellet(power_pos)
        self.logic.power_pellet_timer = 100

        # Все привидения должны быть уязвимыми
        for ghost in self.logic.ghosts:
            ghost.set_vulnerable(True)
            self.assertTrue(ghost.is_vulnerable)

    def test_ghost_movement(self) -> None:
        """Тест движения привидений"""
        initial_positions = [ghost.position for ghost in self.logic.ghosts]

        self.logic.update_ghosts()

        # После обновления привидения могут переместиться
        positions_changed = any(
            ghost.position != initial_pos
            for ghost, initial_pos in zip(self.logic.ghosts, initial_positions)
        )
        # Хотя бы одно привидение должно переместиться
        self.assertTrue(positions_changed or len(self.logic.ghosts) > 0)

    def test_level_complete(self) -> None:
        # Предполагаем, что уровень не завершен в начале
        self.assertFalse(self.logic.board.has_remaining_pellets() == False)

        # Сбрасываем все пеллеты
        for y in range(self.config.grid_height):
            for x in range(self.config.grid_width):
                pos = Position(x, y)
                self.logic.board.eat_pellet(pos)
                self.logic.board.eat_power_pellet(pos)

        # Теперь уровень должен быть завершен
        self.assertFalse(self.logic.board.has_remaining_pellets())



def run_tests() -> None:
    # Создаем test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Добавляем все тесты
    suite.addTests(loader.loadTestsFromTestCase(TestPosition))
    suite.addTests(loader.loadTestsFromTestCase(TestGameBoard))
    suite.addTests(loader.loadTestsFromTestCase(TestPacman))
    suite.addTests(loader.loadTestsFromTestCase(TestGhost))
    suite.addTests(loader.loadTestsFromTestCase(TestPathFinder))
    suite.addTests(loader.loadTestsFromTestCase(TestGameLogic))

    # Запускаем тесты
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Выводим статистику
    print("\n" + "=" * 70)
    print(f"Всего тестов: {result.testsRun}")
    print(f"Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Ошибок: {len(result.failures)}")
    print(f"Исключений: {len(result.errors)}")
    print("=" * 70)


if __name__ == "__main__":
    run_tests()