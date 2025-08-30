import pygame
import random

# Pygame init
pygame.init()
pygame.font.init()
pygame.display.set_caption("Reaction Time")
font = pygame.font.SysFont(None,60)
clock = pygame.time.Clock()

# Wait Time init
WAIT_TIME_AVG = 6000
VARIATION = 2000

# Screen init
SCREEN_HEIGHT = 720
SCREEN_WIDTH = 1280
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

# Colours Init
colours = {
    "RED":(252,3,3),
    "BLUE":(3,136,252),
    "GREEN":(23,212,26),
    "YELLOW":(255,213,0)
}


class ReactionGame:
    # Init
    def __init__(self):
        self.reset()

    # Reset game + all variables
    def reset(self):
        self.state = "MENU"
        self.early = False
        self.countdown_start = 0.0
        self.countdown_elapsed = 0
        self.wait_time = 0
        self.time_elapsed = 0.0
        self.timer_start = 0.0
        self.reaction_time = 0.0
        self.start_time = 0.0
        self.end_time = 0.0
        self.early_start = 0.0
        self.early_elapsed = 0

    def handle_menu(self, keys):
        # Game Menu
        if keys[pygame.K_SPACE]:
        # Starts game when player presses space
            self.countdown_start = pygame.time.get_ticks()
            self.state = "COUNTDOWN"
        # Opens leaderboard when player presses L
        elif keys[pygame.K_l]:
            self.get_scores()
            self.state = "LEADERBOARD"
    
    def handle_countdown(self, keys):
    # Tracks number of seconds since countdown started
        self.countdown_elapsed = (pygame.time.get_ticks() - self.countdown_start) // 1000
        if self.countdown_elapsed >= 3:
        # Triggers Get Ready when 3 seconds have passed
            self.wait_time = random.randint(WAIT_TIME_AVG - VARIATION, WAIT_TIME_AVG + VARIATION)
            self.timer_start = pygame.time.get_ticks()
            self.state = "READY"
    
    def handle_ready(self, keys):
    # Measures time elapsed since Get Ready started
        self.time_elapsed = pygame.time.get_ticks() - self.timer_start
        if self.time_elapsed >= self.wait_time:
        # If wait time finishes, activate Go screen
            self.start_time = pygame.time.get_ticks()
            self.state = "GO"
        elif keys[pygame.K_SPACE]:
        # If space is pressed during the Get Ready state, triggers an early start and is invalidated
            self.early = True
            self.end_time = pygame.time.get_ticks()
            self.state = "RESULT"

    def handle_go(self, keys):
    # Waits until Space pressed
        if keys[pygame.K_SPACE]:
            self.end_time = pygame.time.get_ticks()
            self.state = "RESULT"

    def handle_result(self, keys):
        # Calculates reaction time, resets game when R pressed
            self.early_elapsed = (pygame.time.get_ticks() - self.end_time) // 1000
            if self.early:
                self.reaction_time = -1
            else:
                self.reaction_time = self.end_time - self.start_time
            if keys[pygame.K_r] or self.early_elapsed >= 5:
                if self.reaction_time != -1:
                    self.add_score()
                self.reset()

    def handle_leaderboard(self, keys):
        if keys[pygame.K_r]:
        # Goes back to menu 
            self.reset()

    def get_scores(self):
        try:
            with open("scores.txt", "r") as f:
                scores = f.read()
                self.scores = [int(x) for x in scores.strip(",\n").split(",")]
        except FileNotFoundError:
            with open("scores.txt", "w") as f:
                pass
            self.high_score = -1
        except ValueError:
            self.high_score = -1
        else:
            self.scores = sorted(self.scores, key=abs, reverse=False)
            self.high_score = min(self.scores)
            

    # Update game state, runs every tick
    def update_state(self, keys):
        state_handlers = {
            "MENU": self.handle_menu,
            "COUNTDOWN": self.handle_countdown,
            "READY": self.handle_ready,
            "GO": self.handle_go,
            "RESULT": self.handle_result,
            "LEADERBOARD": self.handle_leaderboard,
        }

        if self.state in state_handlers:
            state_handlers[self.state](keys)
    
    def draw(self, screen, font):
        # Screen controls
        if self.state == "MENU":
            colour = colours["BLUE"]
            text_to_display_1 = "Press SPACE to start!"
            text_to_display_2 = "Press L to access the Leaderboard!"
        elif self.state == "COUNTDOWN":
            colour = colours["BLUE"]
            text_to_display_1 = f"Starting in"
            text_to_display_2 = f"{3 - self.countdown_elapsed:.0f}..."
        elif self.state == "READY":
            colour = colours["RED"]
            text_to_display_1 = "Get ready..."
            text_to_display_2 = ""
        elif self.state == "GO":
            colour = colours["GREEN"]
            text_to_display_1 = "Go!"
            text_to_display_2 = "Press SPACE!"
        elif self.state == "RESULT":
            if self.early:
                colour = colours["YELLOW"]
                text_to_display_1 = f"Too early! False start."
                text_to_display_2 = "Press R to retry."
            else:
                colour = colours["BLUE"]
                text_to_display_1 = f"You took {self.reaction_time} ms to react!"
                text_to_display_2 = "Press R to retry."
        elif self.state == "LEADERBOARD":
            colour = colours["BLUE"]
            if self.high_score < 0:
                text_to_display_1 = "There are no scores recorded yet!"
            else:
                text_to_display_1 = f"Your fastest time was {self.high_score} ms!"
            text_to_display_2 = "Press R to return to the menu."
        
        screen.fill(colour)
        # Text displays
        text_surface_1 = font.render(text_to_display_1, True, (255, 255, 255))  
        text_rect_1 = text_surface_1.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
        screen.blit(text_surface_1, text_rect_1)

        text_surface_2 = font.render(text_to_display_2, True, (255, 255, 255))  
        text_rect_2 = text_surface_2.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 + SCREEN_HEIGHT/10))
        screen.blit(text_surface_2, text_rect_2)

    def add_score(self):
        with open("scores.txt", "a") as f:
            f.write(f"{self.reaction_time},")


game = ReactionGame()
running = True
while running:
    # Quit handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    keys = pygame.key.get_pressed()
    game.update_state(keys)
    game.draw(screen,font)
    pygame.display.flip()
    clock.tick(60)
pygame.quit()