"""game_state.py - Thông tin người chơi chọn ở màn hình tạo nhân vật."""

PLAYER_KEY = "@player"      # dùng trong story_data thay cho tên nhân vật chính

player = {
    "name": "L",            # tên người chơi đặt (mặc định L)
    "look": 0,              # chỉ số trong settings.CHARACTERS
    "items": [],            # id vật phẩm đang lắp (khoá trong settings.ITEMS)
    "colors": {},           # {id_phần: chỉ_số_màu} - bảng màu người chơi chọn (xem "parts" trong settings.CHARACTERS)
}


def has_item(item_id):
    return item_id in player["items"]


def equip(item_id):
    if item_id not in player["items"]:
        player["items"].append(item_id)


def unequip(item_id):
    if item_id in player["items"]:
        player["items"].remove(item_id)


def toggle_item(item_id):
    (unequip if has_item(item_id) else equip)(item_id)


def fmt(text):
    """Thay {P} trong lời thoại bằng tên người chơi đã đặt."""
    if isinstance(text, str):
        return text.replace("{P}", player["name"])
    return text


def display_name(speaker):
    """Tên hiển thị trên bảng tên (speaker = PLAYER_KEY -> tên người chơi)."""
    return player["name"] if speaker == PLAYER_KEY else speaker
