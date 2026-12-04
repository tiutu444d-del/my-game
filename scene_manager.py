"""scene_manager.py - Quản lý cảnh, hiệu ứng mờ dần và vòng lặp chính."""
import pygame

BASE_SIZE = (240, 160)      # độ phân giải gốc
SCALE = 4                   # phóng ra cửa sổ 960x640
FPS = 60
FADE_TIME = 0.35            # giây cho mỗi nửa: tối dần, rồi sáng dần
MAX_DT = 0.05               # tránh nhảy cóc khi máy khựng lúc nạp cảnh


class Scene:
    """Lớp cha của mọi cảnh. manager được SceneManager gán khi chuyển cảnh."""
    manager = None

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, canvas):
        pass

    def draw_overlay(self, screen):
        """Vẽ ở độ phân giải cửa sổ (hộp thoại, chữ nét), sau khi phóng canvas."""
        pass


class SceneManager:
    def __init__(self):
        window_size = (BASE_SIZE[0] * SCALE, BASE_SIZE[1] * SCALE)
        self.screen = pygame.display.set_mode(window_size)
        pygame.display.set_caption("L")
        self.canvas = pygame.Surface(BASE_SIZE).convert()
        self._veil = pygame.Surface(window_size).convert()   # màn đen để mờ dần
        self._veil.fill((0, 0, 0))
        self._clock = pygame.time.Clock()
        self._scene = None
        self._next = None       # cảnh đang chờ chuyển tới
        self._fade = 0.0        # 0 = rõ, 1 = đen hẳn

    def change(self, scene, fade=True):
        scene.manager = self
        if fade and self._scene is not None:
            self._next = scene
        else:
            self._scene, self._next, self._fade = scene, None, 0.0

    def run(self):
        running = True
        while running:
            dt = min(self._clock.tick(FPS) / 1000, MAX_DT)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif self._scene and self._next is None and self._fade == 0:
                    self._scene.handle_event(event)   # khoá phím khi đang mờ
            self._update(dt)
            self._draw()

    def _update(self, dt):
        step = dt / FADE_TIME
        if self._next is not None:      # tối dần, cảnh cũ đứng yên
            self._fade = min(1.0, self._fade + step)
            if self._fade >= 1.0:
                self._scene, self._next = self._next, None
            return
        self._fade = max(0.0, self._fade - step)
        if self._scene:
            self._scene.update(dt)

    def _draw(self):
        self.canvas.fill((0, 0, 0))
        if self._scene:
            self._scene.draw(self.canvas)
        # scale phóng kiểu nearest nên giữ nét pixel
        pygame.transform.scale(self.canvas, self.screen.get_size(), self.screen)
        if self._scene:
            self._scene.draw_overlay(self.screen)
        if self._fade > 0:
            self._veil.set_alpha(round(self._fade * 255))
            self.screen.blit(self._veil, (0, 0))
        pygame.display.flip()