"""settings.py - Hằng số dùng chung cho toàn bộ game."""
import os
import pygame

# ---------------------------------------------------------------- Ảnh
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# ---------------------------------------------------------------- Đổi màu (bảng màu)
# Mỗi kiểu nhân vật có thể khai báo "parts": các phần người chơi được đổi màu ở màn hình tạo nhân vật.
#   "match"  : điều kiện chọn pixel thuộc phần này (theo HSV của ảnh GỐC):
#              hue = [(từ, đến), ...] độ 0-360 | min_s/max_s = độ bão hoà 0-1 | min_v/max_v = độ sáng 0-1
#              phần khai báo trước được ưu tiên khi hai phần cùng khớp 1 pixel.
#   "options": các màu cho người chơi chọn. Mục đầu = giữ nguyên. Mỗi mục có thể có:
#              hue = đặt sắc độ mới (0-360) | s = nhân độ bão hoà | v = nhân độ sáng
#              s_min = ép độ bão hoà tối thiểu (để nhuộm màu cho vùng xám/đen) | swatch = màu ô mẫu (RGB)
# Bóng đổ/chi tiết vẫn giữ vì chỉ đổi sắc độ, không đổi độ sáng từng pixel.
# Ảnh dùng để đổi màu: sprite, portrait, sheet đi bộ (KHÔNG áp cho ảnh vật phẩm).
def _hairs(*extra):
    base = [{"label": "Gốc"},
            {"label": "Đỏ", "hue": 0}, {"label": "Cam", "hue": 25}, {"label": "Vàng", "hue": 50},
            {"label": "Xanh lá", "hue": 120}, {"label": "Xanh dương", "hue": 210},
            {"label": "Tím", "hue": 275}, {"label": "Hồng", "hue": 320}]
    return base + list(extra)

_SKINS = [{"label": "Gốc"},
          {"label": "Sáng", "s": 0.75, "v": 1.12, "swatch": (250, 215, 190)},
          {"label": "Ngăm", "s": 1.0, "v": 0.75, "swatch": (150, 95, 65)},
          {"label": "Xám xanh", "hue": 195, "s": 0.55, "swatch": (120, 170, 185)}]

PARTS_BLONDE = [
    {"id": "skin", "label": "Da",
     "match": {"hue": [(0, 33), (340, 360)], "min_s": 0.2, "min_v": 0.25}, "options": _SKINS},
    {"id": "hair", "label": "Tóc",
     "match": {"hue": [(33, 65)], "min_s": 0.2, "min_v": 0.25}, "options": _hairs()},
    {"id": "coat", "label": "Áo",
     "match": {"hue": [(190, 250)], "min_s": 0.25, "min_v": 0.2},
     "options": [{"label": "Gốc"}, {"label": "Đỏ", "hue": 355}, {"label": "Xanh lá", "hue": 130},
                 {"label": "Vàng", "hue": 48}, {"label": "Tím", "hue": 275}, {"label": "Hồng", "hue": 320}]},
]
PARTS_GREEN = [
    {"id": "hair", "label": "Tóc",
     "match": {"hue": [(75, 165)], "min_s": 0.25, "min_v": 0.25}, "options": _hairs()},
    {"id": "skin", "label": "Da",
     "match": {"hue": [(0, 35), (330, 360)], "min_s": 0.2, "min_v": 0.25}, "options": _SKINS},
    {"id": "armor", "label": "Giáp",
     "match": {"max_s": 0.4, "min_v": 0.2, "max_v": 0.55},
     "options": [{"label": "Gốc"},
                 {"label": "Xanh đen", "hue": 210, "s_min": 0.4, "swatch": (40, 70, 110)},
                 {"label": "Tím đen", "hue": 275, "s_min": 0.4, "swatch": (70, 40, 110)},
                 {"label": "Đỏ đen", "hue": 355, "s_min": 0.45, "swatch": (110, 35, 40)},
                 {"label": "Xanh rêu", "hue": 110, "s_min": 0.4, "swatch": (50, 100, 50)}]},
]

