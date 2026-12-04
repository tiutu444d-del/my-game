"""sprite_loader.py - Tải và cache ảnh. Thiếu file hoặc lỗi thì trả về None."""
import colorsys
import os
import pygame
import settings as cfg
import game_state as gs

_cache = {}


# ---------------------------------------------------------------- đổi màu theo bảng màu
def _ckey(colors):
    """Khoá cache cho một bộ lựa chọn màu."""
    return tuple(sorted((colors or {}).items()))


def _option(part, colors):
    opts = part["options"]
    return opts[(colors or {}).get(part["id"], 0) % len(opts)]


def _is_identity(opt):
    return not any(k in opt for k in ("hue", "s", "v", "s_min"))


def _part_matches(part, hue_deg, s, v):
    m = part["match"]
    if s < m.get("min_s", 0) or s > m.get("max_s", 1) or v < m.get("min_v", 0) or v > m.get("max_v", 1):
        return False
    ranges = m.get("hue")
    return True if not ranges else any(lo <= hue_deg <= hi for lo, hi in ranges)


def _map_color(rgb, parts, colors):
    """Trả về (r,g,b) mới, hoặc False nếu giữ nguyên."""
    r, g, b = rgb
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    for part in parts:                      # phần khai báo trước được ưu tiên
        if not _part_matches(part, h * 360, s, v):
            continue
        opt = _option(part, colors)
        if _is_identity(opt):
            return False
        if "hue" in opt:
            h = (opt["hue"] % 360) / 360
        s = min(1.0, s * opt.get("s", 1.0))
        if "s_min" in opt:
            s = max(s, opt["s_min"])
        v = min(1.0, v * opt.get("v", 1.0))
        r2, g2, b2 = colorsys.hsv_to_rgb(h, s, v)
        return bytes((round(r2 * 255), round(g2 * 255), round(b2 * 255)))
    return False


def recolor_surface(img, parts, colors):
    """Đổi màu ảnh theo bảng màu (chạy ở độ phân giải gốc, trước khi co ảnh)."""
    if not parts or all(_is_identity(_option(p, colors)) for p in parts):
        return img
    data = pygame.image.tostring(img, "RGBA")
    out = bytearray(data)
    memo = {}
    for i in range(0, len(data), 4):
        if data[i + 3] == 0:
            continue
        key = data[i:i + 3]
        res = memo.get(key)
        if res is None:
            res = memo[key] = _map_color(key, parts, colors)
        if res:
            out[i:i + 3] = res
    return pygame.image.frombuffer(bytes(out), img.get_size(), "RGBA").copy().convert_alpha()


def load_image(filename, height, tint=None, parts=None, colors=None):
    """Tải ảnh, co theo chiều cao (giữ tỉ lệ), có thể nhân màu tint / đổi bảng màu. Lỗi -> None."""
    key = (filename, height, tint, _ckey(colors) if parts else ())
    if key in _cache:
        return _cache[key]
    img = None
    path = os.path.join(cfg.ASSETS_DIR, filename)
    if os.path.exists(path):
        try:
            img = pygame.image.load(path).convert_alpha()
            if parts:
                img = recolor_surface(img, parts, colors)
            if tint:
                img.fill(tuple(tint) + (255,), special_flags=pygame.BLEND_RGBA_MULT)
            width = max(1, round(img.get_width() * height / img.get_height()))
            img = pygame.transform.smoothscale(img, (width, height))
        except pygame.error as e:
            print(f"[assets] Không tải được {path}: {e}")
            img = None
    else:
        print(f"[assets] Không thấy file {path}, dùng khối màu mặc định")
    _cache[key] = img
    return img


def _character(index=None):
    if index is None:
        index = gs.player["look"]
    return cfg.CHARACTERS[index % len(cfg.CHARACTERS)]


def _colors(colors):
    return gs.player.get("colors", {}) if colors is None else colors


