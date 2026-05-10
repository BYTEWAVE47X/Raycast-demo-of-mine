import pygame
import sys
import math


pygame.init()

# Размеры окна и внутреннего рендера (растяяяжение x4)
SCREEN_W, SCREEN_H = 1600, 720      #  это физический экран
RENDER_W, RENDER_H = 280, 140       #   это разрешение для рендера (можно подставить любые циферки)
SCALE_X = SCREEN_W // RENDER_W      # = 4
SCALE_Y = SCREEN_H // RENDER_H      # = 4

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.DOUBLEBUF)
pygame.display.set_caption("Raycasting Demo v1.0") # Никогда не подсвечивалось, но пускай будет
render_surface = pygame.Surface((RENDER_W, RENDER_H))

COLOR_CEIL = (100, 100, 150)
COLOR_FLOOR_NORMAL = (50, 50, 50)
COLOR_FLOOR_POISON = (30, 70, 30)    # зеленоватый пол в ядовитых зонах
COLOR_WALL_VERT = (180, 80, 80)      # стены, видимые с вертикальной стороны
COLOR_WALL_HORZ = (80, 80, 180)      # стены, видимые с горизонтальной стороны
COLOR_HUD_BG = (0, 0, 0)
COLOR_HEALTH_BG = (40, 40, 40)
COLOR_HEALTH_FILL = (200, 0, 0)
COLOR_HUD_TEXT = (255, 255, 255)
COLOR_GAMEOVER = (255, 100, 100)

# Цвета для сенсорных кнопок (накладываются поверх масштабированного изображения)
BTN_BG = (30, 30, 30)
BTN_BORDER = (200, 200, 200)
BTN_TEXT = (255, 255, 255)

# Карта (24x24): 0 - пол, 1 - стена, 2 - ядовитая зона

MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,0,1,0,0,2,0,0,0,1,0,0,0,0,2,0,1,0,0,0,1],
    [1,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,1],
    [1,0,1,0,0,1,0,0,0,1,1,0,1,0,0,0,1,0,0,1,1,1,0,1],
    [1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,1,0,0,0,0,1,0,0,0,0,1,0,0,2,0,0,0,0,0,1],
    [1,0,0,0,1,0,1,1,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,1],
    [1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,1,1,1,0,0,0,0,1,1,1,0,0,0,0,0,1,1,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,2,2,2,2,2,0,2,2,2,2,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1],
    [1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]

MAP_WIDTH = len(MAP[0])
MAP_HEIGHT = len(MAP)

# ------------------------------------------------------------
# Параметры playerа
# ------------------------------------------------------------
player = {
    'x': 2.5,                # позиция X
    'y': 2.5,                # позиция Y
    'dir_x': 1.0,            # направление взгляда X
    'dir_y': 0.0,            # направление взгляда Y
    'plane_x': 0.0,          # плоскость камеры X
    'plane_y': 0.5,         # плоскость камеры Y
    'health': 100,
    'max_health': 100,
    'poison_timer': 0        # отсчёт до следующего урона от яда
}

MOVE_SPEED = 0.57
ROT_SPEED = 0.06
POISON_DAMAGE = 5
POISON_DELAY_FRAMES = 60   # урон раз в 1 сек

game_over = False

controls = {
    'forward': False,
    'backward': False,
    'turn_left': False,
    'turn_right': False
}


# D pad 
DPAD_CENTER_X = 160
DPAD_CENTER_Y = SCREEN_H // 2
BTN_SIZE = 80
BTN_GAP = 87