# Các kiểu nhân vật người chơi chọn được ở đầu game.
# Thêm kiểu mới = thêm 1 dòng, bỏ 2 file ảnh vào assets/.
#   sprite   : ảnh nhỏ đi trên map
#   portrait : ảnh chân dung trong hộp thoại + màn hình chọn
#   tint     : (tuỳ chọn) nhân màu để tạo biến thể nhanh từ cùng 1 ảnh
CHARACTERS = [
    {"label": "Chiến binh tóc xanh", "sprite": "player_map.png", "portrait": "player_portrait.png",
     "walk": {"sheet": "player_walk.png", "cell": (48, 64), "frames": 4,
              "rows": {"down": 0, "up": 1, "side": 2},
              "bob_rows": ["side"],
              "items": {"dagger": "player_dagger.png", "claw": "player_claw.png"}},
     "parts": PARTS_GREEN},   # lớp vật phẩm: cùng bố cục với sheet đi bộ          # hướng nghiêng chỉ có 1 ảnh -> nhún lên xuống khi đi
    # L kiểu 2: tóc vàng-đen, áo khoác xanh. Có hoạt ảnh đi bộ 3 hướng (xem "walk").
    {"label": "L tóc vàng - đen", "sprite": "player2_map.png", "portrait": "player2_portrait.png",
     "walk": {"sheet": "player2_walk.png",   # sprite sheet: mỗi hàng 1 hướng, mỗi cột 1 frame
              "cell": (48, 64),              # kích thước 1 ô (pixel trong file ảnh)
              "frames": 4,                   # số frame mỗi hàng
              "rows": {"down": 0, "up": 1, "side": 2},   # hướng phải; hướng trái = lật ảnh
              "items": {"dagger": "player2_dagger.png", "claw": "player2_claw.png"}},
     "parts": PARTS_BLONDE},
]
# Vật phẩm lắp được. "z": lớp vẽ theo hướng - "behind" = nằm SAU thân, "front" = nằm TRƯỚC thân.
# Thêm vật phẩm mới: thêm 1 dòng ở đây + 1 ảnh lớp cho mỗi kiểu nhân vật (khai báo trong "items" của "walk").
ITEMS = {
    "dagger": {"label": "Dao găm đeo lưng", "z": {"down": "behind", "up": "front", "side": "behind"}},
    "claw":   {"label": "Găng ba lưỡi",     "z": {"down": "front",  "up": "front", "side": "front"}},
}
# Phím thử bật/tắt vật phẩm khi đang đi lại: phím -> id vật phẩm. Đặt {} để tắt hẳn.
DEBUG_ITEM_KEYS = {pygame.K_i: "dagger", pygame.K_j: "claw"}
DEFAULT_NAME = "L"
MAX_NAME_LENGTH = 12

# NPC: tên (trùng "name" trong story_data) -> file ảnh. Không có thì dùng khối màu.
ACTOR_SPRITES = {}
PORTRAITS = {}

ACTOR_SPRITE_HEIGHT = 30     # chiều cao sprite trên màn hình (pixel GỐC)
PORTRAIT_HEIGHT = 42         # chiều cao chân dung trong hộp thoại (pixel GỐC)
PORTRAIT_MARGIN = 4
WALK_FRAME_SCALE = 0.5       # thu nhỏ mỗi ô sheet khi vẽ: ô 48x64 -> 24x32 pixel GỐC
WALK_FPS = 8                 # số frame đổi mỗi giây khi đang đi

# ---------------------------------------------------------------- Màn hình
BASE_WIDTH = 240
BASE_HEIGHT = 160
SCALE = 4
WINDOW_WIDTH = BASE_WIDTH * SCALE
WINDOW_HEIGHT = BASE_HEIGHT * SCALE
FPS = 60
GAME_TITLE = "Ký Ức Sương Mù"
START_SCENE = "prologue_doanh_trai"

