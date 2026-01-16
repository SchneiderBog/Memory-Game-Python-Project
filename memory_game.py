import pygame
import random
import sys
import os

# --- INITIALIZARE GLOBALA ---
pygame.init()
pygame.mixer.init()

# Constante
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 750
cols, rows = 4, 4
CARD_WIDTH = 100
CARD_HEIGHT = 100
GAP = 20
TOTAL_TIME = 60

# Culori
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (220, 220, 220)
BLUE = (65, 105, 225)
CYAN = (66, 233, 255)
GREEN = (34, 139, 34)
RED = (220, 20, 60)
PINK = (255, 107, 198)
TEXT_COLOR = (50, 50, 50)
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER = (100, 149, 237)
INPUT_BOX_COLOR = (255, 255, 255)
INPUT_BORDER = (0, 0, 0)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(
    "Animal Memory Game")
clock = pygame.time.Clock()

# Fonturi
font_mare = pygame.font.SysFont("arial", 50, bold=True)
font_mediu = pygame.font.SysFont("arial", 36)
font_mic = pygame.font.SysFont("arial", 24)

# --- INCARCARE IMAGINE DE FUNDAL ---
background_img = None
try:
    if os.path.exists("background_image.png"):
        loaded_bg = pygame.image.load("background_image.png")
        background_img = pygame.transform.scale(
            loaded_bg, (SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
    else:
        print("Atentie: 'background_image.png' lipseste. Se va folosi fundal gri.")
except Exception as e:
    print(f"Eroare la incarcarea imaginii de fundal: {e}")


def deseneaza_fundal():
    if background_img:
        screen.blit(background_img, (0, 0))
    else:
        screen.fill(GRAY)


# --- MUZICA DE FUNDAL ---
music_on = True
try:
    if os.path.exists("background.mp3"):
        pygame.mixer.music.load("background.mp3")
        pygame.mixer.music.set_volume(0.2)
        pygame.mixer.music.play(-1)
    else:
        print("Atentie: background.mp3 lipseste.")
except Exception as e:
    print(f"Eroare muzica: {e}")

# --- GESTIONARE SCORURI ---
FISIER_SCORURI = "scoruri_nume.txt"


def salveaza_scor(nume, scor_nou):
    if scor_nou <= 0:
        return
    nume = nume.replace(",", "")
    if not nume:
        nume = "Anonim"
    scoruri = citeste_scoruri()
    scoruri.append((nume, scor_nou))
    scoruri.sort(key=lambda x: x[1], reverse=True)
    scoruri = scoruri[:5]
    with open(FISIER_SCORURI, "w") as f:
        for intrare in scoruri:
            f.write(f"{intrare[0]},{intrare[1]}\n")


def citeste_scoruri():
    if not os.path.exists(FISIER_SCORURI):
        return []
    lista_scoruri = []
    try:
        with open(FISIER_SCORURI, "r") as f:
            lines = f.readlines()
            for line in lines:
                parts = line.strip().split(',')
                if len(parts) == 2 and parts[1].isdigit():
                    lista_scoruri.append((parts[0], int(parts[1])))
    except:
        return []
    return lista_scoruri

# --- CLASA BUTON ---


class Button:
    def __init__(self, text, x, y, width, height, action=None):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.action = action
        self.color = BUTTON_COLOR

    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        self.color = BUTTON_HOVER if self.rect.collidepoint(
            mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(surface, self.color, self.rect, border_radius=12)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=12)
        text_surf = font_mediu.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def check_click(self):
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos):
            if self.action:
                self.action()
            return True
        return False

# --- CLASA PENTRU INPUT NUME ---


class InputBox:
    def __init__(self, x, y, w, h, font):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = INPUT_BORDER
        self.text = ""
        self.font = font
        self.active = True

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                return "SUBMIT"
            else:
                if len(self.text) < 10 and event.unicode.isalnum():
                    self.text += event.unicode
        return None

    def draw(self, screen):
        pygame.draw.rect(screen, INPUT_BOX_COLOR, self.rect)
        pygame.draw.rect(screen, self.color, self.rect, 2)
        txt_surface = self.font.render(self.text, True, BLACK)
        screen.blit(txt_surface, (self.rect.x + 5, self.rect.y + 5))

# --- CLASE JOC ---


class Card:
    def __init__(self, value, x, y, font, image=None):
        self.value = value
        self.rect = pygame.Rect(x, y, CARD_WIDTH, CARD_HEIGHT)
        self.is_visible = False
        self.is_matched = False
        self.font = font
        self.image = image

    def draw(self, surface):
        if self.is_visible or self.is_matched:
            pygame.draw.rect(surface, WHITE, self.rect)
            pygame.draw.rect(surface, BLUE, self.rect, 3)
            if self.is_matched:
                pygame.draw.rect(surface, (200, 255, 200), self.rect)
                pygame.draw.rect(surface, GREEN, self.rect, 3)

            if self.image:
                img_rect = self.image.get_rect(center=self.rect.center)
                surface.blit(self.image, img_rect)
            else:
                text = self.font.render(str(self.value), True, BLACK)
                text_rect = text.get_rect(center=self.rect.center)
                surface.blit(text, text_rect)
        else:
            pygame.draw.rect(surface, BLUE, self.rect)


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 80)
        self.ui_font = pygame.font.Font(None, 36)
        self.running = True
        self.cards = []
        self.first_card = None
        self.second_card = None
        self.block_input = False
        self.score = 0
        self.moves = 0
        self.pairs_found = 0
        self.game_over = False
        self.win = False
        self.start_ticks = pygame.time.get_ticks()
        self.time_left = TOTAL_TIME
        self.input_box = InputBox(
            SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 80, 200, 50, self.ui_font)

        self.sound_success = None
        self.sound_fail = None
        try:
            if os.path.exists("success.wav"):
                self.sound_success = pygame.mixer.Sound("success.wav")
                self.sound_success.set_volume(0.5)
            if os.path.exists("wrong.wav"):
                self.sound_fail = pygame.mixer.Sound("wrong.wav")
                self.sound_fail.set_volume(0.5)
        except Exception as e:
            print(f"Eroare SFX: {e}")

        self.loaded_images = {}
        self.load_images()
        self.generate_board()

    def load_images(self):
        for i in range(1, 9):
            img = None
            path_png = f"{i}.png"
            path_jpg = f"{i}.jpg"
            final_path = None
            if os.path.exists(path_png):
                final_path = path_png
            elif os.path.exists(path_jpg):
                final_path = path_jpg

            if final_path:
                try:
                    loaded_img = pygame.image.load(final_path)
                    img = pygame.transform.scale(
                        loaded_img, (CARD_WIDTH - 20, CARD_HEIGHT - 20))
                    self.loaded_images[i] = img
                except Exception as e:
                    print(f"Eroare la incarcarea imaginii {final_path}: {e}")
                    self.loaded_images[i] = None
            else:
                self.loaded_images[i] = None

    def generate_board(self):
        board_height = rows * (CARD_HEIGHT + GAP)
        start_y_offset = 80
        start_x = (SCREEN_WIDTH - (cols * (CARD_WIDTH + GAP))) // 2 + GAP // 2
        start_y = (SCREEN_HEIGHT - start_y_offset -
                   board_height) // 2 + start_y_offset + GAP // 2
        values = list(range(1, 9)) * 2
        random.shuffle(values)
        for i in range(rows):
            for j in range(cols):
                x = start_x + j * (CARD_WIDTH + GAP)
                y = start_y + i * (CARD_HEIGHT + GAP)
                val = values.pop()
                img = self.loaded_images.get(val)
                self.cards.append(Card(val, x, y, self.font, img))

    def update_timer(self):
        if not self.game_over:
            seconds_passed = (pygame.time.get_ticks() -
                              self.start_ticks) / 1000
            self.time_left = TOTAL_TIME - seconds_passed
            if self.time_left <= 0:
                self.time_left = 0
                self.game_over = True
                self.win = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return "EXIT"
            if self.game_over and self.win:
                res = self.input_box.handle_event(event)
                if res == "SUBMIT":
                    return "DONE"
            elif event.type == pygame.MOUSEBUTTONDOWN and not self.block_input and not self.game_over:
                self.handle_click(pygame.mouse.get_pos())
            elif self.game_over and not self.win:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    return "DONE_LOST"
        return None

    def handle_click(self, pos):
        for card in self.cards:
            if card.rect.collidepoint(pos) and not card.is_visible and not card.is_matched:
                card.is_visible = True
                if self.first_card is None:
                    self.first_card = card
                else:
                    self.second_card = card
                    self.block_input = True

    def check_matches(self):
        if self.first_card and self.second_card:
            self.draw()
            pygame.display.flip()
            pygame.time.wait(500)
            self.moves += 1
            if self.first_card.value == self.second_card.value:
                self.first_card.is_matched = True
                self.second_card.is_matched = True
                self.score += 100
                self.pairs_found += 1
                if self.sound_success:
                    self.sound_success.play()
                if self.pairs_found == 8:
                    self.game_over = True
                    self.win = True
                    time_bonus = int(self.time_left * 10)
                    self.score += time_bonus
            else:
                self.first_card.is_visible = False
                self.second_card.is_visible = False
                self.score = max(0, self.score - 10)
                if self.sound_fail:
                    self.sound_fail.play()
            self.first_card = None
            self.second_card = None
            self.block_input = False

    def draw_ui(self):
        score_text = self.ui_font.render(
            f"Scor: {int(self.score)}", True, TEXT_COLOR)
        self.screen.blit(score_text, (20, 20))
        color_time = RED if self.time_left < 10 else TEXT_COLOR
        timer_text = self.ui_font.render(
            f"Timp: {int(self.time_left)}s", True, color_time)
        timer_rect = timer_text.get_rect(center=(SCREEN_WIDTH // 2, 35))
        self.screen.blit(timer_text, timer_rect)
        moves_text = self.ui_font.render(
            f"Mutări: {self.moves}", True, TEXT_COLOR)
        moves_rect = moves_text.get_rect(topright=(SCREEN_WIDTH - 20, 20))
        self.screen.blit(moves_text, moves_rect)
        pygame.draw.line(self.screen, TEXT_COLOR,
                         (0, 70), (SCREEN_WIDTH, 70), 2)

    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(220)
        overlay.fill(WHITE)
        self.screen.blit(overlay, (0, 0))
        if self.win:
            msg = "FELICITĂRI!"
            col = GREEN
            info = "Introdu numele și apasă ENTER:"
        else:
            msg = "TIMP EXPIRAT!"
            col = RED
            info = "Click oriunde pentru a ieși."
        text = self.font.render(msg, True, col)
        rect = text.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(text, rect)
        score_msg = self.ui_font.render(
            f"Scor Final: {int(self.score)}", True, BLACK)
        score_rect = score_msg.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
        self.screen.blit(score_msg, score_rect)
        if self.win:
            info_txt = font_mic.render(info, True, BLACK)
            screen.blit(info_txt, (SCREEN_WIDTH//2 -
                        info_txt.get_width()//2, SCREEN_HEIGHT//2 + 50))
            self.input_box.draw(self.screen)
        else:
            info_txt = font_mic.render(info, True, BLACK)
            screen.blit(info_txt, (SCREEN_WIDTH//2 -
                        info_txt.get_width()//2, SCREEN_HEIGHT//2 + 80))

    def draw(self):
        deseneaza_fundal()
        self.draw_ui()
        for card in self.cards:
            card.draw(self.screen)
        if self.game_over:
            self.draw_game_over()

    def run(self):
        while self.running:
            res = self.handle_events()
            if res == "EXIT":
                return "EXIT"
            if res == "DONE_LOST":
                return None
            if res == "DONE":
                return (self.input_box.text, self.score)
            self.update_timer()
            if not self.game_over:
                self.check_matches()
            self.draw()
            pygame.display.flip()
            clock.tick(60)


# --- MENIU SI BUTOANE ---
current_state = "MENU"


def start_game_action():
    global current_state
    current_state = "GAME"


def show_leaderboard_action():
    global current_state
    current_state = "LEADERBOARD"


def exit_action():
    pygame.quit()
    sys.exit()


def back_to_menu_action():
    global current_state
    current_state = "MENU"


def toggle_music_action():
    global music_on
    music_on = not music_on
    if music_on:
        pygame.mixer.music.unpause()
        btn_music.text = "MUZICA: ON"
    else:
        pygame.mixer.music.pause()
        btn_music.text = "MUZICA: OFF"


btn_play = Button("START JOC", SCREEN_WIDTH//2 - 100,
                  230, 200, 60, start_game_action)
btn_lead = Button("LEADERBOARD", SCREEN_WIDTH//2 - 100,
                  310, 200, 60, show_leaderboard_action)
btn_music = Button("MUZICA: ON", SCREEN_WIDTH//2 - 100,
                   390, 200, 60, toggle_music_action)
btn_exit = Button("IESIRE", SCREEN_WIDTH//2 - 100, 470, 200, 60, exit_action)
btn_back = Button("INAPOI", 50, SCREEN_HEIGHT -
                  80, 120, 50, back_to_menu_action)


def draw_main_menu():

    deseneaza_fundal()
    title = font_mare.render("ANIMAL MEMORY GAME", True, PINK)
    screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
    btn_play.draw(screen)
    btn_lead.draw(screen)
    btn_music.draw(screen)
    btn_exit.draw(screen)


def draw_leaderboard():

    deseneaza_fundal()
    title = font_mare.render("TOP JUCATORI", True, GREEN)
    screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 50))
    scoruri = citeste_scoruri()
    header = font_mediu.render("Nume          Scor", True, BLACK)
    screen.blit(header, (SCREEN_WIDTH//2 - 100, 130))
    pygame.draw.line(screen, BLACK, (SCREEN_WIDTH//2 - 120,
                     160), (SCREEN_WIDTH//2 + 120, 160), 2)
    y = 180
    if not scoruri:
        txt = font_mediu.render("Niciun scor salvat.", True, BLACK)
        screen.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, y))
    else:
        for idx, (nume, puncte) in enumerate(scoruri):
            text_str = f"{idx+1}. {nume}"
            score_str = f"{puncte}"
            txt_nume = font_mic.render(text_str, True, BLACK)
            txt_scor = font_mic.render(score_str, True, BLUE)
            screen.blit(txt_nume, (SCREEN_WIDTH//2 - 100, y))
            screen.blit(txt_scor, (SCREEN_WIDTH//2 + 80, y))
            y += 40
    btn_back.draw(screen)


while True:
    if current_state == "MENU":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                btn_play.check_click()
                btn_lead.check_click()
                btn_music.check_click()
                btn_exit.check_click()
        draw_main_menu()
        pygame.display.flip()
    elif current_state == "LEADERBOARD":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                btn_back.check_click()
        draw_leaderboard()
        pygame.display.flip()
    elif current_state == "GAME":
        game_instance = Game(screen)
        result = game_instance.run()
        if result == "EXIT":
            break
        if isinstance(result, tuple):
            nume_jucator, scor_jucator = result
            salveaza_scor(nume_jucator, scor_jucator)
        current_state = "MENU"
    clock.tick(60)
