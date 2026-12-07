
import pygame
import random

# ==========================================
# 1. PYGAME SETUP
# ==========================================

pygame.init()

WIDTH, HEIGHT = 800, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Wordle")

clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 24)
small_font = pygame.font.SysFont("arial", 18)
big_font = pygame.font.SysFont("arial", 40, bold=True)

# Colours
BACKGROUND = (18, 18, 20)
WHITE = (255, 255, 255)
GREY = (80, 80, 85)
DARK_GREY = (45, 45, 48)
GREEN = (83, 141, 78)
YELLOW = (181, 159, 59)
LIGHT_GREY = (120, 120, 125)


# ==========================================
# 2. WORD LISTS
# ==========================================

WORD_EASY = ['apple', 'table', 'cable', 'space', 'shake', 'grape']
WORD_MEDIUM = ['chair', 'light', 'water', 'music', 'house', 'dream']
WORD_HARD = ['jumpy', 'zebra', 'quilt', 'vivid', 'xenon', 'fjord']

RULES_STEPS = [
    "Guess a five-letter word in six tries.",
    "Green: Correct letter and correct position.",
    "Yellow: Correct letter, wrong position.",
    "Grey: Letter does not appear in the word.",
    "Press ENTER to submit your guess."
]


# ==========================================
# 3. GAME FUNCTIONS
# ==========================================

def pick_word(choice):

    if choice == '1':
        return random.choice(WORD_EASY)

    elif choice == '2':
        return random.choice(WORD_MEDIUM)

    elif choice == '3':
        return random.choice(WORD_HARD)

    else:
        all_words = WORD_EASY + WORD_MEDIUM + WORD_HARD
        return random.choice(all_words)


def evaluate_guess(guess, word):

    # 0 = Grey, 1 = Yellow, 2 = Green
    feedback = [0] * 5

    remaining = {}

    # First pass: Find correct positions
    for i in range(5):

        if guess[i] == word[i]:
            feedback[i] = 2

        else:
            remaining[word[i]] = remaining.get(word[i], 0) + 1

    # Second pass: Find correct letters in wrong positions
    for i in range(5):

        if feedback[i] == 0:

            if remaining.get(guess[i], 0) > 0:
                feedback[i] = 1
                remaining[guess[i]] -= 1

    return feedback


# ==========================================
# 4. DRAWING FUNCTIONS
# ==========================================

def draw_text(text, x, y, color=WHITE, selected_font=font):

    surface = selected_font.render(text, True, color)
    screen.blit(surface, (x, y))


def draw_centered(text, y, color=WHITE, selected_font=font):

    surface = selected_font.render(text, True, color)

    x = WIDTH // 2 - surface.get_width() // 2

    screen.blit(surface, (x, y))


