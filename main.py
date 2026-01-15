from random import choice
from pygame import *
from settings import *
from effects import update_and_draw_flashes

from sounds import load_sounds
from keys import draw_keys, create_key_rects
from buttons import Button
from ui.settings_menu import SettingsMenu
from ui.toggle_switch import ToggleSwitch
from soundgen import generate_random_bank

init()
display.set_caption("Piano Game")
screen = display.set_mode((800, 600))

# ---------- Images ----------
BG_IMG = transform.scale(
    image.load("assets/images/background.jpg"),
    screen.get_size()
)

LOGO_IMG = transform.scale(
    image.load("assets/images/logo.jpg"),
    (200, 80)
)

SETTINGS_IDLE = transform.scale(
    image.load('assets/images/buttons/settings_unhover.png'), (50, 50)
)
SETTINGS_HOVER = transform.scale(
    image.load('assets/images/buttons/settings_hover.png'), (50, 50)
)

# ---------- Sounds ----------
sounds = load_sounds(KEYS)
all_sounds_list = list(sounds.values())
GEN_DIR = "assets/data/sounds"
generated_sounds = {}

# ---------- Keys ----------
key_rects = create_key_rects(len(KEYS))
keys_list = list(KEYS.keys())
pressed_keys = set()

my_font = font.SysFont("Arial", 24)

# ---------- State ----------
screen_mode = "main"
settings_menu = None
random_toggle = None
use_random_sounds = False

current_volume = 1.0
num_keys = len(KEYS)

for s in sounds.values():
    try:
        s.set_volume(current_volume)
    except:
        pass

# ---------- Functions ----------

def _on_toggle_random(value: bool):
    global use_random_sounds, generated_sounds
    use_random_sounds = bool(value)

    if use_random_sounds:
        paths = generate_random_bank(GEN_DIR, len(KEYS))
        generated_sounds = {}
        for key_name, path in zip(KEYS.keys(), paths):
            try:
                snd = mixer.Sound(path)
                snd.set_volume(current_volume)
                generated_sounds[key_name] = snd
            except:
                pass
    else:
        generated_sounds = {}

def apply_settings(volume: float, key_count: int):
    global current_volume, num_keys, keys_list, key_rects, pressed_keys

    current_volume = max(0.0, min(1.0, float(volume)))

    for s in list(sounds.values()) + list(generated_sounds.values()):
        try:
            s.set_volume(current_volume)
        except:
            pass

    key_count = max(1, min(len(KEYS), int(key_count)))
    if key_count != num_keys:
        num_keys = key_count
        keys_list = list(KEYS.keys())[:num_keys]
        key_rects = create_key_rects(num_keys)
        pressed_keys = {i for i in pressed_keys if i < num_keys}

def open_settings():
    global screen_mode, settings_menu, random_toggle
    screen_mode = "settings"

    settings_menu = SettingsMenu(
        screen.get_rect(),
        initial_volume=current_volume,
        initial_keys=num_keys,
        min_keys=1,
        max_keys=len(KEYS),
        on_change=apply_settings,
        on_back=_back_to_main
    )

    r = screen.get_rect()
    random_toggle = ToggleSwitch(
        x=r.x + 200, y=r.y + 290, width=100, height=36,
        initial=use_random_sounds,
        on_change=_on_toggle_random
    )


def _back_to_main():
    global screen_mode, settings_menu
    screen_mode = "main"
    settings_menu = None


def _play_for_key_name(k: str):
    snd = generated_sounds.get(k) if use_random_sounds else None
    if snd is None:
        snd = sounds.get(k)
    if snd:
        snd.play()

def _play_for_index(i: int):
    if 0 <= i < len(keys_list):
        _play_for_key_name(keys_list[i])

# ---------- Buttons ----------
buttons = [
    Button(60, 20, 50, 50, "", open_settings,
           img_idle=SETTINGS_IDLE, img_hover=SETTINGS_HOVER)
]

# ---------- Main Loop ----------
running = True
while running:

    # Background
    screen.blit(BG_IMG, (0, 0))

    if screen_mode == "settings" and settings_menu:
        settings_menu.draw(screen, my_font)
        if random_toggle:
            random_toggle.draw(screen, my_font)
    else:
        # Logo
        screen.blit(LOGO_IMG, (screen.get_width() // 2 - 100, 10))

        for button in buttons:
            button.draw(screen, my_font)

        draw_keys(screen, key_rects, pressed_keys)
    update_and_draw_flashes(screen)
    display.flip()

    for e in event.get():
        if e.type == QUIT:
            running = False

        if screen_mode == "settings" and settings_menu:
            settings_menu.handle_event(e)
            if random_toggle:
                random_toggle.handle_event(e)
            continue

        for button in buttons:
            button.handle_event(e)

        if e.type == KEYDOWN:
            k = key.name(e.key)
            if k in keys_list:
                _play_for_key_name(k)
                pressed_keys.add(keys_list.index(k))

        if e.type == KEYUP:
            k = key.name(e.key)
            if k in keys_list:
                idx = keys_list.index(k)
                pressed_keys.discard(idx)

        if e.type == MOUSEBUTTONDOWN:
            pos = e.pos
            for i, rect in enumerate(key_rects):
                if rect.collidepoint(pos):
                    _play_for_index(i)
                    pressed_keys.add(i)

                    from effects import spawn_flash

                    spawn_flash(rect)

        if e.type == MOUSEBUTTONUP:
            for i in list(pressed_keys):
                if not key_rects[i].collidepoint(e.pos):
                    pressed_keys.discard(i)

quit()
