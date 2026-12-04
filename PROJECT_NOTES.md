# PROJECT_NOTES - Ký Ức Sương Mù

> Dán file này vào đầu mỗi chat AI mới, kèm 1 file cần sửa. Cập nhật mục "Đang làm" sau mỗi buổi.

## Tổng quan
- Game RPG 2D pixel art phong cách GBA/Pokémon, chơi một mình (không bán).
- Cốt truyện sâu, nhân vật chính tên mặc định **L** (người chơi đặt tên được).
- Độ phân giải gốc **240x160**, phóng 4 lần ra cửa sổ 960x640.
- Engine: **Godot 4** (chuyển từ pygame-ce ngày 2026-11-04). Code pygame cũ giữ lại làm tham chiếu.

## Mục tiêu cuối
- Nhiều map nối nhau, camera đi theo nhân vật, chuyển map mờ dần.
- Màn chọn nhân vật / vũ khí kiểu chọn Pokémon.
- Chiến đấu theo lượt với chân dung lớn + hiệu ứng (rung, nhấp nháy, tia sáng).
- Thanh máu, túi đồ, hiện vũ khí nhặt được.
- Sương mù, ánh sáng, nhạc từng map.

## Mã pygame cũ (tham chiếu để port sang Godot)
| File | Việc nó làm | Port sang Godot |
|---|---|---|
| settings.py | Hằng số, CHARACTERS, ITEMS, THEMES, phím | Resource / autoload `Config` |
| story_data.py | Kịch bản: SCENES (location, theme, entries, actors/explore, outro, next) | Giữ nguyên nội dung, chuyển sang JSON hoặc Dictionary GDScript |
| dialogue.py | Hộp thoại: gõ chữ, chia trang (3 dòng), lựa chọn, `{P}` = tên người chơi | Scene `DialogueBox` (Control) |
| game_state.py | Trạng thái người chơi: name, look, items, colors | Autoload `GameState` |
| sprite_loader.py | Cache ảnh, đổi màu theo HSV (tóc, da, áo), cắt sprite sheet, lớp vật phẩm | Shader đổi màu + `AnimatedSprite2D` |
| main.py | Vòng lặp: title -> tạo nhân vật -> cảnh phim/khám phá | Scene chính + `SceneManager` |

## Dữ liệu kịch bản (giữ nguyên khi port)
- Mỗi scene: `location`, `theme`, `entries`, `next`.
- Cảnh **phim** có `actors`; cảnh **khám phá** có `explore` (start, objective, required, locked_text, npcs, objects) và `outro`.
- Entry: `{speaker, text}`, thêm `choices` (mỗi lựa chọn có `response` hoặc `goto`).
- `again` = thoại khi tương tác lần 2 trở đi.
- Speaker `None` = lời dẫn; `@player` = nhân vật chính.
- Thứ tự prologue: doanh trại -> xe -> tàn tích -> quán rượu -> góc đường -> phòng thí nghiệm -> thời không.

## Tài nguyên ảnh hiện có (thư mục assets/)
- 2 kiểu nhân vật: "Chiến binh tóc xanh" (player_*) và "L tóc vàng - đen" (player2_*).
- Mỗi kiểu: `*_map.png` (sprite nhỏ), `*_portrait.png` (chân dung), `*_walk.png` (sheet đi bộ).
- Sheet đi bộ: ô 48x64, 4 frame mỗi hàng, hàng 0 = xuống, 1 = lên, 2 = ngang (hướng trái = lật ảnh).
- Vật phẩm tách lớp: `*_dagger.png`, `*_claw.png`, cùng bố cục với sheet đi bộ. Dao: sau thân khi quay xuống/ngang, trước thân khi quay lên. Găng: luôn trước thân.
- Đổi màu: tóc, da, áo/giáp qua bảng HSV (xem `PARTS_*` trong settings.py).

## Quy ước
- Tiếng Việt cho lời thoại và chú thích; tên file/biến tiếng Anh, không dấu.
- Ảnh pixel: lọc "nearest" (không làm mờ), phóng theo số nguyên.
- Ô bản đồ: 16x16.
- Chỉ sửa 1 file mỗi lần nhờ AI; commit Git trước mỗi lần sửa.

## Lộ trình
1. [ ] Cài Godot 4, tạo project, cấu hình pixel 240x160.
2. [ ] Dựng map đầu tiên (doanh trại) + camera + va chạm.
3. [ ] Port nhân vật đi bộ 3 hướng + hộp thoại.
4. [ ] Port kịch bản prologue.
5. [ ] Nối nhiều map, chuyển map mờ dần.
6. [ ] Màn tạo nhân vật / chọn vũ khí.
7. [ ] Chiến đấu theo lượt + thanh máu.
8. [ ] Sương mù, ánh sáng, nhạc.

## Đang làm
- Vừa chốt chuyển sang Godot. Bước tiếp theo: bước 1 của lộ trình.