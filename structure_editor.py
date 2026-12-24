import pygame
import json
import os
import copy

MAX_SIZE = 16
CELL_SIZE = 30
AUTOSAVE_INTERVAL = 15000
FILE_PATH = os.path.join(os.path.dirname(__file__), 'structures.json')

BG_COLOR = (32, 34, 39)
PANEL_COLOR = (44, 47, 54)
BTN_COLOR = (65, 70, 80)
BTN_HOVER = (85, 92, 105)
BTN_ACTIVE = (70, 130, 180)
BTN_SAVE = (46, 139, 87)
BTN_DEL = (178, 34, 34)
INPUT_BG = (24, 26, 30)
TEXT_COLOR = (240, 240, 240)
GRID_LINE = (195, 195, 195)

BLOCKS = {
    0: ("Проход", (255, 255, 255), "0: Пустой пол — свободное место для движения игрока"),
    1: ("Стена", (0, 0, 0), "1: Непроходимая стена лабиринта"),
    2: ("Выход", (46, 204, 113), "2: Выход / портал — точка перехода или завершения"),
    3: ("Ключ", (241, 196, 15), "3: Ключ — предмет, открывающий запертую дверь"),
    4: ("Дверь", (160, 82, 45), "4: Запертая дверь — требует ключ для прохода"),
    5: ("Декор", (127, 140, 141), "6: Декор — атмосфера, не мешает ходить"),
}

pygame.init()
pygame.font.init()
font = pygame.font.SysFont("Arial", 15)
font_bold = pygame.font.SysFont("Arial", 15, bold=True)

def load_structures():
    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                if isinstance(data, dict) and data:
                    return data
            except json.JSONDecodeError:
                pass
    return {"structure_1": [[0 for _ in range(6)] for _ in range(6)]}

def save_to_disk(data):
    with open(FILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

structures = load_structures()
current_name = list(structures.keys())[0]
input_name = current_name
input_active = False

grid = copy.deepcopy(structures[current_name])
height = len(grid)
width = len(grid[0]) if height > 0 else 6

selected_block = 1
unsaved_changes = False
last_save_time = pygame.time.get_ticks()
status_message = "Готов к работе"

class Button:
    def __init__(self, x, y, w, h, text, color=BTN_COLOR):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color

    def draw(self, surface, active=False):
        mouse_pos = pygame.mouse.get_pos()
        if active:
            c = BTN_ACTIVE
        elif self.rect.collidepoint(mouse_pos):
            c = BTN_HOVER
        else:
            c = self.color
        pygame.draw.rect(surface, c, self.rect, border_radius=5)
        txt_surf = font_bold.render(self.text, True, TEXT_COLOR)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)

def apply_rename():
    global current_name, input_name, unsaved_changes, status_message
    clean_name = input_name.strip()
    if not clean_name:
        input_name = current_name
        return
    if clean_name != current_name:
        if clean_name in structures:
            status_message = f"Ошибка: имя '{clean_name}' уже занято!"
            input_name = current_name
        else:
            structures[clean_name] = structures.pop(current_name)
            current_name = clean_name
            unsaved_changes = True
            status_message = f"Переименовано в '{current_name}'"

def save_current(auto=False):
    global unsaved_changes, last_save_time, status_message
    if not auto:
        apply_rename()
    structures[current_name] = copy.deepcopy(grid)
    save_to_disk(structures)
    unsaved_changes = False
    last_save_time = pygame.time.get_ticks()
    prefix = "Автосохранение" if auto else "Сохранено"
    status_message = f"{prefix}: '{current_name}'"

def switch_structure(name):
    global current_name, input_name, grid, width, height, unsaved_changes, status_message
    if unsaved_changes:
        save_current(auto=True)
    current_name = name
    input_name = name
    grid = copy.deepcopy(structures[name])
    height = len(grid)
    width = len(grid[0])
    unsaved_changes = False
    status_message = f"Открыта структура: '{name}'"

def resize_grid(new_w, new_h):
    global width, height, grid, unsaved_changes
    new_w = max(2, min(MAX_SIZE, new_w))
    new_h = max(2, min(MAX_SIZE, new_h))
    if new_w == width and new_h == height:
        return
    new_grid = [[0 for _ in range(new_w)] for _ in range(new_h)]
    for y in range(min(height, new_h)):
        for x in range(min(width, new_w)):
            new_grid[y][x] = grid[y][x]
    width, height = new_w, new_h
    grid = new_grid
    unsaved_changes = True

