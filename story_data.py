"""story_data.py - CHỈ chứa dữ liệu kịch bản. Sửa file này thoải mái.

Trong lời thoại dùng {P} cho tên nhân vật chính (người chơi tự đặt).
Speaker = PLAYER nghĩa là nhân vật chính nói; None là lời dẫn truyện.

Một cảnh trong SCENES:
    "id_canh": {
        "location": "Tên địa điểm (góc trên trái)",
        "theme":    "fog_camp",              # tên trong settings.THEMES
        "entries":  [ ...thoại mở đầu... ],
        "next":     "id_canh_tiep" hoặc None (None = hết demo),

        # --- Cảnh PHIM (không đi lại): thêm "actors" ---
        "actors":   [ {"name": PLAYER, "x": 60}, {"name": "Bố", "x": 110, "color": (r,g,b)} ],

        # --- Cảnh KHÁM PHÁ (đi lại được): thêm "explore" (+ "outro" tuỳ chọn) ---
        "explore": {
            "start":     (x, y),                 # chỗ người chơi xuất hiện (y từ 104 đến 152)
            "objective": "Dòng nhắc nhiệm vụ",
            "required":  ["id1", "id2"],         # phải tương tác xong mới được rời cảnh
            "locked_text": "Câu nói khi chưa được đi",
            "npcs":    [ {"id", "name", "x", "y", "color", "hair", "entries": [...], "again": [...]} ],
            "objects": [ {"id", "label", "x", "y", "color", "size": (w,h), "entries": [...], "again": [...]} ],
        },
        "outro": [ ...thoại sau khi khám phá xong, trước khi sang cảnh mới... ],
    }
"again" = thoại khi tương tác lần 2+ (NPC không có "again" thì nói lại như cũ).
Mỗi entry: {"speaker": ..., "text": "..."}; thêm "choices" nếu muốn có lựa chọn
(mỗi lựa chọn có "response": [...] hoặc "goto": "id_canh").
"""
from game_state import PLAYER_KEY

NARRATOR = None
PLAYER = PLAYER_KEY

BO_COLOR = {"color": (96, 110, 80), "hair": (40, 40, 40)}