def draw_button(text, y):

    rect = pygame.Rect(WIDTH // 2 - 120, y, 240, 50)

    pygame.draw.rect(screen, DARK_GREY, rect, border_radius=8)

    draw_centered(text, y + 12)

    return rect


def draw_grid(history, current_guess):

    TILE_SIZE = 65
    GAP = 10

    total_width = 5 * TILE_SIZE + 4 * GAP
    start_x = (WIDTH - total_width) // 2
    start_y = 145

    for row in range(6):

        for col in range(5):

            x = start_x + col * (TILE_SIZE + GAP)
            y = start_y + row * (TILE_SIZE + GAP)

            rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

            letter = ""
            color = DARK_GREY

            # Previously submitted guesses
            if row < len(history):

                letter = history[row][0][col]
                result = history[row][1][col]

                if result == 2:
                    color = GREEN

                elif result == 1:
                    color = YELLOW

                else:
                    color = GREY

            # Current guess being typed
            elif row == len(history) and row < 6:

                if col < len(current_guess):
                    letter = current_guess[col]

                color = LIGHT_GREY if letter else DARK_GREY

            pygame.draw.rect(screen, color, rect, border_radius=5)

            # Draw tile border
            pygame.draw.rect(screen, WHITE, rect, 2, border_radius=5)

            if letter:

                surface = big_font.render(
                    letter.upper(), True, WHITE
                )

                text_rect = surface.get_rect(center=rect.center)

                screen.blit(surface, text_rect)


# ==========================================
# 5. GAME VARIABLES
# ==========================================

state = "INTRO"

rule_index = 0

secret_word = ""

attempts = 6

current_guess = ""

history = []

status_msg = ""

won = False


# ==========================================
# 6. MAIN GAME LOOP
# ==========================================

running = True

while running:

    # --------------------------------------
    # EVENT HANDLING
    # --------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            key = event.unicode.lower()

            # INTRO SCREEN
            if state == "INTRO":

                if key == 'y':
                    state = "RULES"
                    rule_index = 0

                elif key == 'n':
                    state = "ASK_DIFF"


            # RULES SCREEN
            elif state == "RULES":

                if key == 'y':

                    rule_index += 1

                    if rule_index >= len(RULES_STEPS):
                        state = "ASK_DIFF"

                elif key == 'n':
                    state = "ASK_DIFF"


            # DIFFICULTY SCREEN
            elif state == "ASK_DIFF":

                if key == 'y':
                    state = "PICK_DIFF"

                elif key == 'n':

                    secret_word = pick_word('random')
                    state = "PLAYING"


            # PICK DIFFICULTY
            elif state == "PICK_DIFF":

                if key in ['1', '2', '3']:

                    secret_word = pick_word(key)
                    state = "PLAYING"


            # GAMEPLAY
            elif state == "PLAYING":

                if event.key == pygame.K_BACKSPACE:

                    current_guess = current_guess[:-1]

                elif event.key == pygame.K_RETURN:

                    if len(current_guess) != 5:

                        status_msg = "Enter exactly 5 letters!"

                    else:

                        feedback = evaluate_guess(
                            current_guess, secret_word
                        )

                        history.append(
                            (current_guess, feedback)
                        )

                        if current_guess == secret_word:

                            won = True
                            state = "GAME_OVER"

                        elif len(history) == 6:

                            won = False
                            state = "GAME_OVER"

                        current_guess = ""

                        if state == "PLAYING":
                            status_msg = "Keep guessing!"

                elif len(current_guess) < 5 and key.isalpha():

                    current_guess += key


            # GAME OVER
            elif state == "GAME_OVER":

                if key == 'r':

                    attempts = 6
                    current_guess = ""
                    history = []
                    status_msg = ""
                    won = False

                    state = "ASK_DIFF"


    # --------------------------------------
    # DRAWING
    # --------------------------------------

    screen.fill(BACKGROUND)


    # INTRO
    if state == "INTRO":

        draw_centered("WORDLE", 150, GREEN, big_font)

        draw_centered(
            "Welcome to Wordle!", 230
        )

        draw_centered(
            "Would you like to see the rules? (Y/N)", 310
        )


    # RULES
    elif state == "RULES":

        draw_centered(
            "HOW TO PLAY", 100, GREEN, big_font
        )

        draw_centered(
            f"Rule {rule_index + 1}/{len(RULES_STEPS)}",
            220, YELLOW
        )

        draw_centered(
            RULES_STEPS[rule_index], 290
        )

        draw_centered(
            "Press Y to continue or N to skip", 380
        )


    # ASK DIFFICULTY
    elif state == "ASK_DIFF":

        draw_centered(
            "WORDLE", 130, GREEN, big_font
        )

        draw_centered(
            "Choose a difficulty?", 250
        )

        draw_centered(
            "Press Y for yes or N for random", 320
        )


    # PICK DIFFICULTY
    elif state == "PICK_DIFF":

        draw_centered(
            "SELECT DIFFICULTY", 120, GREEN, big_font
        )

        draw_centered("1 - Easy", 250)
        draw_centered("2 - Medium", 310)
        draw_centered("3 - Hard", 370)


    # GAMEPLAY
    elif state == "PLAYING":

        draw_centered(
            "WORDLE", 35, GREEN, big_font
        )

        draw_centered(
            f"Attempts remaining: {6 - len(history)}",
            100
        )

        draw_grid(history, current_guess)

        draw_centered(
            status_msg, 625, YELLOW, small_font
        )

        draw_centered(
            "Type your guess and press ENTER",
            660, LIGHT_GREY, small_font
        )


    # GAME OVER
    elif state == "GAME_OVER":

        draw_centered(
            "WORDLE", 35, GREEN, big_font
        )

        draw_grid(history, "")

        if won:

            draw_centered(
                "YOU WIN!", 590, GREEN, big_font
            )

        else:

            draw_centered(
                "GAME OVER!", 590, YELLOW, big_font
            )

            draw_centered(
                f"The word was: {secret_word.upper()}",
                635
            )

        draw_centered(
            "Press R to play again", 675, WHITE, small_font
        )


    pygame.display.flip()

    clock.tick(60)


# ==========================================
# 7. QUIT
# ==========================================

pygame.quit()