SCREEN_W = 920
SCREEN_H = 695
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Maze Structure Editor v2.1")
clock = pygame.time.Clock()

CANVAS_X = 20
CANVAS_Y = 95
SIDEBAR_X = 670

name_input_rect = pygame.Rect(70, 14, 270, 30)
btn_save = Button(355, 14, 115, 30, "Сохранить", color=BTN_SAVE)
btn_clear = Button(480, 14, 110, 30, "Очистить")

btn_w_minus = Button(95, 52, 28, 28, "-")
btn_w_plus = Button(160, 52, 28, 28, "+")
btn_h_minus = Button(275, 52, 28, 28, "-")
btn_h_plus = Button(340, 52, 28, 28, "+")

btn_new = Button(SIDEBAR_X, 52, 105, 30, "+ Новая", color=BTN_ACTIVE)
btn_del = Button(SIDEBAR_X + 115, 52, 105, 30, "Удалить", color=BTN_DEL)

scroll_offset = 0
running = True

while running:
    current_time = pygame.time.get_ticks()

    if unsaved_changes and (current_time - last_save_time >= AUTOSAVE_INTERVAL):
        save_current(auto=True)

    screen.fill(BG_COLOR)

    struct_keys = list(structures.keys())
    struct_buttons = []
    visible_items = 15
    for i, key in enumerate(struct_keys[scroll_offset:scroll_offset + visible_items]):
        btn = Button(SIDEBAR_X, 95 + i * 35, 220, 31, key)
        struct_buttons.append((key, btn))

    palette_buttons = []
    for idx, (b_id, (b_name, b_color, _)) in enumerate(BLOCKS.items()):
        bx = 20 + idx * 124
        by = 590
        palette_buttons.append((b_id, pygame.Rect(bx, by, 116, 34), b_name, b_color))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            if unsaved_changes:
                save_current(auto=True)
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if name_input_rect.collidepoint(event.pos):
                input_active = True
            else:
                if input_active:
                    apply_rename()
                input_active = False

            for b_id, rect, _, _ in palette_buttons:
                if rect.collidepoint(event.pos):
                    selected_block = b_id

        elif event.type == pygame.MOUSEWHEEL:
            mx, my = pygame.mouse.get_pos()
            if mx >= SIDEBAR_X - 15:
                scroll_offset = max(0, min(max(0, len(struct_keys) - visible_items), scroll_offset - event.y))

        elif event.type == pygame.KEYDOWN:
            if input_active:
                if event.key == pygame.K_RETURN:
                    apply_rename()
                    input_active = False
                elif event.key == pygame.K_ESCAPE:
                    input_name = current_name
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    input_name = input_name[:-1]
                else:
                    if len(input_name) < 24 and event.unicode.isprintable():
                        input_name += event.unicode
            else:
                if event.key == pygame.K_s:
                    save_current(auto=False)
                elif event.key == pygame.K_c:
                    grid = [[0 for _ in range(width)] for _ in range(height)]
                    unsaved_changes = True
                    status_message = "Холст очищен"

        if btn_w_minus.is_clicked(event):
            resize_grid(width - 1, height)
        elif btn_w_plus.is_clicked(event):
            resize_grid(width + 1, height)
        elif btn_h_minus.is_clicked(event):
            resize_grid(width, height - 1)
        elif btn_h_plus.is_clicked(event):
            resize_grid(width, height + 1)
        elif btn_clear.is_clicked(event):
            grid = [[0 for _ in range(width)] for _ in range(height)]
            unsaved_changes = True
            status_message = "Холст очищен"
        elif btn_save.is_clicked(event):
            save_current(auto=False)

        elif btn_new.is_clicked(event):
            if unsaved_changes:
                save_current(auto=True)
            idx = len(structures) + 1
            while f"structure_{idx}" in structures:
                idx += 1
            new_name = f"structure_{idx}"
            structures[new_name] = [[0 for _ in range(6)] for _ in range(6)]
            save_to_disk(structures)
            switch_structure(new_name)
            status_message = f"Создана новая: '{new_name}'"

        elif btn_del.is_clicked(event):
            if len(structures) > 1:
                del structures[current_name]
                save_to_disk(structures)
                next_name = list(structures.keys())[0]
                unsaved_changes = False
                switch_structure(next_name)
                status_message = "Структура удалена"
            else:
                status_message = "Нельзя удалить последнюю структуру!"

        for key, btn in struct_buttons:
            if btn.is_clicked(event) and key != current_name:
                switch_structure(key)

    mouse_buttons = pygame.mouse.get_pressed()
    if mouse_buttons[0] or mouse_buttons[2]:
        mx, my = pygame.mouse.get_pos()
        gx = (mx - CANVAS_X) // CELL_SIZE
        gy = (my - CANVAS_Y) // CELL_SIZE
        if 0 <= gx < width and 0 <= gy < height:
            new_val = selected_block if mouse_buttons[0] else 0
            if grid[gy][gx] != new_val:
                grid[gy][gx] = new_val
                unsaved_changes = True

    screen.blit(font_bold.render("Имя:", True, TEXT_COLOR), (20, 20))
    border_c = BTN_ACTIVE if input_active else (100, 105, 115)
    pygame.draw.rect(screen, INPUT_BG, name_input_rect, border_radius=5)
    pygame.draw.rect(screen, border_c, name_input_rect, 2, border_radius=5)
    cursor = "|" if input_active and (current_time // 500) % 2 == 0 else ""
    screen.blit(font_bold.render(input_name + cursor, True, TEXT_COLOR), (name_input_rect.x + 8, name_input_rect.y + 6))
    btn_save.draw(screen)
    btn_clear.draw(screen)

    screen.blit(font_bold.render("Ширина:", True, TEXT_COLOR), (20, 57))
    btn_w_minus.draw(screen)
    screen.blit(font_bold.render(f"{width:2d}", True, TEXT_COLOR), (132, 57))
    btn_w_plus.draw(screen)

    screen.blit(font_bold.render("Высота:", True, TEXT_COLOR), (205, 57))
    btn_h_minus.draw(screen)
    screen.blit(font_bold.render(f"{height:2d}", True, TEXT_COLOR), (312, 57))
    btn_h_plus.draw(screen)

    canvas_bg = pygame.Rect(CANVAS_X - 2, CANVAS_Y - 2, width * CELL_SIZE + 4, height * CELL_SIZE + 4)
    pygame.draw.rect(screen, (110, 110, 110), canvas_bg)
    for y in range(height):
        for x in range(width):
            rect = pygame.Rect(CANVAS_X + x * CELL_SIZE, CANVAS_Y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            val = grid[y][x]
            cell_color = BLOCKS.get(val, BLOCKS[0])[1]
            pygame.draw.rect(screen, cell_color, rect)
            pygame.draw.rect(screen, GRID_LINE, rect, 1)
            if val >= 2:
                num_surf = font_bold.render(str(val), True, (255, 255, 255))
                screen.blit(num_surf, num_surf.get_rect(center=rect.center))

    for b_id, rect, b_name, b_color in palette_buttons:
        is_sel = (b_id == selected_block)
        pygame.draw.rect(screen, PANEL_COLOR if not is_sel else BTN_ACTIVE, rect, border_radius=5)
        if is_sel:
            pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=5)
        swatch = pygame.Rect(rect.x + 8, rect.y + 8, 18, 18)
        pygame.draw.rect(screen, b_color, swatch, border_radius=3)
        pygame.draw.rect(screen, (160, 160, 160), swatch, 1, border_radius=3)
        lbl = font_bold.render(b_name, True, TEXT_COLOR)
        screen.blit(lbl, (rect.x + 34, rect.y + 8))

    desc_text = BLOCKS[selected_block][2]
    screen.blit(font_bold.render(desc_text, True, (220, 220, 170)), (20, 632))

    pygame.draw.rect(screen, PANEL_COLOR, (SIDEBAR_X - 10, 14, 240, 535), border_radius=8)
    screen.blit(font_bold.render(f"Структуры ({len(struct_keys)}):", True, TEXT_COLOR), (SIDEBAR_X, 22))
    btn_new.draw(screen)
    btn_del.draw(screen)
    for key, btn in struct_buttons:
        btn.draw(screen, active=(key == current_name))

    time_left = max(0, (AUTOSAVE_INTERVAL - (current_time - last_save_time)) // 1000)
    auto_text = f"Автосохранение через {time_left}с..." if unsaved_changes else "Все изменения сохранены"
    footer_text = f"{status_message}   |   ЛКМ: поставить блок / ПКМ: стереть в проход   |   {auto_text}"
    screen.blit(font.render(footer_text, True, (160, 215, 160)), (20, SCREEN_H - 28))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()