SCENES = {
    # ================================================================== 1. DOANH TRẠI
    "prologue_doanh_trai": {
        "location": "Doanh trại bên ngoài nightcity - Buổi sáng",
        "theme": "fog_camp",
        "entries": [
            {"speaker": NARRATOR,
             "text": "Xung quanh đây sương dày đến mức ngay cả hình bóng chính mình cũng bị nuốt mất. "
                     "Chiếc xe quân đội dừng lại giữa một doanh trại không có trong bất kỳ bản đồ nào."},
            {"speaker": NARRATOR,
             "text": "Không ai biết {P} là ai. Trong bộ quân phục mà cậu đã lấy từ đâu đó, cậu chỉ là "
                     "một chiếc bóng lặng lẽ, đi sau lưng một người đàn ông chưa hề biết đến sự tồn tại của cậu."},
            {"speaker": "Bố",
             "text": "Cầm giúp tôi cặp tài liệu này. Đi sát vào, sương này dễ lạc lắm."},
            {"speaker": NARRATOR,
             "text": "Trong lều chỉ huy, chiếc điện đài rè lên. Giọng đầu dây bên kia khàn và gấp."},
            {"speaker": "Tổng tham mưu trưởng",
             "text": "Có tin mới. Địch đang di chuyển ra hướng khác. Các tham mưu "
                     "lập tức thu xếp tài liệu ngay trong buổi sáng, chiều nay phải rời khỏi doanh trại."},
            {"speaker": "Bố",
             "text": "Rõ. Chiều nay, chúng tôi sẽ đi ngay."},
            {"speaker": "Bố",
             "text": "Cậu {P}, giúp tôi gói đồ. Trong lúc đó, nếu cậu muốn biết tình hình thì đọc báo "
                     "hoặc hỏi anh em quanh đây. Tin tức ở chỗ này đến chậm nhưng không bao giờ sai."},
        ],
        "explore": {
            "start": (40, 128),
            "objective": "Gói đồ vào hòm tài liệu. Đọc báo, hỏi chuyện mọi người nếu muốn.",
            "required": ["hom"],
            "locked_text": "Đồ đạc vẫn chưa gói xong. Không thể bỏ đó mà đi.",
            "npcs": [
                {"id": "bo", "name": "Bố", "x": 110, "y": 116, **BO_COLOR,
                 "entries": [{"speaker": "Bố", "text": "Gói các tài liệu đầy đủ vào hòm tài liệu đi. Chiều nay là phải rời đi rồi."}]},
                {"id": "thammuu", "name": "Tham mưu", "x": 165, "y": 134, "color": (120, 120, 90),
                 "entries": [{"speaker": "Tham mưu",
                              "text": "Nghe nói bên trên đã biết trước chuyện này từ mấy hôm rồi. "
                                      "Không ai chịu nói là biết bằng cách nào."}]},
                {"id": "linhgac", "name": "Lính gác", "x": 205, "y": 112, "color": (90, 100, 70),
                 "entries": [{"speaker": "Lính gác",
                              "text": "Sương dày thế này, tôi có linh cảm không lành. "
                                      "Mấy đêm nay máy dò sóng cứ nhiễu liên tục."}]},
            ],
            "objects": [
                {"id": "hom", "label": "Gói đồ vào hòm tài liệu", "x": 62, "y": 140,
                 "color": (130, 96, 56), "size": (12, 8),
                 "entries": [{"speaker": NARRATOR,
                              "text": "Hồ sơ, bản đồ, chiếc điện đài cầm tay. {P} xếp từng món vào hòm, "
                                      "có linh cảm nào đó khiến cậu không muốn rời đi."}],
                 "again": [{"speaker": NARRATOR, "text": "Hòm tài liệu đã được đóng chặt."}]},
                {"id": "bao", "label": "Đọc tờ báo", "x": 92, "y": 128,
                 "color": (220, 220, 200), "size": (8, 5),
                 "entries": [{"speaker": NARRATOR,
                              "text": "Tờ báo đã nhăn nhúm. Một dòng tít bị gạch đỏ: các đơn vị phía "
                                      "Đông đã mất liên lạc từ đêm qua."}],
                 "again": [{"speaker": NARRATOR, "text": "Ngoài dòng tít bị gạch đỏ, không còn gì đáng chú ý."}]},
            ],
        },
        "outro": [
            {"speaker": "Bố",
             "text": "Xong chưa? Mang cặp đó ra xe. Anh em còn ở lại giữ doanh trại, "
                     "chúng ta đi trước, đến chiều là phải rời khỏi đây."},
            {"speaker": NARRATOR,
             "text": "Họ vẫy tay chào những người ở lại.Nhưng chẳng ai nghĩ đó sẽ là lần cuối."},
        ],
        "next": "prologue_xe",
    },

    # ================================================================== 2. TRÊN XE (cảnh phim)
    "prologue_xe": {
        "location": "Đường rừng - Chiều",
        "theme": "fog_road",
        "actors": [
            {"name": PLAYER, "x": 70},
            {"name": "Bố", "x": 105, **BO_COLOR},
            {"name": "Lái xe", "x": 150, "color": (90, 100, 70)},
        ],
        "entries": [
            {"speaker": NARRATOR,
             "text": "Chiếc xe chạy vào rừng. Hai lính hộ tống ngồi hai bên, súng đặt ngang gối."},
            {"speaker": NARRATOR,
             "text": "Được một đoạn, phía sau lưng họ, bầu trời nổ ra những tiếng trầm đục. "
                     "Pháo. Rồi bom."},
            {"speaker": "Bố", "text": "Là doanh trại! Quay xe lại, ngay!"},
            {"speaker": "Lái xe", "text": "Không được, thưa ông. Quay lại là phá lệnh."},
            {"speaker": "Lái xe",
             "text": "Máy bay với xe tăng bên đó nhiều như kiến cỏ. Quay lại cũng chẳng cứu được ai, "
                     "lỡ ông bị bắt thì lộ hết thông tin mật."},
            {"speaker": NARRATOR,
             "text": "Bố siết chặt cặp tài liệu. Đôi mắt ông tìm đến {P}, như đang hỏi "
                     "một câu mà ông không dám nói thành lời.",
             "choices": [
                 {"text": "Gật đầu. Ra hiệu cho Bố.",
                  "response": [{"speaker": NARRATOR,
                                "text": "Hai cú đánh dứt khoát. Hai người hộ tống gục xuống ghế. "
                                        "Bố nhìn cậu thật lâu, rồi giành lấy vô lăng."}]},
                 {"text": "Lặng im, nhưng không ngăn lại.",
                  "response": [{"speaker": NARRATOR,
                                "text": "Bố hiểu sự im lặng đó. Ông tự tay hạ gục hai người hộ tống, "
                                        "tay run lên vì tội lỗi, rồi giành lấy vô lăng."}]},
             ]},
            {"speaker": NARRATOR,
             "text": "Chiếc xe lao ngược về phía khói đen. Một tiếng súng vang lên, "
                     "một tên lính chưa ngất hẳn đã bắn vào lốp xe."},
            {"speaker": "Bố", "text": "Xuống xe! Chạy bộ! Nhanh lên!"},
        ],
        "next": "prologue_tan_tich",
    },

    # ================================================================== 3. TÀN TÍCH
    "prologue_tan_tich": {
        "location": "Tàn tích doanh trại - Hoàng hôn",
        "theme": "ruined_camp",
        "entries": [
            {"speaker": NARRATOR,
             "text": "Khi họ đến nơi, địch đã rút. Chúng đánh rất nhanh, như thể "
                     "chỉ đến để lấy một thứ gì đó."},
            {"speaker": NARRATOR,
             "text": "Lều chỉ huy sập một nửa. Khói vẫn bốc lên từ những chiếc xe cháy dở."},
            {"speaker": "Bố", "text": "...Không. Không thể nào."},
            {"speaker": "Bố",
             "text": "Thiếu úy Hạ! Trung sĩ Bình! Có ai nghe thấy tôi không? Trả lời tôi đi!"},
            {"speaker": NARRATOR,
             "text": "Chỉ có gió đáp lại. Bố quỳ xuống giữa đống đổ nát, và ông khóc, "
                     "tiếng khóc của một người đã đến muộn quá nhiều lần."},
            {"speaker": NARRATOR,
             "text": "{P} đứng lặng bên cạnh. Quanh đây vẫn còn những vật dụng sót lại: "
                     "những mảnh giấy cháy dở và một chiếc bộ đàm còn nhấp nháy."},
        ],
        "explore": {
            "start": (40, 132),
            "objective": "Tìm quanh tàn tích. Đừng để Bố một mình.",
            "required": ["bo"],
            "locked_text": "Bố vẫn đang quỳ ở đó. Cậu không nỡ bỏ đi.",
            "npcs": [
                {"id": "bo", "name": "Bố", "x": 130, "y": 122, **BO_COLOR,
                 "entries": [{"speaker": "Bố",
                              "text": "...Cảm ơn cậu. Tôi không biết cậu là ai. Nhưng lúc này, "
                                      "có người đứng cạnh cũng đủ rồi."}],
                 "again": [{"speaker": "Bố", "text": "Để tôi ngồi thêm một lát..."}]},
            ],
            "objects": [
                {"id": "giay", "label": "Nhặt mảnh giấy cháy dở", "x": 85, "y": 144,
                 "color": (200, 190, 150), "size": (7, 4),
                 "entries": [{"speaker": NARRATOR,
                              "text": "Chỉ còn đọc được vài chữ: \"...chuyển giao mẫu vật... "
                                      "nhà tài trợ Công ty 3...\" Phần còn lại đã thành tro."}],
                 "again": [{"speaker": NARRATOR, "text": "Chỉ còn tro."}]},
                {"id": "bodam", "label": "Bật chiếc bộ đàm", "x": 195, "y": 134,
                 "color": (70, 90, 70), "size": (7, 6),
                 "entries": [{"speaker": NARRATOR,
                              "text": "Rè rè. Rồi một giọng nói rất trẻ thì thầm: \"Đừng... "
                                      "đừng để họ lấy nó...\" Sau đó là im lặng."}],
                 "again": [{"speaker": NARRATOR, "text": "Chiếc bộ đàm chỉ còn tiếng rè rè."}]},
            ],
        },
        "outro": [
            {"speaker": NARRATOR,
             "text": "Sương lại kéo về, phủ lên tất cả. Khi nó tan, nơi này đã là một quán rượu."},
        ],
        "next": "prologue_quan_bar",
    },

    # ================================================================== 4. QUÁN RƯỢU
    "prologue_quan_bar": {
        "location": "Quán rượu - Đêm",
        "theme": "bar_night",
        "entries": [
            {"speaker": NARRATOR,
             "text": "Bố ngồi một mình, chiếc chân tàn tật gác lên ghế. Cú sốc ngày đó "
                     "đã lấy đi của ông một phần thân thể, và cả một mảng ký ức."},
            {"speaker": "Bố S",
             "text": "Tôi tìm anh suốt mấy tháng nay. Anh còn sống, thế là may rồi."},
            {"speaker": "Bố",
             "text": "Sống để làm gì? Cả tiểu đội đi rồi, chỉ còn mình tôi..."},
            {"speaker": "Bố S",
             "text": "Để trả thù. Chính bọn tiêm kích của công ty đối thủ đã làm chuyện đó. "
                     "Tôi đang làm cho một công ty, và họ cần người như anh."},
        ],
        "explore": {
            "start": (40, 134),
            "objective": "Lắng nghe Bố S. Nhìn quanh quán xem có manh mối nào không.",
            "required": ["bos"],
            "locked_text": "Cuộc nói chuyện của hai người vẫn chưa xong.",
            "npcs": [
                {"id": "bos", "name": "Bố S", "x": 150, "y": 120, "color": (60, 70, 100), "hair": (30, 30, 30),
                 "entries": [
                     {"speaker": "Bố S",
                      "text": "Họ chỉ nhờ anh điều phối công việc thôi. Anh sẽ không phải cầm súng. "
                              "Nhưng anh sẽ có quyền, có tiền, và có cách để họ phải trả giá."},
                     {"speaker": "Bố",
                      "text": "...Được. Nếu đó là cách để họ phải trả giá, tôi nhận lời."},
                 ],
                 "again": [{"speaker": "Bố S", "text": "Anh quyết định đúng rồi."}]},
                {"id": "bo", "name": "Bố", "x": 105, "y": 114, **BO_COLOR,
                 "entries": [{"speaker": "Bố", "text": "Cậu cứ đi xem xung quanh. Tôi cần ngồi một mình một lát."}]},
            ],
            "objects": [
                {"id": "huhieu", "label": "Nhìn xuống gầm bàn", "x": 168, "y": 146,
                 "color": (180, 150, 60), "size": (5, 4),
                 "entries": [{"speaker": NARRATOR,
                              "text": "Dưới gầm bàn của Bố S có một phù hiệu in hình rắn quấn quanh một "
                                      "cánh tay. Một biểu tượng không thuộc bất kỳ đơn vị quân đội nào."}],
                 "again": [{"speaker": NARRATOR, "text": "Phù hiệu rắn quấn cánh tay. Cậu đặt nó về chỗ cũ."}]},
            ],
        },
        "outro": [
            {"speaker": "Bố", "text": "Cậu thư ký, ra ngoài chờ tôi một lát."},
        ],
        "next": "prologue_goc_duong",
    },

    # ================================================================== 4b. GÓC ĐƯỜNG (cảnh phim)
    "prologue_goc_duong": {
        "location": "Góc phố - Đêm",
        "theme": "bar_night",
        "actors": [
            {"name": PLAYER, "x": 50},
            {"name": "Bố", "x": 100, **BO_COLOR},
            {"name": "Mẹ", "x": 140, "color": (180, 90, 110), "hair": (50, 30, 30)},
        ],
        "entries": [
            {"speaker": NARRATOR,
             "text": "{P} bước ra cửa. Ở góc đường dưới ánh đèn vàng, Bố đang đứng nói "
                     "chuyện với một người phụ nữ, và ông cười, nụ cười đầu tiên cậu thấy ở ông."},
            {"speaker": NARRATOR,
             "text": "Cậu nhận ra người phụ nữ ấy, dù chưa từng gặp bà ở độ tuổi này. "
                     "Đó là mẹ của cậu, trước khi cậu ra đời."},
            {"speaker": "Mẹ",
             "text": "Anh đi đâu mà để người ta chờ lâu thế? Em tưởng anh quên rồi."},
            {"speaker": "Bố",
             "text": "Anh sẽ không quên đâu. Anh có việc mới, lương ổn hơn, "
                     "sau này em sẽ không phải khổ nữa."},
            {"speaker": NARRATOR,
             "text": "Đèn quán rượu nhòe đi. Cậu chớp mắt, và mọi thứ đã trắng toát "
                     "mùi thuốc sát trùng."},
        ],
        "next": "prologue_phong_thi_nghiem",
    },

    # ================================================================== 5. PHÒNG THÍ NGHIỆM
    "prologue_phong_thi_nghiem": {
        "location": "Phòng thí nghiệm - Nhiều năm sau",
        "theme": "lab",
        "entries": [
            {"speaker": NARRATOR,
             "text": "{P} tỉnh dậy trong một căn phòng nhiều bàn thí nghiệm. "
                     "Bố đang bận rộn ở đó, thu thập tài liệu, ghi chép, kiểm tra từng món đồ vật."},
            {"speaker": NARRATOR,
             "text": "Cậu không còn nhận ra ông. Tóc ông bạc đi, và đôi mắt thường "
                     "xuyên nhìn vào khoảng không như thể có ai đó đứng ở đó."},
        ],
        "explore": {
            "start": (40, 134),
            "objective": "Xem những hồ sơ trên bàn. Lại gần Bố.",
            "required": ["bo"],
            "locked_text": "Cậu muốn biết Bố đang làm gì trước đã.",
            "npcs": [
                {"id": "bo", "name": "Bố", "x": 150, "y": 120, "color": (200, 200, 200), "hair": (80, 80, 80),
                 "entries": [{"speaker": "Bố",
                              "text": "Đừng đứng đó. Số liệu hôm nay sai rồi. Lại sai nữa. Sai hết rồi..."}],
                 "again": [{"speaker": "Bố", "text": "Sai hết rồi... Làm lại từ đầu..."}]},
            ],
            "objects": [
                {"id": "hoso", "label": "Xem hồ sơ trên bàn", "x": 80, "y": 130,
                 "color": (230, 230, 220), "size": (10, 5),
                 "entries": [{"speaker": NARRATOR,
                              "text": "\"Dự án cấy ghép: ghép giác quan động vật vào người.\" "
                                      "Cậu đọc đến đâu, tay run đến đó."}],
                 "again": [{"speaker": NARRATOR, "text": "Cậu không dám đọc thêm."}]},
            ],
        },
        "outro": [
            {"speaker": "Bố",
             "text": "Họ nói dự án sắp đóng. Chúng ta mới chỉ bắt đầu thôi! "
                     "Cả tiểu đội của tôi, họ không thể chết vô ích được!"},
            {"speaker": NARRATOR,
             "text": "Bố ôm đầu. Cơn đau quen thuộc lại đến, thứ bệnh mà ông cố giấu với "
                     "mọi người, thậm chí với chính mình."},
            {"speaker": NARRATOR,
             "text": "Rồi chiếc còi báo động rít lên. Từ trên trần, một quả bom "
                     "lao thẳng xuống khu thí nghiệm."},
            {"speaker": "Bố", "text": "..."},
            {"speaker": NARRATOR,
             "text": "Ngọn lửa nuốt lấy căn phòng. {P} thấy mình đang rơi, "
                     "rơi khỏi ký ức này, rơi ra khỏi dòng thời gian."},
        ],
        "next": "prologue_thoi_khong",
    },

    # ================================================================== 6. THỜI KHÔNG (cảnh phim)
    "prologue_thoi_khong": {
        "location": "Thời không",
        "theme": "void",
        "actors": [{"name": PLAYER, "x": 120}],
        "entries": [
            {"speaker": NARRATOR,
             "text": "Không có trên, không có dưới. Chỉ có những mảnh ký ức trôi qua như sao băng."},
            {"speaker": NARRATOR,
             "text": "Cậu không biết mình sẽ rơi về đâu. Chỉ biết rằng câu chuyện của Bố "
                     "mới chỉ là khởi đầu."},
            {"speaker": NARRATOR, "text": "- HẾT PROLOGUE -"},
        ],
        "next": None,
    },
}
