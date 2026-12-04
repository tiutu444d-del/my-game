"""main.py - Vòng lặp game: tiêu đề -> tạo nhân vật -> cảnh phim / khám phá."""
import colorsys
import random
import sys
import math
import pygame

import settings as cfg
import story_data
import game_state as gs
import sprite_loader as assets
from dialogue import DialogueBox, load_font

STATE_TITLE = "title"
STATE_CREATE = "create"
STATE_DIALOGUE = "dialogue"
STATE_EXPLORE = "explore"
STATE_END = "end"


def _text_input(on):
    """Bật/tắt nhận chữ gõ (TEXTINPUT) - cần để gõ tên có dấu tiếng Việt."""
    fn = getattr(pygame.key, "start_text_input" if on else "stop_text_input", None)
    if fn:
        fn()


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT))
        pygame.display.set_caption(cfg.GAME_TITLE)
        self.canvas = pygame.Surface((cfg.BASE_WIDTH, cfg.BASE_HEIGHT))
        self.clock = pygame.time.Clock()

        self.font = load_font(cfg.FONT_SIZE)
        self.small_font = load_font(18)
        self.title_font = load_font(cfg.FONT_SIZE * 2, bold=True)
        self.dialogue = DialogueBox()

        rng = random.Random(7)
        self.stars = [(rng.randrange(cfg.BASE_WIDTH), rng.randrange(cfg.HORIZON_Y - 4),
                       rng.random() * 6.28) for _ in range(28)]

        self.time = 0.0
        self.scene_time = 0.0
        self.walk_t = 0.0
        self.state = STATE_TITLE
        self.scene = story_data.SCENES[cfg.START_SCENE]
        self.scene_id = None
        self.phase = None          # "intro" | "explore" | "talk" | "outro"
        self.done = set()          # id các NPC/vật đã tương tác trong cảnh hiện tại
        self.player = None         # {"x","y","facing","moving"} khi đang khám phá
        self.near = None           # (kind, dict) mục tiêu tương tác gần nhất

        self.create_step = "look"  # "look" -> "color" -> "name"
        self.look = 0
        self.colors = {}           # {id_phần: chỉ_số_màu} đang chọn ở màn hình tạo nhân vật
        self.part_row = 0          # dòng (phần) đang chọn trong bảng màu
        self.name_buffer = ""
        self.running = True

    # ============================================================ điều phối
    def start_create(self):
        self.scene = {"theme": "void"}
        self.state = STATE_CREATE
        self.create_step = "look"
        self.name_buffer = ""
        self.colors = {}
        self.part_row = 0

    def current_parts(self):
        return cfg.CHARACTERS[self.look].get("parts") or []

    def finish_create(self):
        gs.player["name"] = self.name_buffer.strip() or cfg.DEFAULT_NAME
        gs.player["look"] = self.look
        gs.player["colors"] = dict(self.colors)
        gs.player["items"] = []
        _text_input(False)
        self.load_scene(cfg.START_SCENE)

    def load_scene(self, scene_id):
        self.scene_id = scene_id
        self.scene = story_data.SCENES[scene_id]
        self.scene_time = 0.0
        self.done = set()
        self.near = None
        explore = self.scene.get("explore")
        if explore:
            sx, sy = explore["start"]
            self.player = {"x": float(sx), "y": float(sy), "facing": 1, "dir": "side", "moving": False}
        else:
            self.player = None
        self.phase = "intro"
        self.dialogue.start(self.scene["entries"], top=bool(explore))
        self.state = STATE_DIALOGUE

    def start_talk(self, entries):
        self.phase = "talk"
        self.dialogue.start(entries, top=True)
        self.state = STATE_DIALOGUE

    def finish_scene(self):
        nxt = self.dialogue.goto_scene or self.scene.get("next")
        if nxt:
            self.load_scene(nxt)
        else:
            self.state = STATE_END

    def on_dialogue_finished(self):
        if self.dialogue.goto_scene:            # lựa chọn có "goto"
            self.finish_scene()
        elif self.phase in ("intro", "talk") and self.scene.get("explore"):
            self.phase = "explore"
            self.state = STATE_EXPLORE
        else:                                   # cảnh phim, hoặc xong "outro"
            self.finish_scene()

    def back_to_title(self):
        self.scene = story_data.SCENES[cfg.START_SCENE]
        self.state = STATE_TITLE

    # ============================================================ vòng lặp
    def run(self):
        while self.running:
            dt = min(self.clock.tick(cfg.FPS) / 1000.0, 0.05)
            self.time += dt
            self.scene_time += dt
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue
            if self.state == STATE_CREATE:      # tự xử lý ESC để quay lại
                self.handle_create(event)
                continue
            if event.type == pygame.KEYDOWN and event.key in cfg.KEY_QUIT:
                self.running = False
            elif self.state == STATE_TITLE:
                if event.type == pygame.KEYDOWN and event.key in cfg.KEY_CONFIRM:
                    self.start_create()
            elif self.state == STATE_DIALOGUE:
                self.dialogue.handle_event(event)
            elif self.state == STATE_EXPLORE:
                if event.type == pygame.KEYDOWN and event.key in cfg.KEY_CONFIRM:
                    self.interact()
                elif event.type == pygame.KEYDOWN and event.key in cfg.DEBUG_ITEM_KEYS:
                    gs.toggle_item(cfg.DEBUG_ITEM_KEYS[event.key])
            elif self.state == STATE_END:
                if event.type == pygame.KEYDOWN and event.key in cfg.KEY_CONFIRM:
                    self.back_to_title()

    def handle_create(self, event):
        if event.type == pygame.KEYDOWN:
            key = event.key
            if self.create_step == "look":
                if key in cfg.KEY_LEFT or key in cfg.KEY_RIGHT:
                    step = -1 if key in cfg.KEY_LEFT else 1
                    self.look = (self.look + step) % len(cfg.CHARACTERS)
                    self.colors = {}            # mỗi kiểu có bảng màu riêng
                    self.part_row = 0
                elif key in cfg.KEY_CONFIRM:
                    self.create_step = "color" if self.current_parts() else "name"
                    if self.create_step == "name":
                        _text_input(True)
                elif key in cfg.KEY_QUIT:
                    self.back_to_title()
            elif self.create_step == "color":
                parts = self.current_parts()
                if key in cfg.KEY_UP:
                    self.part_row = (self.part_row - 1) % len(parts)
                elif key in cfg.KEY_DOWN:
                    self.part_row = (self.part_row + 1) % len(parts)
                elif key in cfg.KEY_LEFT or key in cfg.KEY_RIGHT:
                    part = parts[self.part_row]
                    step = -1 if key in cfg.KEY_LEFT else 1
                    cur = self.colors.get(part["id"], 0)
                    self.colors[part["id"]] = (cur + step) % len(part["options"])
                elif key in cfg.KEY_CONFIRM:
                    self.create_step = "name"
                    _text_input(True)
                elif key in cfg.KEY_QUIT:
                    self.create_step = "look"
            else:
                if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.finish_create()
                elif key == pygame.K_BACKSPACE:
                    self.name_buffer = self.name_buffer[:-1]
                elif key == pygame.K_ESCAPE:
                    self.create_step = "color" if self.current_parts() else "look"
                    _text_input(False)
        elif event.type == pygame.TEXTINPUT and self.create_step == "name":
            for ch in event.text:
                if ch.isprintable() and len(self.name_buffer) < cfg.MAX_NAME_LENGTH:
                    self.name_buffer += ch

    # ============================================================ khám phá
    def update(self, dt):
        if self.state == STATE_DIALOGUE:
            self.dialogue.update(dt)
            if self.dialogue.finished:
                self.on_dialogue_finished()
        elif self.state == STATE_EXPLORE:
            self.update_explore(dt)

    def update_explore(self, dt):
        keys = pygame.key.get_pressed()
        dx = int(any(keys[k] for k in cfg.KEY_RIGHT)) - int(any(keys[k] for k in cfg.KEY_LEFT))
        dy = int(any(keys[k] for k in cfg.KEY_DOWN)) - int(any(keys[k] for k in cfg.KEY_UP))
        p = self.player
        p["moving"] = bool(dx or dy)
        if not p["moving"]:
            self.walk_t = 0.0
        if p["moving"]:
            self.walk_t += dt
            if dx:
                p["facing"] = 1 if dx > 0 else -1
                p["dir"] = "side"
            else:
                p["dir"] = "down" if dy > 0 else "up"
            step = cfg.PLAYER_SPEED * dt / math.hypot(dx, dy)
            self.try_move(dx * step, 0)
            self.try_move(0, dy * step)
        self.near = self.find_near()
        if p["x"] >= cfg.EXIT_X:
            self.try_exit()

    def blockers(self):
        out = []
        for n in self.scene["explore"].get("npcs", []):
            r = pygame.Rect(0, 0, 12, 4)
            r.midbottom = (n["x"], n["y"])
            out.append(r)
        return out

    def try_move(self, dx, dy):
        p = self.player
        x_min, y_min, x_max, y_max = cfg.WALK_BOUNDS
        nx = min(max(p["x"] + dx, x_min), x_max)
        ny = min(max(p["y"] + dy, y_min), y_max)
        rect = pygame.Rect(0, 0, 8, 4)
        rect.midbottom = (round(nx), round(ny))
        if any(rect.colliderect(b) for b in self.blockers()):
            return
        p["x"], p["y"] = nx, ny

    def find_near(self):
        ex = self.scene["explore"]
        best, best_d = None, cfg.INTERACT_RADIUS
        targets = [("npc", n) for n in ex.get("npcs", [])] + \
                  [("obj", o) for o in ex.get("objects", [])]
        for kind, t in targets:
            d = math.hypot(self.player["x"] - t["x"], self.player["y"] - t["y"])
            if d <= best_d:
                best, best_d = (kind, t), d
        return best

    def interact(self):
        if not self.near:
            return
        kind, t = self.near
        first = t["id"] not in self.done
        self.done.add(t["id"])
        if first and t.get("give_item"):
            gs.equip(t["give_item"])
        if first:
            entries = t["entries"]
        elif kind == "npc":
            entries = t.get("again", t["entries"])
        else:
            entries = t.get("again", [{"speaker": None, "text": "Không còn gì khác ở đây."}])
        self.start_talk(entries)

    def exit_unlocked(self):
        return all(r in self.done for r in self.scene["explore"].get("required", []))

    def try_exit(self):
        if self.exit_unlocked():
            outro = self.scene.get("outro")
            if outro:
                self.phase = "outro"
                self.dialogue.start(outro, top=True)
                self.state = STATE_DIALOGUE
            else:
                self.finish_scene()
        else:
            self.player["x"] = cfg.EXIT_X - 12
            text = self.scene["explore"].get("locked_text", "Mình vẫn còn việc phải làm ở đây.")
            self.start_talk([{"speaker": None, "text": text}])

    # ============================================================ vẽ
    def draw(self):
        self.draw_world()
        pygame.transform.scale(self.canvas, self.screen.get_size(), self.screen)

        if self.state == STATE_TITLE:
            self.draw_title()
        elif self.state == STATE_CREATE:
            self.draw_create()
        elif self.state == STATE_DIALOGUE:
            self.dialogue.draw(self.screen)
            self.draw_location_banner()
        elif self.state == STATE_EXPLORE:
            self.draw_location_banner()
            self.draw_explore_hud()
        elif self.state == STATE_END:
            self.draw_end()
        pygame.display.flip()

    def draw_world(self):
        theme = cfg.THEMES.get(self.scene.get("theme"), cfg.THEMES[cfg.DEFAULT_THEME])
        canvas = self.canvas

        bands = theme["sky"]
        band_h = cfg.HORIZON_Y // len(bands) + 1
        for i, color in enumerate(bands):
            pygame.draw.rect(canvas, color, (0, i * band_h, cfg.BASE_WIDTH, band_h))
        pygame.draw.rect(canvas, theme["mid"],
                         (0, cfg.HORIZON_Y, cfg.BASE_WIDTH, cfg.FLOOR_Y - cfg.HORIZON_Y))
        pygame.draw.rect(canvas, theme["ground"],
                         (0, cfg.FLOOR_Y, cfg.BASE_WIDTH, cfg.BASE_HEIGHT - cfg.FLOOR_Y))

        if theme.get("stars"):
            for x, y, phase in self.stars:
                if (int(self.time * 2 + phase) % 3) != 0:
                    canvas.set_at((x, y), (255, 255, 224))

        in_play = self.state in (STATE_DIALOGUE, STATE_EXPLORE)
        speaker = self.dialogue.current_speaker if self.state == STATE_DIALOGUE else None

        if in_play and self.scene.get("explore"):
            self.draw_explore_actors(speaker)
        else:
            for actor in sorted(self.scene.get("actors", []), key=lambda a: a["x"]):
                talking = speaker is not None and actor["name"] == speaker
                self.draw_actor(actor, bobbing=talking and int(self.time * 6) % 2 == 0)

    def draw_explore_actors(self, speaker):
        ex = self.scene["explore"]
        p = self.player
        items = [(n["y"], "npc", n) for n in ex.get("npcs", [])]
        items += [(o["y"], "obj", o) for o in ex.get("objects", [])]
        items.append((p["y"], "player", p))
        items.sort(key=lambda i: i[0])

        for _, kind, d in items:
            if kind == "obj":
                self.draw_object(d)
            elif kind == "npc":
                talking = speaker is not None and d["name"] == speaker
                self.draw_actor(d, bobbing=talking and int(self.time * 6) % 2 == 0)
            else:
                me = {"name": gs.PLAYER_KEY, "x": round(p["x"]), "y": round(p["y"]),
                      "color": (200, 70, 70)}
                talking = speaker == gs.PLAYER_KEY and int(self.time * 6) % 2 == 0
                if assets.has_walk_animation():
                    # có hoạt ảnh: đổi frame khi đi, frame 0 khi đứng yên
                    frame = int(self.walk_t * cfg.WALK_FPS) if p["moving"] else 0
                    me["sprite"] = assets.get_walk_frame(p["dir"], frame)
                    me["behind"], me["front"] = assets.get_item_layers(p["dir"], frame)
                    facing = p["facing"] if p["dir"] == "side" else 1
                    bob_rows = assets.walk_config().get("bob_rows", [])
                    step_bob = p["moving"] and p["dir"] in bob_rows and frame % 2 == 1
                    self.draw_actor(me, bobbing=talking or step_bob, facing=facing)
                else:
                    # kiểu cũ: 1 ảnh tĩnh, nhún khi đi
                    bob = (p["moving"] and int(self.walk_t * 8) % 2 == 0) or talking
                    self.draw_actor(me, bobbing=bob, facing=p["facing"])

        if self.state == STATE_EXPLORE:
            if self.near:
                kind, t = self.near
                if kind == "npc":
                    h = cfg.ACTOR_SPRITE_HEIGHT if assets.get_actor_sprite(t["name"]) else 18
                else:
                    h = t.get("size", (8, 6))[1]
                self.draw_marker(t["x"], t["y"] - h)
            if self.exit_unlocked() and int(self.time * 2) % 2 == 0:
                c = self.canvas
                pygame.draw.polygon(c, cfg.YELLOW, [(232, 124), (232, 132), (237, 128)])

    def draw_marker(self, x, top):
        bob = int(self.time * 4) % 2
        pygame.draw.polygon(self.canvas, cfg.YELLOW,
                            [(x - 2, top - 6 + bob), (x + 2, top - 6 + bob), (x, top - 3 + bob)])

    def draw_object(self, o):
        c = self.canvas
        w, h = o.get("size", (8, 6))
        rect = pygame.Rect(0, 0, w, h)
        rect.midbottom = (o["x"], o["y"])
        pygame.draw.rect(c, (0, 0, 0), rect.inflate(2, 2))
        pygame.draw.rect(c, o.get("color", (200, 180, 90)), rect)
        if o["id"] not in self.done and int(self.time * 3) % 2 == 0:
            c.set_at((rect.right - 2, rect.y + 1), (255, 255, 255))

    def draw_actor(self, actor, bobbing=False, facing=1):
        """Dùng ảnh PNG nếu có, không thì vẽ sprite tạm bằng khối màu."""
        c = self.canvas
        x = actor["x"]
        base = actor.get("y", cfg.ACTOR_FOOT_Y)
        foot = base - (1 if bobbing else 0)
        pygame.draw.rect(c, (0, 0, 0), (x - 5, base - 1, 10, 2))

        sprite = actor.get("sprite") or assets.get_actor_sprite(actor["name"])
        if sprite:
            # thứ tự vẽ: vật phẩm sau thân -> thân -> vật phẩm trước thân
            for img in actor.get("behind", []) + [sprite] + actor.get("front", []):
                if facing < 0:
                    img = pygame.transform.flip(img, True, False)
                c.blit(img, img.get_rect(midbottom=(x, foot)))
            return

        body = actor.get("color", (120, 120, 200))
        hair = actor.get("hair", (60, 40, 30))
        pygame.draw.rect(c, (40, 40, 60), (x - 3, foot - 4, 2, 4))
        pygame.draw.rect(c, (40, 40, 60), (x + 1, foot - 4, 2, 4))
        pygame.draw.rect(c, body, (x - 4, foot - 11, 8, 7))
        pygame.draw.rect(c, cfg.SKIN, (x - 3, foot - 17, 6, 6))
        pygame.draw.rect(c, hair, (x - 3, foot - 17, 6, 2))

    # ------------------------------------------------------------ lớp phủ chữ (độ phân giải cửa sổ)
    def draw_text_centered(self, text, font, y, color=cfg.WHITE, cx=None):
        shadow = font.render(text, True, cfg.SHADOW)
        surf = font.render(text, True, color)
        x = (cx if cx is not None else cfg.WINDOW_WIDTH // 2) - surf.get_width() // 2
        self.screen.blit(shadow, (x + 2, y + 2))
        self.screen.blit(surf, (x, y))

    def draw_text_left(self, text, font, x, y, color=cfg.WHITE):
        self.screen.blit(font.render(text, True, cfg.SHADOW), (x + 2, y + 2))
        self.screen.blit(font.render(text, True, color), (x, y))

    def draw_title(self):
        self.draw_text_centered(cfg.GAME_TITLE, self.title_font, 100)
        if int(self.time * 2) % 2 == 0:
            self.draw_text_centered("Nhấn ENTER để bắt đầu", self.font, 420)
        self.draw_text_centered("ESC: thoát", self.font, 560, (200, 200, 200))

    def draw_create(self):
        W = cfg.WINDOW_WIDTH
        cx = W // 2
        looking = self.create_step == "look"
        self.draw_text_centered("Tạo nhân vật", self.title_font, 8)

        # khung chân dung
        ph, top = 270, 92
        frame = pygame.Rect(0, 0, 250, ph + 16)
        frame.midtop = (cx, top - 8)
        pygame.draw.rect(self.screen, cfg.DIALOGUE_BG, frame)
        pygame.draw.rect(self.screen, cfg.DIALOGUE_BORDER_OUTER, frame, 4)
        pygame.draw.rect(self.screen, cfg.DIALOGUE_BORDER_INNER, frame.inflate(-8, -8), 4)
        img = assets.get_player_portrait(self.look, ph, colors=self.colors)
        if img:
            self.screen.blit(img, img.get_rect(midtop=(cx, top)))
        else:
            self.draw_text_centered("(chưa có ảnh)", self.font, top + ph // 2 - 12, cfg.GREY)

        # mũi tên trái/phải
        ay = top + ph // 2
        arrow_color = cfg.YELLOW if looking else (90, 90, 110)
        for sign in (-1, 1):
            ax = cx + sign * 190
            pygame.draw.polygon(self.screen, arrow_color,
                                [(ax + sign * 16, ay), (ax - sign * 8, ay - 22), (ax - sign * 8, ay + 22)])

        label = cfg.CHARACTERS[self.look]["label"]
        self.draw_text_centered(f"{label}  ({self.look + 1}/{len(cfg.CHARACTERS)})",
                                self.font, top + ph + 22)

        self.draw_color_panel(top)

        # ô nhập tên
        box = pygame.Rect(0, 0, 380, 46)
        box.midtop = (cx, top + ph + 66)
        pygame.draw.rect(self.screen, cfg.DIALOGUE_BG, box)
        pygame.draw.rect(self.screen, cfg.YELLOW if not looking else cfg.DIALOGUE_BORDER_INNER, box, 3)
        if self.name_buffer:
            cursor = "|" if (not looking and int(self.time * 2) % 2 == 0) else ""
            text = self.font.render(self.name_buffer + cursor, True, cfg.WHITE)
        elif looking:
            text = self.font.render("Tên nhân vật", True, cfg.GREY)
        else:
            text = self.font.render(f"Nhập tên (mặc định: {cfg.DEFAULT_NAME})", True, cfg.GREY)
        self.screen.blit(text, text.get_rect(center=box.center))

        if looking:
            hint = "Trái / Phải: đổi hình    ENTER: chọn hình    ESC: quay lại"
        elif self.create_step == "color":
            hint = "Lên / Xuống: chọn phần    Trái / Phải: đổi màu    ENTER: xong    ESC: chọn lại hình"
        else:
            hint = "Gõ tên    ENTER: bắt đầu    ESC: chọn lại màu"
        self.draw_text_centered(hint, self.small_font, box.bottom + 14, (200, 200, 210))

    @staticmethod
    def _swatch_color(opt):
        if "swatch" in opt:
            return opt["swatch"]
        if "hue" in opt:
            r, g, b = colorsys.hsv_to_rgb((opt["hue"] % 360) / 360, 0.7, 0.9)
            return (int(r * 255), int(g * 255), int(b * 255))
        return None

    def draw_color_panel(self, top):
        """Bảng chọn màu bên phải chân dung: mỗi dòng là một phần (tóc, da, áo...)."""
        parts = self.current_parts()
        if not parts:
            return
        active = self.create_step == "color"
        x0 = cfg.WINDOW_WIDTH // 2 + 235
        w = cfg.WINDOW_WIDTH - x0 - 12
        row_h = 62
        panel = pygame.Rect(x0, top - 8, w, 30 + row_h * len(parts) + 12)
        pygame.draw.rect(self.screen, cfg.DIALOGUE_BG, panel)
        pygame.draw.rect(self.screen, cfg.DIALOGUE_BORDER_OUTER if active else (90, 90, 110), panel, 3)
        self.draw_text_centered("Màu sắc", self.small_font, panel.y + 6,
                                cfg.YELLOW if active else cfg.GREY, cx=panel.centerx)
        for i, part in enumerate(parts):
            y = panel.y + 34 + i * row_h
            selected = active and i == self.part_row
            opt = part["options"][self.colors.get(part["id"], 0)]
            self.screen.blit(self.small_font.render(part["label"], True,
                                                    cfg.YELLOW if selected else cfg.WHITE), (panel.x + 14, y))
            row = pygame.Rect(panel.x + 12, y + 24, panel.width - 24, 28)
            pygame.draw.rect(self.screen, cfg.NAME_TAG_BG if selected else (24, 30, 60), row)
            sw = self._swatch_color(opt)
            if sw:
                pygame.draw.rect(self.screen, sw, (row.x + 28, row.y + 5, 18, 18))
                pygame.draw.rect(self.screen, cfg.WHITE, (row.x + 28, row.y + 5, 18, 18), 1)
            label = self.small_font.render(opt["label"], True, cfg.WHITE)
            self.screen.blit(label, label.get_rect(midleft=(row.x + (54 if sw else 34), row.centery)))
            if selected:
                for sign, ax in ((-1, row.x + 12), (1, row.right - 12)):
                    pygame.draw.polygon(self.screen, cfg.YELLOW,
                                        [(ax + sign * 5, row.centery), (ax - sign * 4, row.centery - 8),
                                         (ax - sign * 4, row.centery + 8)])

    def draw_end(self):
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        self.draw_text_centered("Hết bản demo Prologue", self.title_font, 220)
        self.draw_text_centered("ENTER: về màn hình chính   |   ESC: thoát", self.font, 340)

    def draw_location_banner(self):
        location = self.scene.get("location")
        if location and self.scene_time < 3.5:
            self.draw_text_left(location, self.font, 20, 16)

    def draw_explore_hud(self):
        ex = self.scene["explore"]
        if self.exit_unlocked():
            obj = "Xong việc ở đây. Đi sang bên phải để tiếp tục >>"
        else:
            obj = ex.get("objective", "")
        if obj:
            self.draw_text_left(obj, self.small_font, 20, 52, cfg.YELLOW)
        if self.near:
            kind, t = self.near
            label = t.get("label") or f"Nói chuyện với {t['name']}"
            self.draw_text_centered(f"Z / ENTER: {label}", self.font, 560)
        hint = "Mũi tên / WASD: đi lại     Z / ENTER: tương tác"
        if cfg.DEBUG_ITEM_KEYS:
            hint += "     I: thử dao  J: thử găng"
        self.draw_text_left(hint, self.small_font, 20, 610, (190, 190, 200))


if __name__ == "__main__":
    Game().run()
