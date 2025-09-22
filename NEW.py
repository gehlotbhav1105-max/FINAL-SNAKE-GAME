import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 640, 480
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake and Apple Game")

WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GOLD = (255, 215, 0)

snake_block = 20
clock = pygame.time.Clock()
BASE_FPS = 7

font_style = pygame.font.SysFont("bahnschrift", 25)
score_font = pygame.font.SysFont("comicsansms", 35)

# Load images
# Load background and scale
background_img = pygame.image.load("background.png")
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

# Load apples and scale
apple_img = pygame.transform.scale(
    pygame.image.load("apple.png"), (snake_block, snake_block)
)
golden_apple_img = pygame.transform.scale(
    pygame.image.load("golden_apple.png"), (snake_block, snake_block)
)

# Load sounds
pygame.mixer.music.load("background_music.mp3")
eat_apple_sound = pygame.mixer.Sound("eat_apple.wav")
eat_golden_apple_sound = pygame.mixer.Sound("eat_golden_apple.wav")
game_over_sound = pygame.mixer.Sound("game_over.wav")

def display_score(score):
    value = score_font.render("Score: " + str(score), True, YELLOW)
    screen.blit(value, [0, 0])

def draw_snake(snake_block, snake_list):
    for x in snake_list:
        pygame.draw.rect(screen, GREEN, [x[0], x[1], snake_block, snake_block])

def draw_obstacles(obstacles):
    for obs in obstacles:
        pygame.draw.rect(screen, ORANGE, [obs[0], obs[1], snake_block, snake_block])

def message(msg, color, y_displace=0, size=30):
    font = pygame.font.SysFont("bahnschrift", size)
    mesg = font.render(msg, True, color)
    rect = mesg.get_rect(center=(WIDTH/2, HEIGHT/2 + y_displace))
    screen.blit(mesg, rect)

def random_position(exclude_positions):
    while True:
        x = random.randrange(0, WIDTH - snake_block, snake_block)
        y = random.randrange(0, HEIGHT - snake_block, snake_block)
        if (x, y) not in exclude_positions:
            return x, y

def gameLoop():
    pygame.mixer.music.play(-1)  # Play background music in loop

    game_over = False
    game_close = False

    x1 = WIDTH // 2
    y1 = HEIGHT // 2

    x1_change = snake_block
    y1_change = 0

    snake_List = []
    Length_of_snake = 1

    score = 0
    speed = BASE_FPS

    obstacles = []

    foodx, foody = random_position([])

    golden_apple_pos = None
    GOLDEN_APPLE_DURATION = 10000
    golden_apple_timer = 0
    last_golden_spawn = pygame.time.get_ticks()
    POWERUP_SPAWN_INTERVAL = 15000

    direction = "RIGHT"

    while not game_over:
        current_time = pygame.time.get_ticks()

        while game_close:
            pygame.mixer.music.stop()
            game_over_sound.play()
            screen.fill(BLACK)
            message("Game Over! Press C-Play Again or Q-Quit", RED, y_displace=-50, size=30)
            message(f"Your Score: {score}", YELLOW, y_displace=10, size=25)
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    game_over = True
                    game_close = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        game_over = True
                        game_close = False
                    if event.key == pygame.K_c:
                        gameLoop()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and direction != "RIGHT":
                    direction = "LEFT"
                elif event.key == pygame.K_RIGHT and direction != "LEFT":
                    direction = "RIGHT"
                elif event.key == pygame.K_UP and direction != "DOWN":
                    direction = "UP"
                elif event.key == pygame.K_DOWN and direction != "UP":
                    direction = "DOWN"

        if direction == "LEFT":
            x1_change = -snake_block
            y1_change = 0
        elif direction == "RIGHT":
            x1_change = snake_block
            y1_change = 0
        elif direction == "UP":
            x1_change = 0
            y1_change = -snake_block
        elif direction == "DOWN":
            x1_change = 0
            y1_change = snake_block

        if x1 >= WIDTH or x1 < 0 or y1 >= HEIGHT or y1 < 0:
            game_close = True

        x1 += x1_change
        y1 += y1_change

        snake_Head = [x1, y1]
        snake_List.append(snake_Head)

        if len(snake_List) > Length_of_snake:
            del snake_List[0]

        for segment in snake_List[:-1]:
            if segment == snake_Head:
                game_close = True

        for obs in obstacles:
            if obs[0] == x1 and obs[1] == y1:
                game_close = True

        # Draw background image
        screen.blit(background_img, (0, 0))

        draw_obstacles(obstacles)

        # Draw apple image
        screen.blit(apple_img, (foodx, foody))

        # Draw golden apple image if present
        if golden_apple_pos:
            screen.blit(golden_apple_img, (golden_apple_pos[0], golden_apple_pos[1]))
            if current_time - golden_apple_timer > GOLDEN_APPLE_DURATION:
                golden_apple_pos = None

        draw_snake(snake_block, snake_List)

        display_score(score)
        length_text = font_style.render(f"Length: {Length_of_snake}", True, WHITE)
        screen.blit(length_text, [0, 40])

        pygame.display.update()

        if x1 == foodx and y1 == foody:
            eat_apple_sound.play()
            Length_of_snake += 1
            score += 10

            if score % 50 == 0:
                speed += 1

            if score % 30 == 0:
                exclude_positions = snake_List + obstacles
                if golden_apple_pos:
                    exclude_positions.append(golden_apple_pos)
                new_obs = random_position(exclude_positions)
                obstacles.append(new_obs)

            exclude_positions = snake_List + obstacles
            if golden_apple_pos:
                exclude_positions.append(golden_apple_pos)
            foodx, foody = random_position(exclude_positions)

        if not golden_apple_pos and current_time - last_golden_spawn > POWERUP_SPAWN_INTERVAL:
            exclude_positions = snake_List + obstacles + [(foodx, foody)]
            golden_apple_pos = random_position(exclude_positions)
            golden_apple_timer = current_time
            last_golden_spawn = current_time

        if golden_apple_pos and x1 == golden_apple_pos[0] and y1 == golden_apple_pos[1]:
            eat_golden_apple_sound.play()
            score *= 2
            Length_of_snake += 3
            golden_apple_pos = None

        clock.tick(speed)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    gameLoop()


