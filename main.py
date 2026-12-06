"""실행: python3 main.py [SPI 속도], 종료: Ctrl+C"""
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
    """모든 화면이 같이 쓰는 데이터. 그림은 한 번만 불러오고 재사용함"""

    def __init__(self):
        self.save = SaveData()
        self.fonts = make_fonts()
        self.spark = load_spark()
        self.knives = {}             # 칼 id: Knife
        self.targets = {}            # (파일 이름, 크기): 과녁 그림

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
        """이름_1_break.png부터 번호가 끊길 때까지 조각 그림을 불러옴"""
        name = filename[:-len(".png")]
        pieces = []
        n = 1
        while os.path.exists(os.path.join(TARGET_DIR, f"{name}_{n}_break.png")):
            pieces.append(self.target_image(f"{name}_{n}_break.png", size))
            n += 1
        if len(pieces) == 0:                 # 조각 그림이 없으면 과녁이 통째로 날아감
            pieces.append(self.target_image(filename, size))
        return pieces


def main():
    baudrate = 64_000_000           # 24MHz는 전송만 38ms라 느림. 화면이 깨지면 낮춤
    if len(sys.argv) > 1:
        baudrate = int(sys.argv[1])
    disp = init_display(baudrate)
    inp = Input()
    app = App()
    scene = MenuScene(app)

    last = time.perf_counter()
    fps_timer = last
    frames = 0
    print(f"SPI {baudrate / 1e6:.0f} MHz. Ctrl+C로 종료")
    try:
        while True:
            now = time.perf_counter()
            # 잠깐 멈췄다 돌아와도 칼이 한 번에 멀리 날아가지 않게 최대 0.1초로 제한함
            dt = min(now - last, 0.1)
            last = now

            inp.poll()
            next_scene = scene.update(dt, inp)
            if next_scene is not None:
                scene = next_scene
            disp.image(scene.draw())

            # 최적화 전후 비교용으로 1초마다 FPS를 출력함
            frames += 1
            if now - fps_timer >= 1.0:
                print(f"FPS: {frames / (now - fps_timer):.1f}")
                fps_timer = now
                frames = 0
    except KeyboardInterrupt:
        disp.image(Image.new("RGB", (SCREEN_W, SCREEN_H)))   # 마지막 화면이 남지 않게 지움
        print("\n종료")


if __name__ == "__main__":
    main()
