import sys
import subprocess
import time
import json
import os

try:
    import pygame
except ImportError:
    print("Warning: Pygame not found. Trying to install pygame-ce via pip...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame-ce"])
        import pygame
        print("Success: pygame-ce installed! Starting the game...")
    except Exception:
        print("ERROR[0]: import pygame failed after pip install")
        print("Не удалось автоматически установить pygame-ce. Пожалуйста, выполните 'pip install pygame-ce' вручную.")
        time.sleep(5)
        sys.exit(1)

class Random:
    def __init__(self, seed=None):
        self.state = seed if seed is not None else int(str(time.time()).replace('.', '')[-6:])
        self.tick = 0

    def random(self):
        a = 1664525
        c = 1013904223
        m = 2**32
        self.state = ((a * self.state + c) ^ self.tick) % m
        self.tick = (self.tick + (self.state >> 1)) % m

        return self.state / m

    def shuffle(self, lst):
        for i in range(len(lst) - 1, 0, -1):
            j = int(self.random() * (i + 1))
            lst[i], lst[j] = lst[j], lst[i]

    def choice(self, seq):
        if not seq:
            raise IndexError("Cannot choose from an empty sequence")
        index = int(self.random() * len(seq))
        return seq[index]

    def randint(self, a, b):
        return a + int(self.random() * (b - a + 1))

def move_towards(current, target, step):
    if current < target:
        if step <= 0:
            return current
        return min(current + step, target)
    elif current > target:
        if step <= 0:
            return current
        return max(current - step, target)
    return current