def get_player_sprite(index=None, colors=None):
    c = _character(index)
    return load_image(c["sprite"], cfg.ACTOR_SPRITE_HEIGHT, c.get("tint"), c.get("parts"), _colors(colors))


def get_player_portrait(index=None, height=None, colors=None):
    c = _character(index)
    return load_image(c["portrait"], height or cfg.PORTRAIT_HEIGHT * cfg.SCALE, c.get("tint"),
                      c.get("parts"), _colors(colors))


def get_actor_sprite(name):
    if name == gs.PLAYER_KEY:
        return get_player_sprite()
    filename = cfg.ACTOR_SPRITES.get(name)
    return load_image(filename, cfg.ACTOR_SPRITE_HEIGHT) if filename else None


def get_portrait(name):
    if name == gs.PLAYER_KEY:
        return get_player_portrait()
    filename = cfg.PORTRAITS.get(name)
    return load_image(filename, cfg.PORTRAIT_HEIGHT * cfg.SCALE) if filename else None


# ---------------------------------------------------------------- hoạt ảnh đi bộ
_walk_cache = {}


def _walk_cfg(index=None):
    return _character(index).get("walk")


def walk_config(index=None):
    return _walk_cfg(index) or {}


def has_walk_animation(index=None):
    return _walk_cfg(index) is not None


_sheet_cache = {}


def _get_sheet(filename, parts, colors):
    key = (filename, _ckey(colors) if parts else ())
    if key not in _sheet_cache:
        sheet = None
        path = os.path.join(cfg.ASSETS_DIR, filename)
        if os.path.exists(path):
            try:
                sheet = pygame.image.load(path).convert_alpha()
                if parts:
                    sheet = recolor_surface(sheet, parts, colors)
            except pygame.error as e:
                print(f"[assets] Không tải được {path}: {e}")
        else:
            print(f"[assets] Không thấy file {path}")
        _sheet_cache[key] = sheet
    return _sheet_cache[key]


def _load_cell(filename, w, direction, frame, parts=None, colors=None):
    """Cắt 1 ô (hướng, frame) từ sprite sheet rồi co về cỡ game. Lỗi -> None."""
    frame %= w["frames"]
    key = (filename, direction, frame, _ckey(colors) if parts else ())
    if key in _walk_cache:
        return _walk_cache[key]
    img = None
    sheet = _get_sheet(filename, parts, colors)
    if sheet:
        try:
            cw, ch = w["cell"]
            cell = sheet.subsurface(pygame.Rect(frame * cw, w["rows"][direction] * ch, cw, ch)).copy()
            size = (max(1, round(cw * cfg.WALK_FRAME_SCALE)), max(1, round(ch * cfg.WALK_FRAME_SCALE)))
            img = pygame.transform.smoothscale(cell, size)
        except (pygame.error, ValueError, KeyError) as e:
            print(f"[assets] Không cắt được frame từ {filename}: {e}")
    _walk_cache[key] = img
    return img


def get_walk_frame(direction, frame, index=None, colors=None):
    """Frame đi bộ (đã co về cỡ game), có áp bảng màu. direction: "down" | "up" | "side"."""
    w = _walk_cfg(index)
    if not w:
        return None
    return _load_cell(w["sheet"], w, direction, frame, _character(index).get("parts"), _colors(colors))


def get_item_layers(direction, frame, index=None):
    """Lớp vật phẩm đang lắp: trả về (danh_sách_sau_thân, danh_sách_trước_thân)."""
    w = _walk_cfg(index)
    behind, front = [], []
    if not w:
        return behind, front
    for item_id in gs.player.get("items", []):
        filename = w.get("items", {}).get(item_id)
        info = cfg.ITEMS.get(item_id)
        if not filename or not info:
            continue                      # kiểu nhân vật này chưa có ảnh lớp cho vật phẩm đó
        img = _load_cell(filename, w, direction, frame)
        if img:
            (behind if info["z"][direction] == "behind" else front).append(img)
    return behind, front
