"""dialogue.py - Logic và hiển thị hộp thoại (gõ chữ, chia trang, lựa chọn)."""
import os
import pygame
import sprite_loader as assets
import settings as cfg
import game_state as gs

_font_cache = {}


def load_font(size, bold=False):
    key = (size, bold)
    if key not in _font_cache:
        if cfg.FONT_PATH and os.path.exists(cfg.FONT_PATH):
            font = pygame.font.Font(cfg.FONT_PATH, size)
        else:
            font = pygame.font.SysFont(cfg.FONT_NAMES, size, bold=bold)
        _font_cache[key] = font
    return _font_cache[key]


def wrap_text(text, font, max_width):
    words = text.split(" ")
    lines, current = [], ""
    for word in words:
        test = word if not current else current + " " + word
        if font.size(test)[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_frame(surface, rect):
    s = cfg.SCALE
    pygame.draw.rect(surface, cfg.DIALOGUE_BG, rect)
    pygame.draw.rect(surface, cfg.DIALOGUE_BORDER_OUTER, rect, s)
    pygame.draw.rect(surface, cfg.DIALOGUE_BORDER_INNER, rect.inflate(-2 * s, -2 * s), s)


class DialogueBox:
    # Trạng thái: "typing", "waiting", "choosing", "done"

    def __init__(self):
        s = cfg.SCALE
        self.pad_x = cfg.DIALOGUE_PADDING[0] * s
        self.pad_y = cfg.DIALOGUE_PADDING[1] * s
        self.set_top(False)
        self.portrait = None

        self.font = load_font(cfg.FONT_SIZE)
        self.name_font = load_font(cfg.FONT_SIZE, bold=True)

        self.entries = []
        self.index = -1
        self.pages = [[]]
        self.page_index = 0
        self.char_progress = 0.0
        self.choice_index = 0
        self.state = "done"
        self.goto_scene = None      # được đặt khi người chơi chọn lựa chọn có "goto"
        self.blink = 0.0

    # ------------------------------------------------------------ thông tin
    @property
    def finished(self):
        return self.state == "done"

    @property
    def current_speaker(self):
        """Trả về khoá người nói (PLAYER_KEY nếu là nhân vật chính)."""
        if 0 <= self.index < len(self.entries) and self.state != "done":
            return self.entries[self.index].get("speaker")
        return None

    # ------------------------------------------------------------ bắt đầu hội thoại
    def set_top(self, top):
        s = cfg.SCALE
        x, y, w, h = cfg.DIALOGUE_BOX_RECT_TOP if top else cfg.DIALOGUE_BOX_RECT
        self.top = top
        self.box_rect = pygame.Rect(x * s, y * s, w * s, h * s)
        self.text_x = self.box_rect.x + self.pad_x
        self.text_width = self.box_rect.width - 2 * self.pad_x

    def start(self, entries, top=False):
        """Chạy một danh sách câu thoại. top=True: đặt hộp ở trên (khi đang đi lại)."""
        self.set_top(top)
        self.entries = list(entries)
        self.goto_scene = None
        self.index = -1
        self.blink = 0.0
        self._advance_entry()

    # ------------------------------------------------------------ bố cục
    def _setup_layout(self, speaker):
        s = cfg.SCALE
        self.portrait = assets.get_portrait(speaker) if speaker else None
        self.text_x = self.box_rect.x + self.pad_x
        self.text_width = self.box_rect.width - 2 * self.pad_x
        if self.portrait:
            m = cfg.PORTRAIT_MARGIN * s
            self.text_x = self.box_rect.x + m + self.portrait.get_width() + m
            self.text_width = self.box_rect.right - self.pad_x - self.text_x

    def _advance_entry(self):
        self.index += 1
        if self.index >= len(self.entries):
            self.state = "done"
            return
        entry = dict(self.entries[self.index])
        entry["text"] = gs.fmt(entry.get("text", ""))
        if "choices" in entry:
            entry["choices"] = [dict(c, text=gs.fmt(c["text"])) for c in entry["choices"]]
        self.entries[self.index] = entry

        self._setup_layout(entry.get("speaker"))
        self.pages = self._paginate(entry["text"])
        self.page_index = 0
        self.char_progress = 0.0
        self.choice_index = 0
        self.state = "typing"

    def _draw_portrait(self, screen):
        s = cfg.SCALE
        w, h = self.portrait.get_size()
        rect = pygame.Rect(self.box_rect.x + cfg.PORTRAIT_MARGIN * s,
                           self.box_rect.centery - h // 2, w, h)
        pygame.draw.rect(screen, cfg.NAME_TAG_BG, rect)
        screen.blit(self.portrait, rect)
        pygame.draw.rect(screen, cfg.DIALOGUE_BORDER_INNER, rect, s)

    def _paginate(self, text):
        lines = []
        for paragraph in text.split("\n"):
            if paragraph == "":
                lines.append("")
            else:
                lines.extend(wrap_text(paragraph, self.font, self.text_width))
        pages = [lines[i:i + cfg.MAX_LINES] for i in range(0, len(lines), cfg.MAX_LINES)]
        return pages or [[]]

    def _page_chars(self):
        return sum(len(line) for line in self.pages[self.page_index])

    def _finish_page(self):
        self.char_progress = self._page_chars()
        is_last_page = self.page_index == len(self.pages) - 1
        has_choices = bool(self.entries[self.index].get("choices"))
        self.state = "choosing" if (is_last_page and has_choices) else "waiting"

    # ------------------------------------------------------------ nhập liệu
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in cfg.KEY_CONFIRM:
            self._confirm()
        elif self.state == "choosing":
            count = len(self.entries[self.index]["choices"])
            if event.key in cfg.KEY_UP:
                self.choice_index = (self.choice_index - 1) % count
            elif event.key in cfg.KEY_DOWN:
                self.choice_index = (self.choice_index + 1) % count

    def _confirm(self):
        if self.state == "typing":
            self._finish_page()
        elif self.state == "waiting":
            if self.page_index < len(self.pages) - 1:
                self.page_index += 1
                self.char_progress = 0.0
                self.state = "typing"
            else:
                self._advance_entry()
        elif self.state == "choosing":
            self._select_choice()

    def _select_choice(self):
        choice = self.entries[self.index]["choices"][self.choice_index]
        response = list(choice.get("response", []))
        goto = choice.get("goto")
        if goto:
            self.entries = self.entries[:self.index + 1] + response
            self.goto_scene = goto
        else:
            self.entries[self.index + 1:self.index + 1] = response
        self._advance_entry()

    # ------------------------------------------------------------ cập nhật
    def update(self, dt):
        self.blink += dt
        if self.state == "typing":
            self.char_progress += cfg.TEXT_SPEED * dt
            if self.char_progress >= self._page_chars():
                self._finish_page()

    # ------------------------------------------------------------ vẽ
    def draw(self, screen):
        if self.state == "done":
            return
        entry = self.entries[self.index]
        speaker = entry.get("speaker")

        draw_frame(screen, self.box_rect)
        if self.portrait:
            self._draw_portrait(screen)
        if speaker:
            self._draw_name_tag(screen, gs.display_name(speaker))

        color = cfg.TEXT_COLOR if speaker else cfg.TEXT_NARRATION
        line_h = self.font.get_linesize() + cfg.LINE_SPACING
        remaining = int(self.char_progress)
        y = self.box_rect.y + self.pad_y
        for line in self.pages[self.page_index]:
            if remaining <= 0:
                break
            surf = self.font.render(line[:remaining], True, color)
            screen.blit(surf, (self.text_x, y))
            remaining -= len(line)
            y += line_h

        if self.state == "waiting":
            self._draw_next_arrow(screen)
        elif self.state == "choosing":
            self._draw_choices(screen, entry["choices"])

    def _draw_name_tag(self, screen, name):
        s = cfg.SCALE
        text = self.name_font.render(name, True, cfg.TEXT_COLOR)
        pad = 4 * s
        w = text.get_width() + 2 * pad
        h = cfg.NAME_TAG_HEIGHT * s
        rect = pygame.Rect(self.box_rect.x + 3 * s, self.box_rect.y - h + s, w, h)
        draw_frame(screen, rect)
        pygame.draw.rect(screen, cfg.NAME_TAG_BG, rect.inflate(-4 * s, -4 * s))
        screen.blit(text, text.get_rect(center=rect.center))

    def _draw_next_arrow(self, screen):
        s = cfg.SCALE
        if int(self.blink * 3) % 2:
            return
        ax = self.box_rect.right - 10 * s
        ay = self.box_rect.bottom - 9 * s
        pygame.draw.polygon(screen, cfg.ARROW_COLOR,
                            [(ax, ay), (ax + 4 * s, ay), (ax + 2 * s, ay + 2 * s)])

    def _draw_choices(self, screen, choices):
        s = cfg.SCALE
        pad = 5 * s
        cursor_w = 6 * s
        line_h = self.font.get_linesize() + cfg.LINE_SPACING // 2
        width = max(self.font.size(c["text"])[0] for c in choices) + cursor_w + 2 * pad
        height = line_h * len(choices) + 2 * pad
        rect = pygame.Rect(0, 0, width, height)
        if self.top:    # hộp ở trên -> bảng chọn nằm phía dưới hộp
            rect.topright = (self.box_rect.right - 3 * s, self.box_rect.bottom + 2 * s)
        else:
            rect.bottomright = (self.box_rect.right - 3 * s, self.box_rect.top - 2 * s)
        draw_frame(screen, rect)

        for i, choice in enumerate(choices):
            y = rect.y + pad + i * line_h
            selected = (i == self.choice_index)
            color = cfg.TEXT_CHOICE_SELECTED if selected else cfg.TEXT_COLOR
            if selected:
                cx, cy = rect.x + pad, y + line_h // 2
                pygame.draw.polygon(screen, cfg.TEXT_CHOICE_SELECTED,
                                    [(cx, cy - 2 * s), (cx, cy + 2 * s), (cx + 2 * s, cy)])
            screen.blit(self.font.render(choice["text"], True, color),
                        (rect.x + pad + cursor_w, y))