def win():
    screen.fill((15, 20, 35))

    title_font = pygame.font.SysFont("Arial", 72, bold=True)
    subtitle_font = pygame.font.SysFont("Arial", 30)

    title = title_font.render("YOU WIN!", True, (46, 204, 113))
    subtitle = subtitle_font.render("You escaped the maze!", True, (255, 255, 255))

    screen.blit(
        title,
        (SCREEN_SIZE // 2 - title.get_width() // 2,
         SCREEN_SIZE // 2 - title.get_height()),
    )

    screen.blit(
        subtitle,
        (SCREEN_SIZE // 2 - subtitle.get_width() // 2,
         SCREEN_SIZE // 2 + 10),
    )

    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                waiting = False
            elif event.type == pygame.KEYDOWN:
                waiting = False

        clock.tick(30)

    pygame.quit()
    sys.exit()
SETUP_MODE = True

UNVISIBLE_WALL_CHANCE = 0.01
DEBUG_MODE = False
CHUNK_SIZE = 16
TILE_SIZE = 36
STRUCTURE_SPAWN_CHANCE = 0.02
CAN_SEE_BLOCKS = 12
SCREEN_SIZE = CAN_SEE_BLOCKS * TILE_SIZE * 2
STRUCTURES_DIR = os.path.join(os.path.dirname(__file__), 'structures.json')
TILESET_DIR = os.path.join(os.path.dirname(__file__), 'tileset.png')
MAX_OPTIMIZATION = False
seed = int(str(time.time()).replace('.', '')[-6:])

if SETUP_MODE:
    import tkinter as tk
    from tkinter import simpledialog, filedialog, messagebox

    class GameSettingsDialog(simpledialog.Dialog):
        def body(self, master):
            self.title("Настройки генерации")

            tk.Label(master, text="MAX_OPTIMIZATION:").grid(row=0, column=0, sticky="w", pady=4)
            self.var_max_opt = tk.BooleanVar(value=MAX_OPTIMIZATION)
            tk.Checkbutton(master, text="Включить", variable=self.var_max_opt).grid(row=0, column=1, sticky="w")

            tk.Label(master, text="DEBUG_MODE:").grid(row=1, column=0, sticky="w", pady=4)
            self.var_debug = tk.BooleanVar(value=DEBUG_MODE)
            tk.Checkbutton(master, text="Включить", variable=self.var_debug).grid(row=1, column=1, sticky="w")

            tk.Label(master, text="CAN_SEE_BLOCKS (4–14):").grid(row=2, column=0, sticky="w", pady=4)
            self.spin_see_blocks = tk.Spinbox(master, from_=4, to=14, width=10)
            self.spin_see_blocks.delete(0, "end")
            self.spin_see_blocks.insert(0, str(CAN_SEE_BLOCKS))
            self.spin_see_blocks.grid(row=2, column=1, sticky="w")

            tk.Label(master, text="TILE_SIZE (10–36):").grid(row=3, column=0, sticky="w", pady=4)
            self.spin_tile_size = tk.Spinbox(master, from_=10, to=36, width=10)
            self.spin_tile_size.delete(0, "end")
            self.spin_tile_size.insert(0, str(TILE_SIZE))
            self.spin_tile_size.grid(row=3, column=1, sticky="w")

            tk.Label(master, text="CHUNK_SIZE (чётное 6–26):").grid(row=4, column=0, sticky="w", pady=4)
            self.spin_chunk_size = tk.Spinbox(master, from_=6, to=26, increment=2, width=10)
            self.spin_chunk_size.delete(0, "end")
            self.spin_chunk_size.insert(0, str(CHUNK_SIZE))
            self.spin_chunk_size.grid(row=4, column=1, sticky="w")

            tk.Label(master, text="SEED (целое число):").grid(row=5, column=0, sticky="w", pady=4)
            self.entry_seed = tk.Entry(master, width=28)
            self.entry_seed.insert(0, str(seed))
            self.entry_seed.grid(row=5, column=1, sticky="w")

            tk.Label(master, text="STRUCTURE_SPAWN_CHANCE (0–1):").grid(row=6, column=0, sticky="w", pady=4)
            self.entry_chance = tk.Entry(master, width=28)
            self.entry_chance.insert(0, str(STRUCTURE_SPAWN_CHANCE))
            self.entry_chance.grid(row=6, column=1, sticky="w")

            tk.Label(master, text="UNVISIBLE_WALL_CHANCE (0–1):").grid(row=7, column=0, sticky="w", pady=4)
            self.entry_unvisible_chance = tk.Entry(master, width=28)
            self.entry_unvisible_chance.insert(0, str(UNVISIBLE_WALL_CHANCE))
            self.entry_unvisible_chance.grid(row=7, column=1, sticky="w")

            tk.Label(master, text="STRUCTURES_DIR:").grid(row=8, column=0, sticky="w", pady=4)
            dir_frame = tk.Frame(master)
            dir_frame.grid(row=8, column=1, sticky="w")

            self.entry_dir = tk.Entry(dir_frame, width=28)
            self.entry_dir.insert(0, os.path.abspath(STRUCTURES_DIR))
            self.entry_dir.pack(side="left")
            tk.Button(dir_frame, text="Обзор...", command=self._browse_file).pack(side="left", padx=(4, 0))

            tk.Label(master, text="TILESET_DIR:").grid(row=9, column=0, sticky="w", pady=4)
            tex_frame = tk.Frame(master)
            tex_frame.grid(row=9, column=1, sticky="w")

            self.entry_tex = tk.Entry(tex_frame, width=28)
            self.entry_tex.insert(0, os.path.abspath(TILESET_DIR))
            self.entry_tex.pack(side="left")
            tk.Button(tex_frame, text="Обзор...", command=self._browse_texture).pack(side="left", padx=(4, 0))

            return self.entry_seed

        def _browse_file(self):
            path = filedialog.askopenfilename(
                title="Выберите файл структур",
                initialdir=os.path.dirname(os.path.abspath(STRUCTURES_DIR)),
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            if path:
                self.entry_dir.delete(0, "end")
                self.entry_dir.insert(0, os.path.abspath(path))

        def _browse_texture(self):
            path = filedialog.askopenfilename(
                title="Выберите файл текстур",
                initialdir=os.path.dirname(os.path.abspath(TILESET_DIR)),
                filetypes=[("PNG images", "*.png"), ("Image files", "*.png;*.jpg;*.bmp"), ("All files", "*.*")]
            )
            if path:
                self.entry_tex.delete(0, "end")
                self.entry_tex.insert(0, os.path.abspath(path))

        def validate(self):
            try:
                see_blocks = int(self.spin_see_blocks.get())
                if not (4 <= see_blocks <= 14):
                    raise ValueError("CAN_SEE_BLOCKS должен быть от 4 до 14.")

                tile_size = int(self.spin_tile_size.get())
                if not (10 <= tile_size <= 36):
                    raise ValueError("TILE_SIZE должен быть от 10 до 36.")

                chunk_size = int(self.spin_chunk_size.get())
                if not (6 <= chunk_size <= 26) or chunk_size % 2 != 0:
                    raise ValueError("CHUNK_SIZE должен быть чётным числом от 6 до 26.")

                if see_blocks + 1 >= chunk_size * 2:
                    raise ValueError(f"CAN_SEE_BLOCKS + 1 ({see_blocks + 1}) должно быть меньше CHUNK_SIZE * 2 ({chunk_size * 2}).")

                new_seed = int(self.entry_seed.get())

                chance = float(self.entry_chance.get().replace(",", "."))
                if not (0.0 <= chance <= 1.0):
                    raise ValueError("STRUCTURE_SPAWN_CHANCE должен быть от 0 до 1.")

                chance_unvisible = float(self.entry_unvisible_chance.get().replace(",", "."))
                if not (0.0 <= chance_unvisible <= 1.0):
                    raise ValueError("UNVISIBLE_WALL_CHANCE должен быть от 0 до 1.")

                structures_dir = self.entry_dir.get().strip()
                if not structures_dir or not os.path.isabs(structures_dir):
                    raise ValueError("Укажите корректный абсолютный путь в STRUCTURES_DIR.")

                tileset_dir = self.entry_tex.get().strip()
                if not tileset_dir or not os.path.isabs(tileset_dir):
                    raise ValueError("Укажите корректный абсолютный путь в TILESET_DIR.")

                self._validated_data = (
                    self.var_max_opt.get(),
                    self.var_debug.get(),
                    see_blocks,
                    tile_size,
                    chunk_size,
                    new_seed,
                    chance,
                    chance_unvisible,
                    structures_dir,
                    tileset_dir,
                )
                return True

            except ValueError as e:
                messagebox.showerror("Ошибка ввода", str(e), parent=self)
                return False

        def apply(self):
            self.result = self._validated_data

    root = tk.Tk()
    root.withdraw()
    dialog = GameSettingsDialog(root)
    root.destroy()

    if dialog.result is None:
        print("Запуск отменён пользователем.")
        sys.exit(0)

    (
        MAX_OPTIMIZATION,
        DEBUG_MODE,
        CAN_SEE_BLOCKS,
        TILE_SIZE,
        CHUNK_SIZE,
        seed,
        STRUCTURE_SPAWN_CHANCE,
        UNVISIBLE_WALL_CHANCE,
        STRUCTURES_DIR,
        TILESET_DIR,
    ) = dialog.result

    SCREEN_SIZE = CAN_SEE_BLOCKS * TILE_SIZE * 2
random = Random(seed=seed)

if CHUNK_SIZE <= 0:
    print("ERROR[1]: CHUNK_SIZE is not valid")
    print("CHUNK_SIZE должен быть > 0")
    exit(1)
if CHUNK_SIZE % 2 != 0:
    print("ERROR[1]: CHUNK_SIZE is not valid")
    print("CHUNK_SIZE должен быть четным")
    exit(1)
if CAN_SEE_BLOCKS+1 >= CHUNK_SIZE * 2:
    print("ERROR[1]: CAN_SEE_BLOCKS+1 is not valid")
    print("CAN_SEE_BLOCKS+1 должен быть < CHUNK_SIZE * 2")
    exit(1)
if not (10 <= TILE_SIZE <= 36):
    print("ERROR[1]: TILE_SIZE is not valid")
    print("TILE_SIZE должен быть от 10 до 36")
    exit(1)
try:
    with open(STRUCTURES_DIR, 'r') as f:
        structures_json = json.load(f)
except FileNotFoundError:
    print(f"Warning: structures.json not found in {STRUCTURES_DIR}")
    print(f"Файл structures.json не найден в {STRUCTURES_DIR}")
    structures_json = {}

class Chunk:
    def __init__(self, size, structures_json=None, exits_down = None, exits_up = None, exits_left = None, exits_right = None, can_be_unvisible=True):
        self.size = size
        self.structures_json = structures_json
        self.exits_down = set(exits_down) if exits_down else set()
        self.exits_up = set(exits_up) if exits_up else set()
        self.exits_left = set(exits_left) if exits_left else set()
        self.exits_right = set(exits_right) if exits_right else set()
        self.unvisible = random.random() < UNVISIBLE_WALL_CHANCE if can_be_unvisible else False
        self.matrix = [[6 if self.unvisible else 1 for _ in range(size)] for _ in range(size)]
    def generate_from_exits(self):
        def carve_path(x, y):
            directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
            random.shuffle(directions)
            for dx, dy in directions:
                nx, ny = x + dx * 2, y + dy * 2
                if nx < 0:
                    if len(self.exits_left) < 2 and not (y in self.exits_left) and random.random() < 0.25:
                        self.exits_left.add(y)
                    continue
                elif nx >= self.size:
                    if len(self.exits_right) < 2 and not (y in self.exits_right) and random.random() < 0.25:
                        self.exits_right.add(y)
                        self.matrix[self.size - 1][y] = 0
                    continue
                elif ny < 0:
                    if len(self.exits_up) < 2 and not (x in self.exits_up) and random.random() < 0.25:
                        self.exits_up.add(x)
                    continue
                elif ny >= self.size:
                    if len(self.exits_down) < 2 and not (x in self.exits_down) and random.random() < 0.25:
                        self.exits_down.add(x)
                        self.matrix[x][self.size - 1] = 0
                    continue
                if self.matrix[nx][ny] in [1, 6]:
                    self.matrix[nx][ny] = 0
                    self.matrix[x + dx][y + dy] = 0
                    carve_path(nx, ny)
        if self.exits_down:
            x = random.choice(list(self.exits_down))
            self.matrix[x][self.size - 1] = 0
            self.matrix[x][self.size - 2] = 0
            carve_path(x, self.size - 2)
        elif self.exits_up:
            x = random.choice(list(self.exits_up))
            self.matrix[x][0] = 0
            carve_path(x, 0)
        elif self.exits_left:
            y = random.choice(list(self.exits_left))
            self.matrix[0][y] = 0
            carve_path(0, y)
        elif self.exits_right:
            y = random.choice(list(self.exits_right))
            self.matrix[self.size - 1][y] = 0
            self.matrix[self.size - 2][y] = 0
            carve_path(self.size - 2, y)
        else:
            self.matrix[0][0] = 0
            carve_path(0, 0)
        exits_counter = len(self.exits_down) + len(self.exits_up) + len(self.exits_left) + len(self.exits_right)
        need = random.randint(2, 8)
        if not self.exits_down and exits_counter < need:
            self.exits_down.add(random.randint(0, self.size - 1)// 2 * 2)
            exits_counter += 1
        if not self.exits_up and exits_counter < need:
            self.exits_up.add(random.randint(0, self.size - 1)// 2 * 2)
            exits_counter += 1
        if not self.exits_left and exits_counter < need:
            self.exits_left.add(random.randint(0, self.size - 1)// 2 * 2)
            exits_counter += 1
        if not self.exits_right and exits_counter < need:
            self.exits_right.add(random.randint(0, self.size - 1)// 2 * 2)
            exits_counter += 1
        for exit_x in self.exits_down:
            self.matrix[exit_x][self.size - 1] = 0
        for exit_x in self.exits_up:
            self.matrix[exit_x][0] = 0
        for exit_y in self.exits_left:
            self.matrix[0][exit_y] = 0
        for exit_y in self.exits_right:
            self.matrix[self.size - 1][exit_y] = 0

    def add_structure(self, structure_name):
        size_y = len(self.structures_json[structure_name])
        size_x = len(self.structures_json[structure_name][0])
        if size_x > self.size or size_y > self.size:
            print("ERROR[2]: strucrure is not valid")
            print(f"Структура {structure_name} не может быть добавлена в чанки, так как она больше размера чанка({self.size}x{self.size})")
            return
        x_offset = random.randint(0, self.size - size_x)
        y_offset = random.randint(0, self.size - size_y)

        for y in range(size_y):
            for x in range(size_x):
                self.matrix[y + y_offset][x + x_offset] = self.structures_json[structure_name][y][x]

class InfiniteMaze:
    def __init__(self, chunk_size, structure_spawn_chance=0.02):
        self.chunk_size = chunk_size
        self.structure_spawn_chance = structure_spawn_chance
        self.chunks = {}
        self.chunks[(0, 0)] = Chunk(chunk_size)
        self.chunks[(0, 0)].generate_from_exits()
        self.chunks[(0, 1)] = Chunk(chunk_size, exits_up=self.chunks[(0, 0)].exits_down.copy())
        self.chunks[(0, 1)].generate_from_exits()
        self.chunks[(1, 0)] = Chunk(chunk_size, exits_left=self.chunks[(0, 0)].exits_right.copy())
        self.chunks[(1, 0)].generate_from_exits()
        self.chunks[(1, 1)] = Chunk(chunk_size, exits_up=self.chunks[(1, 0)].exits_down.copy(), exits_left=self.chunks[(0, 1)].exits_right.copy())
        self.chunks[(1, 1)].generate_from_exits()
        self.chunks[(0, -1)] = Chunk(chunk_size, exits_down=self.chunks[(0, 0)].exits_up.copy())
        self.chunks[(0, -1)].generate_from_exits()
        self.chunks[(-1, 0)] = Chunk(chunk_size, exits_right=self.chunks[(0, 0)].exits_left.copy())
        self.chunks[(-1, 0)].generate_from_exits()
        self.chunks[(-1, -1)] = Chunk(chunk_size, exits_down=self.chunks[(-1, 0)].exits_up.copy(), exits_right=self.chunks[(0, -1)].exits_left.copy())
        self.chunks[(-1, -1)].generate_from_exits()
        self.chunks[(-1, 1)] = Chunk(chunk_size, exits_up=self.chunks[(-1, 0)].exits_down.copy(), exits_right=self.chunks[(0, 1)].exits_left.copy())
        self.chunks[(-1, 1)].generate_from_exits()
        self.chunks[(1, -1)] = Chunk(chunk_size, exits_down=self.chunks[(1, 0)].exits_up.copy(), exits_left=self.chunks[(0, -1)].exits_right.copy())
        self.chunks[(1, -1)].generate_from_exits()
    def left_shift(self):
        self.chunks[(-1, 0)] = self.chunks[(0, 0)]
        self.chunks[(-1, -1)] = self.chunks[(0, -1)]
        self.chunks[(-1, 1)] = self.chunks[(0, 1)]
        self.chunks[(0, 0)] = self.chunks[(1, 0)]
        self.chunks[(0, -1)] = self.chunks[(1, -1)]
        self.chunks[(0, 1)] = self.chunks[(1, 1)]
        self.chunks[(1, 0)] = Chunk(self.chunk_size, exits_left=self.chunks[(0, 0)].exits_right.copy(), structures_json=structures_json)
        self.chunks[(1, 0)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(1, 0)].add_structure(random.choice(list(structures_json.keys())))
        self.chunks[(1, -1)] = Chunk(self.chunk_size, exits_down=self.chunks[(1, 0)].exits_up.copy(), exits_left=self.chunks[(0, -1)].exits_right.copy(), structures_json=structures_json)
        self.chunks[(1, -1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(1, -1)].add_structure(random.choice(list(structures_json.keys())))
        self.chunks[(1, 1)] = Chunk(self.chunk_size, exits_up=self.chunks[(1, 0)].exits_down.copy(), exits_left=self.chunks[(0, 1)].exits_right.copy(), structures_json=structures_json)
        self.chunks[(1, 1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(1, 1)].add_structure(random.choice(list(structures_json.keys())))

    def right_shift(self):
        self.chunks[(1, 0)] = self.chunks[(0, 0)]
        self.chunks[(1, -1)] = self.chunks[(0, -1)]
        self.chunks[(1, 1)] = self.chunks[(0, 1)]
        self.chunks[(0, 0)] = self.chunks[(-1, 0)]
        self.chunks[(0, -1)] = self.chunks[(-1, -1)]
        self.chunks[(0, 1)] = self.chunks[(-1, 1)]
        self.chunks[(-1, 0)] = Chunk(self.chunk_size, exits_right=self.chunks[(0, 0)].exits_left.copy(), structures_json=structures_json)
        self.chunks[(-1, 0)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(-1, 0)].add_structure(random.choice(list(structures_json.keys())))
        self.chunks[(-1, -1)] = Chunk(self.chunk_size, exits_down=self.chunks[(-1, 0)].exits_up.copy(), exits_right=self.chunks[(0, -1)].exits_left.copy(), structures_json=structures_json)
        self.chunks[(-1, -1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(-1, -1)].add_structure(random.choice(list(structures_json.keys())))
        self.chunks[(-1, 1)] = Chunk(self.chunk_size, exits_up=self.chunks[(-1, 0)].exits_down.copy(), exits_right=self.chunks[(0, 1)].exits_left.copy(), structures_json=structures_json)
        self.chunks[(-1, 1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(-1, 1)].add_structure(random.choice(list(structures_json.keys())))


    def up_shift(self):
        self.chunks[(0, -1)] = self.chunks[(0, 0)]
        self.chunks[(-1, -1)] = self.chunks[(-1, 0)]
        self.chunks[(1, -1)] = self.chunks[(1, 0)]
        self.chunks[(0, 0)] = self.chunks[(0, 1)]
        self.chunks[(-1, 0)] = self.chunks[(-1, 1)]
        self.chunks[(1, 0)] = self.chunks[(1, 1)]
        self.chunks[(0, 1)] = Chunk(self.chunk_size, exits_down=self.chunks[(0, 0)].exits_up.copy(), structures_json=structures_json)
        self.chunks[(0, 1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(0, 1)].add_structure(random.choice(list(structures_json.keys())))
        self.chunks[(-1, 1)] = Chunk(self.chunk_size, exits_down=self.chunks[(-1, 0)].exits_up.copy(), exits_right=self.chunks[(0, 1)].exits_left.copy(), structures_json=structures_json)
        self.chunks[(-1, 1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(-1, 1)].add_structure(random.choice(list(structures_json.keys())))
        self.chunks[(1, 1)] = Chunk(self.chunk_size, exits_down=self.chunks[(1, 0)].exits_up.copy(), exits_left=self.chunks[(0, 1)].exits_right.copy(), structures_json=structures_json)
        self.chunks[(1, 1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(1, 1)].add_structure(random.choice(list(structures_json.keys())))
        

    def down_shift(self):
        self.chunks[(0, 1)] = self.chunks[(0, 0)]
        self.chunks[(-1, 1)] = self.chunks[(-1, 0)]
        self.chunks[(1, 1)] = self.chunks[(1, 0)]
        self.chunks[(0, 0)] = self.chunks[(0, -1)]
        self.chunks[(-1, 0)] = self.chunks[(-1, -1)]
        self.chunks[(1, 0)] = self.chunks[(1, -1)]
        self.chunks[(0, -1)] = Chunk(self.chunk_size, exits_up=self.chunks[(0, 0)].exits_down.copy(), structures_json=structures_json)
        self.chunks[(0, -1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(0, -1)].add_structure(random.choice(list(structures_json.keys())))
        self.chunks[(-1, -1)] = Chunk(self.chunk_size, exits_up=self.chunks[(-1, 0)].exits_down.copy(), exits_right=self.chunks[(0, -1)].exits_left.copy(), structures_json=structures_json)
        self.chunks[(-1, -1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(-1, -1)].add_structure(random.choice(list(structures_json.keys())))
        self.chunks[(1, -1)] = Chunk(self.chunk_size, exits_up=self.chunks[(1, 0)].exits_down.copy(), exits_left=self.chunks[(0, -1)].exits_right.copy(), structures_json=structures_json)
        self.chunks[(1, -1)].generate_from_exits()
        if random.random() < self.structure_spawn_chance:
            self.chunks[(1, -1)].add_structure(random.choice(list(structures_json.keys())))

pygame.init()

screen = pygame.display.set_mode(
    (SCREEN_SIZE, SCREEN_SIZE),
    pygame.SCALED,
    vsync=1
)
SPRITE_COORDS = {
    2: (128, 0),
    3: (64, 0),
    4: (0, 0),
    "ui_keys": (0, 64)
}

TEXTURES = {}
if os.path.exists(TILESET_DIR):
    tileset_img = pygame.image.load(TILESET_DIR).convert_alpha()
    for key_id, (sx, sy) in SPRITE_COORDS.items():
        if key_id == "ui_keys":
            raw = tileset_img.subsurface(pygame.Rect(sx, sy, 128, 64))
            ui_h = 64
            ui_w = ui_h * 2
            TEXTURES[key_id] = pygame.transform.scale(raw, (ui_w, ui_h))
        else:
            raw = tileset_img.subsurface(pygame.Rect(sx, sy, 64, 64))
            TEXTURES[key_id] = pygame.transform.scale(raw, (TILE_SIZE, TILE_SIZE))
else:
    print(f"Warning: {TILESET_DIR} not found, using colored squares.")

hud_font = pygame.font.SysFont("Arial", max(32, int(TILE_SIZE * 0.7)), bold=True)

maze = InfiniteMaze(CHUNK_SIZE, structure_spawn_chance=STRUCTURE_SPAWN_CHANCE)

player_x, player_y = 0, 0
player_key = 0
camera_offset_x, camera_offset_y = 0, 0

clock = pygame.time.Clock()
move_delay = 100
last_move_time = pygame.time.get_ticks()
moved = True
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_s and DEBUG_MODE:
                maze.up_shift()
            elif event.key == pygame.K_d and SETUP_MODE:
                DEBUG_MODE = not DEBUG_MODE
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        if player_x > 0:
            if maze.chunks[(0, 0)].matrix[player_x - 1][player_y] in {0, 5} and last_move_time + move_delay <= pygame.time.get_ticks():
                player_x -= 1
                last_move_time = pygame.time.get_ticks()
                moved = True
                camera_offset_x = -TILE_SIZE
            elif maze.chunks[(0, 0)].matrix[player_x - 1][player_y] == 2:
                print("You found the exit!")
                pygame.quit()
                exit()
            elif maze.chunks[(0, 0)].matrix[player_x - 1][player_y] == 3:
                maze.chunks[(0, 0)].matrix[player_x - 1][player_y] = 0
                player_key += 1
                moved = True
            elif maze.chunks[(0, 0)].matrix[player_x - 1][player_y] == 4 and player_key > 0:
                maze.chunks[(0, 0)].matrix[player_x - 1][player_y] = 0
                player_key -= 1
                moved = True
        else:
            if maze.chunks[(-1, 0)].matrix[CHUNK_SIZE - 1][player_y] in {0, 5} and last_move_time + move_delay <= pygame.time.get_ticks():
                player_x = CHUNK_SIZE - 1
                last_move_time = pygame.time.get_ticks()
                moved = True
                camera_offset_x = -TILE_SIZE
                maze.right_shift()
            elif maze.chunks[(-1, 0)].matrix[CHUNK_SIZE - 1][player_y] == 2:
                print("You found the exit!")
                pygame.quit()
                exit()
            elif maze.chunks[(-1, 0)].matrix[CHUNK_SIZE - 1][player_y] == 3:
                maze.chunks[(-1, 0)].matrix[CHUNK_SIZE - 1][player_y] = 0
                player_key += 1
                moved = True
            elif maze.chunks[(-1, 0)].matrix[CHUNK_SIZE - 1][player_y] == 4 and player_key > 0:
                maze.chunks[(-1, 0)].matrix[CHUNK_SIZE - 1][player_y] = 0
                player_key -= 1
                moved = True
    elif keys[pygame.K_RIGHT]:
        if player_x < CHUNK_SIZE - 1:
            if maze.chunks[(0, 0)].matrix[player_x + 1][player_y] in {0, 5} and last_move_time + move_delay <= pygame.time.get_ticks():
                player_x += 1
                last_move_time = pygame.time.get_ticks()
                moved = True
                camera_offset_x = TILE_SIZE
            elif maze.chunks[(0, 0)].matrix[player_x + 1][player_y] == 2:
                win()
            elif maze.chunks[(0, 0)].matrix[player_x + 1][player_y] == 3:
                maze.chunks[(0, 0)].matrix[player_x + 1][player_y] = 0
                player_key += 1
                moved = True
            elif maze.chunks[(0, 0)].matrix[player_x + 1][player_y] == 4 and player_key > 0:
                maze.chunks[(0, 0)].matrix[player_x + 1][player_y] = 0
                player_key -= 1
                moved = True
        else:
            if maze.chunks[(1, 0)].matrix[0][player_y] in {0, 5} and last_move_time + move_delay <= pygame.time.get_ticks():
                player_x = 0
                last_move_time = pygame.time.get_ticks()
                moved = True
                camera_offset_x = TILE_SIZE
                maze.left_shift()
            elif maze.chunks[(1, 0)].matrix[0][player_y] == 2:
                win()
            elif maze.chunks[(1, 0)].matrix[0][player_y] == 3:
                maze.chunks[(1, 0)].matrix[0][player_y] = 0
                player_key += 1
                moved = True
            elif maze.chunks[(1, 0)].matrix[0][player_y] == 4 and player_key > 0:
                maze.chunks[(1, 0)].matrix[0][player_y] = 0
                player_key -= 1
                moved = True
    elif keys[pygame.K_UP]:
        if player_y > 0:
            if maze.chunks[(0, 0)].matrix[player_x][player_y - 1] in {0, 5} and last_move_time + move_delay <= pygame.time.get_ticks():
                player_y -= 1
                last_move_time = pygame.time.get_ticks()
                moved = True
                camera_offset_y = -TILE_SIZE
            elif maze.chunks[(0, 0)].matrix[player_x][player_y - 1] == 2:
                win()
            elif maze.chunks[(0, 0)].matrix[player_x][player_y - 1] == 3:
                maze.chunks[(0, 0)].matrix[player_x][player_y - 1] = 0
                player_key += 1
                moved = True
            elif maze.chunks[(0, 0)].matrix[player_x][player_y - 1] == 4 and player_key > 0:
                maze.chunks[(0, 0)].matrix[player_x][player_y - 1] = 0
                player_key -= 1
                moved = True
        else:
            if maze.chunks[(0, -1)].matrix[player_x][CHUNK_SIZE - 1] in {0, 5} and last_move_time + move_delay <= pygame.time.get_ticks():
                player_y = CHUNK_SIZE - 1
                last_move_time = pygame.time.get_ticks()
                moved = True
                camera_offset_y = -TILE_SIZE
                maze.down_shift()
            elif maze.chunks[(0, -1)].matrix[player_x][CHUNK_SIZE - 1] == 2:
                win()
            elif maze.chunks[(0, -1)].matrix[player_x][CHUNK_SIZE - 1] == 3:
                maze.chunks[(0, -1)].matrix[player_x][CHUNK_SIZE - 1] = 0
                player_key += 1
                moved = True
            elif maze.chunks[(0, -1)].matrix[player_x][CHUNK_SIZE - 1] == 4 and player_key > 0:
                maze.chunks[(0, -1)].matrix[player_x][CHUNK_SIZE - 1] = 0
                player_key -= 1
                moved = True
    elif keys[pygame.K_DOWN]:
        if player_y < CHUNK_SIZE - 1:
            if maze.chunks[(0, 0)].matrix[player_x][player_y + 1] in {0, 5} and last_move_time + move_delay <= pygame.time.get_ticks():
                player_y += 1
                last_move_time = pygame.time.get_ticks()
                moved = True
                camera_offset_y = TILE_SIZE
            elif maze.chunks[(0, 0)].matrix[player_x][player_y + 1] == 2:
                win()
            elif maze.chunks[(0, 0)].matrix[player_x][player_y + 1] == 3:
                maze.chunks[(0, 0)].matrix[player_x][player_y + 1] = 0
                player_key += 1
                moved = True
            elif maze.chunks[(0, 0)].matrix[player_x][player_y + 1] == 4 and player_key > 0:
                maze.chunks[(0, 0)].matrix[player_x][player_y + 1] = 0
                player_key -= 1
                moved = True
        else:
            if maze.chunks[(0, 1)].matrix[player_x][0] in {0, 5} and last_move_time + move_delay <= pygame.time.get_ticks():
                player_y = 0
                last_move_time = pygame.time.get_ticks()
                moved = True
                camera_offset_y = TILE_SIZE
                maze.up_shift()
            elif maze.chunks[(0, 1)].matrix[player_x][0] == 2:
                win()
            elif maze.chunks[(0, 1)].matrix[player_x][0] == 3:
                maze.chunks[(0, 1)].matrix[player_x][0] = 0
                player_key += 1
                moved = True
            elif maze.chunks[(0, 1)].matrix[player_x][0] == 4 and player_key > 0:
                maze.chunks[(0, 1)].matrix[player_x][0] = 0
                player_key -= 1
                moved = True

    if MAX_OPTIMIZATION:
        camera_offset_x = 0
        camera_offset_y = 0
    if moved or not MAX_OPTIMIZATION:
        screen.fill((255, 255, 255))

        for i in range(player_x-CAN_SEE_BLOCKS-1, player_x+CAN_SEE_BLOCKS+2):
            for j in range(player_y-CAN_SEE_BLOCKS-1, player_y+CAN_SEE_BLOCKS+2):
                index_x = i % CHUNK_SIZE
                index_y = j % CHUNK_SIZE
                if i < 0:
                    chunk_x = -1
                elif i >= CHUNK_SIZE:
                    chunk_x = 1
                else:
                    chunk_x = 0
                if j < 0:
                    chunk_y = -1
                elif j >= CHUNK_SIZE:
                    chunk_y = 1
                else:
                    chunk_y = 0
                cell = maze.chunks[(chunk_x, chunk_y)].matrix[index_x][index_y]
                draw_x = (i - player_x + CAN_SEE_BLOCKS) * TILE_SIZE + camera_offset_x
                draw_y = (j - player_y + CAN_SEE_BLOCKS) * TILE_SIZE + camera_offset_y

                if cell in TEXTURES:
                    screen.blit(TEXTURES[cell], (draw_x, draw_y))
                elif cell == 1:
                    pygame.draw.rect(screen, (0, 0, 0), (draw_x, draw_y, TILE_SIZE, TILE_SIZE))
                elif cell == 2:
                    pygame.draw.rect(screen, (46, 204, 113), (draw_x, draw_y, TILE_SIZE, TILE_SIZE))
                elif cell == 3:
                    pygame.draw.rect(screen, (241, 196, 15), (draw_x, draw_y, TILE_SIZE, TILE_SIZE))
                elif cell == 4:
                    pygame.draw.rect(screen, (160, 82, 45), (draw_x, draw_y, TILE_SIZE, TILE_SIZE))
                elif cell == 5:
                    pygame.draw.rect(screen, (127, 140, 141), (draw_x, draw_y, TILE_SIZE, TILE_SIZE))
                elif cell == 6 and (DEBUG_MODE or (abs(i - player_x) <= 1 and abs(j - player_y) <= 1)):
                    pygame.draw.rect(screen, (10, 10, 10), (draw_x, draw_y, TILE_SIZE, TILE_SIZE), 2)

        pygame.draw.rect(screen, (255, 0, 0), (CAN_SEE_BLOCKS * TILE_SIZE, CAN_SEE_BLOCKS * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    moved = False
    camera_offset_x = move_towards(camera_offset_x, 0, 5)
    camera_offset_y = move_towards(camera_offset_y, 0, 5)

    if "ui_keys" in TEXTURES:
        plate = TEXTURES["ui_keys"]
        ui_x, ui_y = 10, 10
        screen.blit(plate, (ui_x, ui_y))

        count_str = str(player_key)
        shadow_surf = hud_font.render(count_str, False, (51, 21, 24))
        text_surf = hud_font.render(count_str, False, (255, 245, 228))

        right_half_x = ui_x + plate.get_width() // 2
        text_x = right_half_x + (plate.get_width() // 2 - text_surf.get_width()) // 2
        text_y = ui_y + (plate.get_height() - text_surf.get_height()) // 2

        screen.blit(shadow_surf, (text_x + 2, text_y + 2))
        screen.blit(text_surf, (text_x, text_y))
        debug_start_y = ui_y + plate.get_height() + 8
    else:
        key_text = hud_font.render(f"Keys: {player_key}", True, (255, 0, 0))
        screen.blit(key_text, (10, 10))
        debug_start_y = 35

    if DEBUG_MODE:
        fps = clock.get_fps()
        fps_text = hud_font.render(f"FPS: {int(fps)}", True, (255, 0, 0))
        screen.blit(fps_text, (10, debug_start_y))
        seed_text = hud_font.render(f"Seed: {seed}", True, (255, 0, 0))
        screen.blit(seed_text, (10, debug_start_y + 22))

    pygame.display.flip()
    clock.tick(60)