# ---------------------------------------------------------------- Màu sắc
BLACK = (0, 0, 0)
WHITE = (248, 248, 248)
SKIN = (240, 200, 160)
SHADOW = (0, 0, 0)
YELLOW = (255, 224, 96)
GREY = (150, 150, 160)

DIALOGUE_BG = (16, 22, 48)
DIALOGUE_BORDER_OUTER = (248, 248, 248)
DIALOGUE_BORDER_INNER = (88, 112, 200)
NAME_TAG_BG = (40, 56, 112)
TEXT_COLOR = (248, 248, 248)
TEXT_NARRATION = (176, 200, 248)
TEXT_CHOICE_SELECTED = (255, 224, 96)
ARROW_COLOR = (255, 224, 96)

# ---------------------------------------------------------------- Phím
KEY_CONFIRM = (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z)
KEY_UP = (pygame.K_UP, pygame.K_w)
KEY_DOWN = (pygame.K_DOWN, pygame.K_s)
KEY_LEFT = (pygame.K_LEFT, pygame.K_a)
KEY_RIGHT = (pygame.K_RIGHT, pygame.K_d)
KEY_QUIT = (pygame.K_ESCAPE,)

# ---------------------------------------------------------------- Hộp thoại (pixel GỐC)
DIALOGUE_BOX_RECT = (6, 104, 228, 50)       # hộp dưới: dùng cho cảnh phim
DIALOGUE_BOX_RECT_TOP = (6, 24, 228, 50)    # hộp trên: dùng khi đang đi lại (không che nhân vật)
DIALOGUE_PADDING = (8, 7)
NAME_TAG_HEIGHT = 13
MAX_LINES = 3
TEXT_SPEED = 45

FONT_PATH = None
FONT_NAMES = ["segoeui", "tahoma", "arial", "dejavusans"]
FONT_SIZE = 22
LINE_SPACING = 6

# ---------------------------------------------------------------- Đi lại (pixel GỐC)
PLAYER_SPEED = 55                    # pixel gốc / giây
WALK_BOUNDS = (10, 104, 230, 152)    # x_min, y_min, x_max, y_max của CHÂN nhân vật
INTERACT_RADIUS = 22                 # khoảng cách tối đa để bấm tương tác
EXIT_X = 226                         # chạm mép phải = muốn rời cảnh

# ---------------------------------------------------------------- Nền
HORIZON_Y = 64
FLOOR_Y = 80
ACTOR_FOOT_Y = 96         # chân nhân vật trong cảnh phim (không đi lại)

THEMES = {
    "fog_camp": {"sky": [(110, 118, 124), (150, 158, 160), (190, 194, 188)],
                 "mid": (92, 104, 92), "ground": (112, 100, 78), "stars": False},
    "fog_road": {"sky": [(96, 84, 92), (170, 110, 90), (226, 150, 100)],
                 "mid": (44, 68, 52), "ground": (96, 80, 60), "stars": False},
    "ruined_camp": {"sky": [(40, 30, 32), (86, 44, 36), (140, 70, 40)],
                    "mid": (56, 44, 40), "ground": (72, 62, 56), "stars": False},
    "bar_night": {"sky": [(30, 18, 20), (52, 28, 26), (78, 42, 32)],
                  "mid": (62, 36, 30), "ground": (96, 64, 44), "stars": False},
    "lab": {"sky": [(24, 40, 44), (36, 62, 66), (52, 88, 90)],
            "mid": (70, 100, 104), "ground": (150, 162, 164), "stars": False},
    "void": {"sky": [(4, 2, 12), (14, 6, 30), (30, 12, 56)],
             "mid": (20, 10, 44), "ground": (10, 6, 24), "stars": True},
}
DEFAULT_THEME = "fog_camp"
