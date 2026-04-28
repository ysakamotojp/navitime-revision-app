import random
from dataclasses import dataclass

import pygame


SCREEN_WIDTH = 900
SCREEN_HEIGHT = 500
GROUND_Y = 410
FPS = 60

BG_COLOR = (186, 245, 255)
GROUND_COLOR = (135, 235, 150)
PLAYER_COLOR = (255, 95, 109)
OBSTACLE_COLOR = (255, 188, 66)
TEXT_COLOR = (45, 46, 131)
SHADOW_COLOR = (255, 255, 255)

LEVEL_STEP_SECONDS = 12
MAX_LEVEL = 7


@dataclass
class Player:
    x: int = 120
    y: float = GROUND_Y - 68
    width: int = 54
    height: int = 68
    velocity_y: float = 0.0
    gravity: float = 0.75
    jump_power: float = -14.5

    def jump(self) -> None:
        if self.on_ground:
            self.velocity_y = self.jump_power

    @property
    def on_ground(self) -> bool:
        return self.y >= GROUND_Y - self.height

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, int(self.y), self.width, self.height)

    def update(self) -> None:
        self.velocity_y += self.gravity
        self.y += self.velocity_y

        if self.y >= GROUND_Y - self.height:
            self.y = GROUND_Y - self.height
            self.velocity_y = 0


@dataclass
class Obstacle:
    x: float
    width: int
    height: int
    speed: float
    color: tuple[int, int, int]
    passed: bool = False

    @property
    def y(self) -> int:
        return GROUND_Y - self.height

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), self.y, self.width, self.height)

    def update(self) -> None:
        self.x -= self.speed

    def is_off_screen(self) -> bool:
        return self.x + self.width < 0


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Pop Runner")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.ui_font = pygame.font.SysFont("arial", 34, bold=True)
        self.level_font = pygame.font.SysFont("arial", 26, bold=True)
        self.over_font = pygame.font.SysFont("arial", 56, bold=True)

        self.running = True
        self.reset()

    def reset(self) -> None:
        self.player = Player()
        self.obstacles: list[Obstacle] = []
        self.game_over = False
        self.score = 0
        self.elapsed_seconds = 0.0
        self.base_speed = 6.0
        self.current_speed = self.base_speed
        self.base_spawn_gap = 1.35
        self.spawn_gap = self.base_spawn_gap
        self.spawn_timer = 0.0

    def difficulty_level(self) -> int:
        return min(int(self.elapsed_seconds // LEVEL_STEP_SECONDS), MAX_LEVEL)

    def update_difficulty(self) -> None:
        level = self.difficulty_level()
        self.current_speed = self.base_speed + level * 0.85
        self.spawn_gap = max(0.55, self.base_spawn_gap - level * 0.1)

    def maybe_spawn_obstacle(self) -> None:
        if self.spawn_timer < self.spawn_gap:
            return

        width = random.randint(36, 62)
        height = random.randint(46, 88)
        self.obstacles.append(
            Obstacle(
                x=SCREEN_WIDTH + random.randint(0, 120),
                width=width,
                height=height,
                speed=self.current_speed,
                color=OBSTACLE_COLOR,
            )
        )
        self.spawn_timer = random.uniform(-0.15, 0.15)

    def handle_input(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not self.game_over:
                    self.player.jump()
                elif event.key == pygame.K_r and self.game_over:
                    self.reset()

    def update(self, dt: float) -> None:
        if self.game_over:
            return

        self.elapsed_seconds += dt
        self.spawn_timer += dt
        self.update_difficulty()

        self.player.update()
        self.maybe_spawn_obstacle()

        for obstacle in self.obstacles:
            obstacle.speed = self.current_speed
            obstacle.update()

            if not obstacle.passed and obstacle.x + obstacle.width < self.player.x:
                obstacle.passed = True
                self.score += 1

        self.obstacles = [ob for ob in self.obstacles if not ob.is_off_screen()]

        for obstacle in self.obstacles:
            if self.player.rect.colliderect(obstacle.rect):
                self.game_over = True
                break

    def draw_background(self) -> None:
        self.screen.fill(BG_COLOR)
        pygame.draw.rect(
            self.screen,
            GROUND_COLOR,
            pygame.Rect(0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y),
        )

    def draw_player(self) -> None:
        pygame.draw.rect(self.screen, PLAYER_COLOR, self.player.rect, border_radius=12)

    def draw_obstacles(self) -> None:
        for obstacle in self.obstacles:
            pygame.draw.rect(self.screen, obstacle.color, obstacle.rect, border_radius=8)

    def draw_score(self) -> None:
        score_text = f"Score: {self.score}"
        score_surface = self.ui_font.render(score_text, True, TEXT_COLOR)
        shadow = self.ui_font.render(score_text, True, SHADOW_COLOR)

        score_x = SCREEN_WIDTH - score_surface.get_width() - 22
        self.screen.blit(shadow, (score_x + 2, 22 + 2))
        self.screen.blit(score_surface, (score_x, 22))

    def draw_level(self) -> None:
        level_text = f"Level: {self.difficulty_level() + 1}"
        label = self.level_font.render(level_text, True, TEXT_COLOR)
        self.screen.blit(label, (22, 24))

    def draw_game_over(self) -> None:
        msg = self.over_font.render("Game Over", True, TEXT_COLOR)
        retry = self.ui_font.render("Press R to Retry", True, TEXT_COLOR)

        self.screen.blit(msg, ((SCREEN_WIDTH - msg.get_width()) // 2, 150))
        self.screen.blit(retry, ((SCREEN_WIDTH - retry.get_width()) // 2, 230))

    def draw(self) -> None:
        self.draw_background()
        self.draw_player()
        self.draw_obstacles()
        self.draw_score()
        self.draw_level()

        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_input()
            self.update(dt)
            self.draw()

        pygame.quit()


def main() -> None:
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