btn_up = pygame.Rect(DPAD_CENTER_X - BTN_SIZE//2, DPAD_CENTER_Y - BTN_SIZE - BTN_GAP//2, BTN_SIZE, BTN_SIZE)
btn_down = pygame.Rect(DPAD_CENTER_X - BTN_SIZE//2, DPAD_CENTER_Y + BTN_GAP//2, BTN_SIZE, BTN_SIZE)
btn_left = pygame.Rect(DPAD_CENTER_X - BTN_SIZE - BTN_GAP//2, DPAD_CENTER_Y - BTN_SIZE//2, BTN_SIZE, BTN_SIZE)
btn_right = pygame.Rect(DPAD_CENTER_X + BTN_GAP//2, DPAD_CENTER_Y - BTN_SIZE//2, BTN_SIZE, BTN_SIZE)


ACTION_BTN_W = 150
ACTION_BTN_H = 80
action_rect = pygame.Rect(SCREEN_W - ACTION_BTN_W - 170, SCREEN_H//2 - ACTION_BTN_H//2,
                          ACTION_BTN_W, ACTION_BTN_H)

# Кнопка выхода
EXIT_BTN_W = 80
EXIT_BTN_H = 60
exit_rect = pygame.Rect(SCREEN_W - EXIT_BTN_W - 200, 20, EXIT_BTN_W, EXIT_BTN_H)


btn_font = pygame.font.SysFont("Arial", 36, bold=True)
small_font = pygame.font.SysFont("Arial", 20)
hud_font = pygame.font.SysFont("Courier", 12, bold=True)
go_font = pygame.font.SysFont("Courier", 16, bold=True)

# Движение
def move_player(): 
    if game_over:
        return

    # Поворот влево/вправо
    if controls['turn_left']:
        rot = ROT_SPEED
        new_dir_x = player['dir_x'] * math.cos(rot) - player['dir_y'] * math.sin(rot)
        new_dir_y = player['dir_x'] * math.sin(rot) + player['dir_y'] * math.cos(rot)
        new_plane_x = player['plane_x'] * math.cos(rot) - player['plane_y'] * math.sin(rot)
        new_plane_y = player['plane_x'] * math.sin(rot) + player['plane_y'] * math.cos(rot)
        player['dir_x'], player['dir_y'] = new_dir_x, new_dir_y
        player['plane_x'], player['plane_y'] = new_plane_x, new_plane_y

    if controls['turn_right']:
        rot = -ROT_SPEED
        new_dir_x = player['dir_x'] * math.cos(rot) - player['dir_y'] * math.sin(rot)
        new_dir_y = player['dir_x'] * math.sin(rot) + player['dir_y'] * math.cos(rot)
        new_plane_x = player['plane_x'] * math.cos(rot) - player['plane_y'] * math.sin(rot)
        new_plane_y = player['plane_x'] * math.sin(rot) + player['plane_y'] * math.cos(rot)
        player['dir_x'], player['dir_y'] = new_dir_x, new_dir_y
        player['plane_x'], player['plane_y'] = new_plane_x, new_plane_y
        
    if controls['forward']:
        # Шаг по X
        new_x = player['x'] + player['dir_x'] * MOVE_SPEED
        
        ix = int(new_x)
        iy = int(player['y'])
        if 0 <= ix < MAP_WIDTH and 0 <= iy < MAP_HEIGHT and MAP[iy][ix] != 1:
            player['x'] = new_x
        # Шаг по Y
        new_y = player['y'] + player['dir_y'] * MOVE_SPEED 
        ix = int(player['x'])
        iy = int(new_y)
        if 0 <= ix < MAP_WIDTH and 0 <= iy < MAP_HEIGHT and MAP[iy][ix] != 1:
            player['y'] = new_y

    if controls['backward']:
        new_x = player['x'] - player['dir_x'] * MOVE_SPEED
        ix = int(new_x)
        iy = int(player['y'])
        if 0 <= ix < MAP_WIDTH and 0 <= iy < MAP_HEIGHT and MAP[iy][ix] != 1:
            player['x'] = new_x
        new_y = player['y'] - player['dir_y'] * MOVE_SPEED
        ix = int(player['x'])
        iy = int(new_y)
        if 0 <= ix < MAP_WIDTH and 0 <= iy < MAP_HEIGHT and MAP[iy][ix] != 1:
            player['y'] = new_y

def apply_poison():
    #ЯД и его действие
    global game_over
    if game_over:
        return
    cell_x = int(player['x'])
    cell_y = int(player['y'])
    if 0 <= cell_x < MAP_WIDTH and 0 <= cell_y < MAP_HEIGHT and MAP[cell_y][cell_x] == 2:
        if player['poison_timer'] <= 0:
            player['health'] -= POISON_DAMAGE
            player['poison_timer'] = POISON_DELAY_FRAMES
            if player['health'] <= 0:
                player['health'] = 0
                game_over = True
        else:
            player['poison_timer'] -= 1
    else:
        player['poison_timer'] = 0

def action_button():
    # Рестарт и лечение
    #Кнопка действия, крч
    global game_over
    if game_over:
        restart_game()
    else:
        player['health'] = min(player['max_health'], player['health'] + 15)

def restart_game():
    global game_over
    player['x'] = 2.5
    player['y'] = 2.5
    player['dir_x'] = 1.0
    player['dir_y'] = 0.0
    player['plane_x'] = 0.0
    player['plane_y'] = 0.66
    player['health'] = player['max_health']
    player['poison_timer'] = 0
    game_over = False
    # Сбрасываем все флаги управления чтобы игрок не двигался стоя
    for k in controls:
        controls[k] = False

# ------------------------------------------------------------
# Рейкастинг (рендер 3D)
# ------------------------------------------------------------
#Тут мне немного помог Deepseek, 
#Потому, что я не знаю этих мат. формул
#Не проходил их еще :/
def raycast():
    """Рисует стены на render_surface, используя DDA-алгоритм."""
    cell_x = int(player['x'])
    cell_y = int(player['y'])
    is_on_poison = (0 <= cell_x < MAP_WIDTH and 0 <= cell_y < MAP_HEIGHT and MAP[cell_y][cell_x] == 2)
    floor_color = COLOR_FLOOR_POISON if is_on_poison else COLOR_FLOOR_NORMAL

    render_surface.fill(COLOR_CEIL)                           
    pygame.draw.rect(render_surface, floor_color, (0, RENDER_H//2, RENDER_W, RENDER_H//2))  

    for x in range(RENDER_W):
        # Камера: X-координата луча от -1 до 1
        camera_x = 2 * x / RENDER_W - 1
        ray_dir_x = player['dir_x'] + player['plane_x'] * camera_x
        ray_dir_y = player['dir_y'] + player['plane_y'] * camera_x

        # Позиуия
        map_x = int(player['x'])
        map_y = int(player['y'])

        # Каст луча
        delta_dist_x = abs(1 / ray_dir_x) if ray_dir_x != 0 else 1e30
        delta_dist_y = abs(1 / ray_dir_y) if ray_dir_y != 0 else 1e30

        # Направление шага
        step_x = 1 if ray_dir_x > 0 else -1
        step_y = 1 if ray_dir_y > 0 else -1

        # Вычисление длины луча (вроде)
        side_dist_x = (map_x + 1 - player['x']) * delta_dist_x if ray_dir_x > 0 else (player['x'] - map_x) * delta_dist_x
        side_dist_y = (map_y + 1 - player['y']) * delta_dist_y if ray_dir_y > 0 else (player['y'] - map_y) * delta_dist_y

        # DDA: поиск стены
        hit = False
        side = 0   # 0 - вертикальная стена, 1 - горизонтальная
        while not hit:
            if side_dist_x < side_dist_y:
                side_dist_x += delta_dist_x
                map_x += step_x
                side = 0
            else:
                side_dist_y += delta_dist_y
                map_y += step_y
                side = 1
            if map_x < 0 or map_x >= MAP_WIDTH or map_y < 0 or map_y >= MAP_HEIGHT:
                hit = True
                break
            if MAP[map_y][map_x] == 1:
                hit = True

        # Расстояние до стены
        if side == 0:
            perp_wall_dist = side_dist_x - delta_dist_x
        else:
            perp_wall_dist = side_dist_y - delta_dist_y
        if perp_wall_dist < 0.001:
            perp_wall_dist = 0.001

        # Высота стен (плохо, я знаю)
        line_height = int(RENDER_H / perp_wall_dist)
        draw_start = max(0, (RENDER_H - line_height) // 2)
        draw_end = min(RENDER_H, (RENDER_H + line_height) // 2)

        
        if side == 0:
            color = COLOR_WALL_VERT
        else:
            color = COLOR_WALL_HORZ

        # Затенение
        shade = 1 / (1 + perp_wall_dist * 0.3)
        shaded_color = (int(color[0] * shade), int(color[1] * shade), int(color[2] * shade))

       
        pygame.draw.line(render_surface, shaded_color, (x, draw_start), (x, draw_end))


def draw_hud():
    
    # Чёрная полоса вверху
    pygame.draw.rect(render_surface, COLOR_HUD_BG, (0, 0, RENDER_W, 22))

    # Полоска здоровья (длина 100 пикселей в рендере, четверть экрана, кстати)
    bar_width = 100
    bar_height = 8
    fill_width = int(bar_width * player['health'] / player['max_health'])
    pygame.draw.rect(render_surface, COLOR_HEALTH_BG, (5, 6, bar_width, bar_height))
    if fill_width > 0:
        pygame.draw.rect(render_surface, COLOR_HEALTH_FILL, (5, 6, fill_width, bar_height))

    # Текст "HEALTH" и значение
    #На нем вся игра держится. Обожаю этот пиксельный битмап шрифт
    health_text = hud_font.render("HEALTH", True, COLOR_HUD_TEXT)
    render_surface.blit(health_text, (5, 1))
    value_text = hud_font.render(f"{player['health']}/{player['max_health']}", True, COLOR_HUD_TEXT)
    render_surface.blit(value_text, (bar_width + 15, 6))

    # Если игра окончена, то Гей Овер
    if game_over:
        go_surf = go_font.render("GAME OVER - press ACTION", True, COLOR_GAMEOVER)
        go_rect = go_surf.get_rect(center=(RENDER_W//2, RENDER_H//2))
        render_surface.blit(go_surf, go_rect)


def draw_screen_buttons():
    """Рисует D-pad, кнопку действия и EXIT поверх масштабированного изображения."""
    # D-pad (символы стрелок не работают, кстати)
    for rect, sym in [(btn_up, "↑"), (btn_down, "↓"), (btn_left, "←"), (btn_right, "→")]:
        pygame.draw.rect(screen, BTN_BG, rect)
        pygame.draw.rect(screen, BTN_BORDER, rect, 3)
        surf = btn_font.render(sym, True, BTN_TEXT)
        screen.blit(surf, surf.get_rect(center=rect.center))

    # Кнопка действия (A)
    pygame.draw.rect(screen, BTN_BG, action_rect)
    pygame.draw.rect(screen, BTN_BORDER, action_rect, 3)
    action_sym = btn_font.render("A", True, BTN_TEXT)
    screen.blit(action_sym, action_sym.get_rect(center=action_rect.center))

    # Кнопка выхода
    pygame.draw.rect(screen, BTN_BG, exit_rect)
    pygame.draw.rect(screen, BTN_BORDER, exit_rect, 3)
    exit_text = small_font.render("EXIT", True, BTN_TEXT)
    screen.blit(exit_text, exit_text.get_rect(center=exit_rect.center))

# Main
def main():
    global running, game_over
    clock = pygame.time.Clock()
    running = True

    while running:
        # event listener
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # ----------------------------------------------------
            # Сенсорное управление 
            # ----------------------------------------------------
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                if btn_up.collidepoint(pos):
                    controls['forward'] = True
                elif btn_down.collidepoint(pos):
                    controls['backward'] = True
                elif btn_left.collidepoint(pos):
                    controls['turn_left'] = True
                elif btn_right.collidepoint(pos):
                    controls['turn_right'] = True
                elif action_rect.collidepoint(pos):
                    action_button()
                elif exit_rect.collidepoint(pos):
                    running = False

            if event.type == pygame.MOUSEBUTTONUP:
                # Сбрасываем ВСЕ флаги управления, чтобы избежать залипания.
                # Это самый надёжный способ для сенсорного ввода, кстати
                controls['forward'] = False
                controls['backward'] = False
                controls['turn_left'] = False
                controls['turn_right'] = False

          
            # Клавиатура (для отладки на ПК)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    controls['forward'] = True
                if event.key == pygame.K_DOWN:
                    controls['backward'] = True
                if event.key == pygame.K_LEFT:
                    controls['turn_left'] = True
                if event.key == pygame.K_RIGHT:
                    controls['turn_right'] = True
                if event.key == pygame.K_SPACE:
                    action_button()
                if event.key == pygame.K_ESCAPE:
                    running = False

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_UP:
                    controls['forward'] = False
                if event.key == pygame.K_DOWN:
                    controls['backward'] = False
                if event.key == pygame.K_LEFT:
                    controls['turn_left'] = False
                if event.key == pygame.K_RIGHT:
                    controls['turn_right'] = False

        # Обновление игры
        move_player()
        apply_poison()

        # Рендер
        raycast()
        draw_hud()

        # Масштабирование (кстати, в строчке RENDER_H и RENDER_W можно ставить любые значения, хоть 20*5 пикселей)
        scaled = pygame.transform.scale(render_surface, (SCREEN_W, SCREEN_H))
        screen.blit(scaled, (0, 0))
        draw_screen_buttons()

        pygame.display.flip()
        clock.tick(60)   # 60 FPS = True

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
    
#    Many players = True
#    Graphics = RTX
#    Music = Bangers
#    Ping = 0
#    Physics = Jiggle