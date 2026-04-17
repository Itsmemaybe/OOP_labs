import pygame
from queue import PriorityQueue
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
from enum import Enum
from abc import ABC, abstractmethod
import itertools


class GameState(Enum):
    RUNNING = 1
    GAME_OVER = 2
    LEVEL_COMPLETED = 3
    PAUSED = 4


@dataclass
class Position:
    x: int
    y: int

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Position):
            return False
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __lt__(self, other: "Position") -> bool:
        """Добавлено для сравнения в PriorityQueue"""
        return (self.x, self.y) < (other.x, other.y)

    def to_tuple(self) -> Tuple[int, int]:
        """Преобразовать в кортеж"""
        return (self.x, self.y)


@dataclass
class GameConfig:
    width: int = 600
    height: int = 400
    cell_size: int = 20
    fps: int = 15
    grid_width: int = 30
    grid_height: int = 20


class GameObject(ABC):
    def __init__(self, position: Position, color: Tuple[int, int, int]) -> None:
        self.position: Position = position
        self.color: Tuple[int, int, int] = color

    @abstractmethod
    def update(self) -> None:
        pass

    @abstractmethod
    def draw(self, screen: pygame.Surface, cell_size: int) -> None:
        pass


class GameBoard:
    def __init__(self, config: GameConfig) -> None:
        self.config: GameConfig = config
        self.grid: List[List[str]] = []
        self.power_pellets: List[Position] = [
            Position(5, 5),
            Position(config.grid_width - 6, 5),
            Position(5, config.grid_height - 6),
            Position(config.grid_width - 6, config.grid_height - 6)
        ]
        self._initialize_board()

    def _initialize_board(self) -> None:
        self.grid = []
        for y in range(self.config.grid_height):
            row: List[str] = []
            for x in range(self.config.grid_width):
                if x == 0 or x == self.config.grid_width - 1 or y == 0 or y == self.config.grid_height - 1:
                    row.append('#')
                elif Position(x, y) in self.power_pellets:
                    row.append('O')
                else:
                    row.append('.')
            self.grid.append(row)

    def is_wall(self, position: Position) -> bool:
        if not self._is_in_bounds(position):
            return True
        return self.grid[position.y][position.x] == '#'

    def has_pellet(self, position: Position) -> bool:
        if not self._is_in_bounds(position):
            return False
        return self.grid[position.y][position.x] == '.'

    def has_power_pellet(self, position: Position) -> bool:
        if not self._is_in_bounds(position):
            return False
        return self.grid[position.y][position.x] == 'O'

    def eat_pellet(self, position: Position) -> bool:
        if self.has_pellet(position):
            self.grid[position.y][position.x] = ' '
            return True
        return False

    def eat_power_pellet(self, position: Position) -> bool:
        if self.has_power_pellet(position):
            self.grid[position.y][position.x] = ' '
            return True
        return False

    def has_remaining_pellets(self) -> bool:
        for row in self.grid:
            for cell in row:
                if cell in ['.', 'O']:
                    return True
        return False

    def reset(self) -> None:
        self._initialize_board()

    def _is_in_bounds(self, position: Position) -> bool:
        return (0 <= position.x < self.config.grid_width and
                0 <= position.y < self.config.grid_height)

    def draw(self, screen: pygame.Surface) -> None:
        for y in range(self.config.grid_height):
            for x in range(self.config.grid_width):
                cell = self.grid[y][x]
                if cell == '#':
                    pygame.draw.rect(screen, (0, 0, 255),
                                   (x * self.config.cell_size,
                                    y * self.config.cell_size,
                                    self.config.cell_size,
                                    self.config.cell_size))
                elif cell == '.':
                    pygame.draw.circle(screen, (255, 255, 255),
                                     (x * self.config.cell_size + self.config.cell_size // 2,
                                      y * self.config.cell_size + self.config.cell_size // 2), 2)
                elif cell == 'O':
                    pygame.draw.circle(screen, (255, 255, 255),
                                     (x * self.config.cell_size + self.config.cell_size // 2,
                                      y * self.config.cell_size + self.config.cell_size // 2), 5)


class Pacman(GameObject):
    def __init__(self, position: Position) -> None:
        super().__init__(position, (255, 255, 0))
        self.score: int = 0
        self.next_position: Optional[Position] = None

    def move(self, position: Position) -> None:
        self.position = position

    def add_score(self, points: int) -> None:
        self.score += points

    def update(self) -> None:
        pass

    def draw(self, screen: pygame.Surface, cell_size: int) -> None:
        pygame.draw.circle(screen, self.color,
                         (self.position.x * cell_size + cell_size // 2,
                          self.position.y * cell_size + cell_size // 2),
                         cell_size // 2)

    def reset(self) -> None:
        self.position = Position(1, 1)
        self.score = 0


class Ghost(GameObject):
    def __init__(self, position: Position, color: Tuple[int, int, int]) -> None:
        super().__init__(position, color)
        self.start_position: Position = position
        self.is_vulnerable: bool = False

    def move(self, position: Position) -> None:
        self.position = position

    def reset(self) -> None:
        self.position = self.start_position

    def set_vulnerable(self, vulnerable: bool) -> None:
        self.is_vulnerable = vulnerable

    def update(self) -> None:
        pass

    def draw(self, screen: pygame.Surface, cell_size: int) -> None:
        color = (0, 0, 255) if self.is_vulnerable else self.color
        pygame.draw.circle(screen, color,
                         (self.position.x * cell_size + cell_size // 2,
                          self.position.y * cell_size + cell_size // 2),
                         cell_size // 2)

#A* алгоритм
class PathFinder:
    def __init__(self, board: GameBoard) -> None:
        self.board: GameBoard = board
        self._counter = itertools.count()  # Счетчик для разрешения конфликтов

    def find_path(self, start: Position, goal: Position) -> Optional[List[Position]]:
        """Найти путь от start к goal"""
        neighbors: List[Tuple[int, int]] = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        close_set: set = set()
        came_from: Dict[Position, Position] = {}
        gscore: Dict[Position, int] = {start: 0}
        fscore: Dict[Position, int] = {start: self._heuristic(start, goal)}
        oheap: PriorityQueue = PriorityQueue()

        # счетчик для разрешения конфликтов при одинаковых fscore
        oheap.put((fscore[start], next(self._counter), start))

        while not oheap.empty():
            current = oheap.get()[2]  # третий элемент (Position)

            if current == goal:
                path: List[Position] = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start)
                path.reverse()
                return path

            close_set.add(current)

            for i, j in neighbors:
                neighbor = Position(current.x + i, current.y + j)
                tentative_g_score = gscore[current] + 1

                if self.board.is_wall(neighbor):
                    continue

                if neighbor in close_set and tentative_g_score >= gscore.get(neighbor, float('inf')):
                    continue

                if tentative_g_score < gscore.get(neighbor, float('inf')):
                    came_from[neighbor] = current
                    gscore[neighbor] = tentative_g_score
                    fscore[neighbor] = gscore[neighbor] + self._heuristic(neighbor, goal)
                    # счетчик для разрешения конфликтов
                    oheap.put((fscore[neighbor], next(self._counter), neighbor))

        return None

    def _heuristic(self, a: Position, b: Position) -> int:
        """Манхэттенское расстояние"""
        return abs(a.x - b.x) + abs(a.y - b.y)


class GameLogic:
    def __init__(self, config: GameConfig) -> None:
        self.config: GameConfig = config
        self.board: GameBoard = GameBoard(config)
        self.pacman: Pacman = Pacman(Position(1, 1))
        self.ghosts: List[Ghost] = [
            Ghost(Position(config.grid_width - 2, config.grid_height - 2), (255, 0, 0)),
            Ghost(Position(1, config.grid_height - 2), (255, 192, 203)),
            Ghost(Position(config.grid_width - 2, 1), (0, 255, 255))
        ]
        self.path_finder: PathFinder = PathFinder(self.board)
        self.lives: int = 3
        self.level: int = 1
        self.power_pellet_timer: int = 0
        self.state: GameState = GameState.RUNNING

    def move_pacman(self, dx: int, dy: int) -> None:
        new_position = Position(self.pacman.position.x + dx,
                               self.pacman.position.y + dy)

        if not self.board.is_wall(new_position):
            self.pacman.move(new_position)

            if self.board.eat_pellet(new_position):
                self.pacman.add_score(10)

            if self.board.eat_power_pellet(new_position):
                self.pacman.add_score(50)
                self.power_pellet_timer = 100
                for ghost in self.ghosts:
                    ghost.set_vulnerable(True)

    def move_ghost(self, ghost: Ghost) -> None:
        if self.power_pellet_timer > 0:
            goal = Position(self.config.grid_width - 1 - self.pacman.position.x,
                          self.config.grid_height - 1 - self.pacman.position.y)
        else:
            goal = self.pacman.position

        path = self.path_finder.find_path(ghost.position, goal)
        if path and len(path) > 1:
            ghost.move(path[1])

    def update_ghosts(self) -> None:
        for ghost in self.ghosts:
            self.move_ghost(ghost)

    def update_power_pellet(self) -> None:
        if self.power_pellet_timer > 0:
            self.power_pellet_timer -= 1
            if self.power_pellet_timer == 0:
                for ghost in self.ghosts:
                    ghost.set_vulnerable(False)

    def check_collision(self) -> bool:
        for ghost in self.ghosts:
            if self.pacman.position == ghost.position:
                if self.power_pellet_timer > 0:
                    ghost.reset()
                    self.pacman.add_score(200)
                else:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.state = GameState.GAME_OVER
                        return False
                    else:
                        self.pacman.reset()
                return True
        return True

    def check_level_complete(self) -> bool:
        if not self.board.has_remaining_pellets():
            self.state = GameState.LEVEL_COMPLETED
            return True
        return False

    def next_level(self) -> None:
        self.level += 1
        self.pacman.reset()
        self.board.reset()

        for ghost in self.ghosts:
            ghost.reset()

        if self.level % 2 == 0 and len(self.ghosts) < 4:
            self.ghosts.append(Ghost(
                Position(self.config.grid_width // 2, self.config.grid_height // 2),
                (255, 165, 0)
            ))

        self.state = GameState.RUNNING

    def smart_pacman_move(self) -> None:
        moves: List[Tuple[int, int]] = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        best_move: Optional[Tuple[int, int]] = None
        best_score: float = float('-inf')

        for dx, dy in moves:
            new_pos = Position(self.pacman.position.x + dx,
                             self.pacman.position.y + dy)

            if not self.board.is_wall(new_pos):
                score: float = 0

                if self.board.has_pellet(new_pos):
                    score += 10
                elif self.board.has_power_pellet(new_pos):
                    score += 50

                min_ghost_dist = min(
                    abs(new_pos.x - g.position.x) + abs(new_pos.y - g.position.y)
                    for g in self.ghosts
                )
                score += min_ghost_dist * 5

                if score > best_score:
                    best_score = score
                    best_move = (dx, dy)

        if best_move:
            self.move_pacman(best_move[0], best_move[1])


class GameRenderer:
    def __init__(self, config: GameConfig) -> None:
        self.config: GameConfig = config
        self.screen: pygame.Surface = pygame.display.set_mode(
            (config.width, config.height)
        )
        pygame.display.set_caption("Pacman Game - OOP Refactored")
        self.font: pygame.font.Font = pygame.font.Font(None, 36)

    def render(self, game_logic: GameLogic) -> None:
        self.screen.fill((0, 0, 0))

        game_logic.board.draw(self.screen)
        game_logic.pacman.draw(self.screen, self.config.cell_size)

        for ghost in game_logic.ghosts:
            ghost.draw(self.screen, self.config.cell_size)

        self._draw_ui(game_logic)
        pygame.display.flip()

    def _draw_ui(self, game_logic: GameLogic) -> None:
        score_text = self.font.render(f"Score: {game_logic.pacman.score}", True, (255, 255, 255))
        lives_text = self.font.render(f"Lives: {game_logic.lives}", True, (255, 255, 255))
        level_text = self.font.render(f"Level: {game_logic.level}", True, (255, 255, 255))

        self.screen.blit(score_text, (10, 10))
        self.screen.blit(lives_text, (self.config.width - 150, 10))
        self.screen.blit(level_text, (self.config.width // 2 - 40, 10))


class Game:
    def __init__(self, config: GameConfig = None) -> None:
        if config is None:
            config = GameConfig()

        pygame.init()
        self.config: GameConfig = config
        self.logic: GameLogic = GameLogic(config)
        self.renderer: GameRenderer = GameRenderer(config)
        self.clock: pygame.time.Clock = pygame.time.Clock()
        self.running: bool = True
        self.ai_control: bool = False
        self.ghost_move_counter: int = 0

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.ai_control = not self.ai_control

        # Обработка зажатых клавиш
        if not self.ai_control:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_w]:
                self.logic.move_pacman(0, -1)
            elif keys[pygame.K_s]:
                self.logic.move_pacman(0, 1)
            elif keys[pygame.K_a]:
                self.logic.move_pacman(-1, 0)
            elif keys[pygame.K_d]:
                self.logic.move_pacman(1, 0)

    def update(self) -> None:
        if self.logic.state != GameState.RUNNING:
            return

        if self.ai_control:
            self.logic.smart_pacman_move()

        self.ghost_move_counter += 1
        if self.ghost_move_counter % 2 == 0:
            self.logic.update_ghosts()

        if not self.logic.check_collision():
            self.running = False

        if self.logic.check_level_complete():
            self.logic.next_level()

        self.logic.update_power_pellet()

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.renderer.render(self.logic)
            self.clock.tick(self.config.fps)

        pygame.quit()



if __name__ == "__main__":
    config = GameConfig()
    game = Game(config)
    game.run()