from pygame import draw, transform, image, Surface
from settings import BLACK

# --- Картинки нот (існуючі) ---
C_IMG = transform.scale(image.load('assets/images/notes/c.png'), (50, 50))
D_IMG = transform.scale(image.load('assets/images/notes/d.png'), (50, 50))
E_IMG = transform.scale(image.load('assets/images/notes/e.png'), (50, 50))

NOTE_IMAGES = {
    'C': C_IMG,
    'D': D_IMG,
    'E': E_IMG,
}

# --- Літаючі ноти ---
_FLYING_NOTES = []

def spawn_flying_note(rect, note_name: str | None):
    if not note_name:
        return
    img = NOTE_IMAGES.get(note_name)
    if not img:
        return
    x = rect.centerx - img.get_width() // 2
    y = rect.y - img.get_height() - 10
    _FLYING_NOTES.append({'img': img, 'x': x, 'y': y, 'vy': -1})

def update_and_draw_flying_notes(screen):
    to_remove = []
    for n in _FLYING_NOTES:
        n['y'] += n['vy']
        screen.blit(n['img'], (n['x'], n['y']))
        if n['y'] + n['img'].get_height() < 0:
            to_remove.append(n)
    for n in to_remove:
        _FLYING_NOTES.remove(n)

# --- Спалахи при натисканні ---
_FLASHES = []

def spawn_flash(rect):
    """Додає короткий спалах над клавішею"""
    _FLASHES.append({
        "rect": rect.copy(),
        "alpha": 180
    })

def update_and_draw_flashes(screen):
    """Оновлює спалахи і малює їх на екрані"""
    to_remove = []
    for f in _FLASHES:
        surf = Surface((f["rect"].width, f["rect"].height))
        surf.set_alpha(f["alpha"])
        surf.fill((255, 255, 180))
        screen.blit(surf, f["rect"].topleft)
        f["alpha"] -= 15
        if f["alpha"] <= 0:
            to_remove.append(f)
    for f in to_remove:
        _FLASHES.remove(f)

# --- Малювання клавіш ---
def draw_key_effect(screen, rect, press_progress=0.0):
    """
    Малює клавішу з анімацією.
    press_progress: 0.0 (не натиснута) .. 1.0 (повністю натиснута)
    """
    # Зсув клавіші вниз при натисканні
    y_offset = int(6 * press_progress)

    # Плавна зміна кольору
    color = (
        220 - int(50 * press_progress),
        220 - int(20 * press_progress),
        220 + int(35 * press_progress)
    )

    animated_rect = rect.copy()
    animated_rect.y += y_offset

    # Основний прямокутник
    draw.rect(screen, color, animated_rect, border_radius=8)
    draw.rect(screen, BLACK, animated_rect, 2, border_radius=8)
