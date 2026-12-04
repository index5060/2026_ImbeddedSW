"""게임 실행 진입점: 메뉴부터 시작.

실행:  python3 main.py            (기본 SPI 24MHz)
       python3 main.py 48000000   (SPI 속도 지정)
종료:  Ctrl+C
"""
import os
import sys
import time

from PIL import Image

from config import SCREEN_H, SCREEN_W, TARGET_DIR
from hardware import Input, init_display
from resources import Knife, load_spark, load_target_image, make_fonts
from save import SaveData
from scenes import MenuScene


class App:
    """모든 화면이 같이 쓰는 것들: 저장 데이터, 폰트, 그림.
    그림은 한 번 불러오면 저장해 두고 다시 쓴다 (해결책 1)."""

    def __init__(self):
        self.save = SaveData()
        self.fonts = make_fonts()
        self.spark = load_spark()
        self.knives = {}             # 칼 id → Knife
        self.targets = {}            # (파일 이름, 크기) → 과녁 그림

    def knife(self, knife_id):
        if knife_id not in self.knives:
            self.knives[knife_id] = Knife(knife_id)
        return self.knives[knife_id]

    def target_image(self, filename, size):
        key = (filename, size)
        if key not in self.targets:
            self.targets[key] = load_target_image(filename, size)
        return self.targets[key]

    def target_pieces(self, filename, size):
        """과녁이 부서질 때 쓸 조각 그림들: normal1.png → normal1_1_break.png, normal1_2_break.png, ...
        조각 파일이 하나도 없으면 과녁 그림 통째로 한 조각."""
        name = filename[:-len(".png")]
        pieces = []
        n = 1
        while os.path.exists(os.path.join(TARGET_DIR, f"{name}_{n}_break.png")):
            pieces.append(self.target_image(f"{name}_{n}_break.png", size))
            n += 1
        return pieces or [self.target_image(filename, size)]


def main():
    baudrate = int(sys.argv[1]) if len(sys.argv) > 1 else 24_000_000
    disp = init_display(baudrate)
    inp = Input()
    app = App()
    scene = MenuScene(app)

    last = time.perf_counter()
    fps_timer, frames = last, 0
    print(f"SPI {baudrate / 1e6:.0f} MHz. Ctrl+C로 종료")
    try:
        while True:
            now = time.perf_counter()
            dt = min(now - last, 0.1)      # 순간 멈칫해도 한 번에 너무 많이 진행되지 않게
            last = now

            inp.poll()
            next_scene = scene.update(dt, inp)
            if next_scene is not None:
                scene = next_scene
            disp.image(scene.draw())

            # 1초마다 FPS 출력 → 최적화 전/후 비교용
            frames += 1
            if now - fps_timer >= 1.0:
                print(f"FPS: {frames / (now - fps_timer):.1f}")
                fps_timer, frames = now, 0
    except KeyboardInterrupt:
        disp.image(Image.new("RGB", (SCREEN_W, SCREEN_H)))   # 종료 시 화면 검게
        print("\n종료")


if __name__ == "__main__":
    main()
