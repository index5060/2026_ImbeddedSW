"""이펙트. 모든 클래스가 update(dt), is_alive(), draw(frame)를 가져서 한 리스트로 관리함"""
import math
import random

from PIL import Image

from resources import RotationCache, paste_center
from config import DEBRIS_COUNT, GRAVITY, SCREEN_H, SPARK_TIME


class Particle:
    """중력을 받아 날아가며 도는 그림 (과녁 조각, 튕긴 칼)"""

    def __init__(self, rot, x, y, vx, vy, angle=0.0, spin=0.0):
        self.rot = rot               # 회전 캐시를 받아서 매 프레임 rotate()를 하지 않음
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.angle, self.spin = angle, spin

    def update(self, dt):
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angle += self.spin * dt

    def is_alive(self):
        return self.y < SCREEN_H + 80        # 그림 크기만큼 여유를 두고 화면 아래로 나가면 끝남

    def draw(self, frame):
        paste_center(frame, self.rot.get(self.angle), self.x, self.y)


class Spark:
    def __init__(self, img, x, y):
        self.img, self.x, self.y = img, x, y
        self.life = SPARK_TIME

    def update(self, dt):
        self.life -= dt

    def is_alive(self):
        return self.life > 0

    def draw(self, frame):
        paste_center(frame, self.img, self.x, self.y)


def make_shards(pieces, angle, cx, cy):
    """조각 그림은 과녁과 같은 크기라 겹치면 원래 과녁이 됨. 그래서 위치 계산이 필요 없음"""
    shards = []
    for piece in pieces:
        img = piece.rotate(-angle, resample=Image.BILINEAR)
        box = img.getbbox()
        if box is None:                                       # 빈 그림은 건너뜀
            continue
        img = img.crop(box)
        x = cx - piece.width / 2 + (box[0] + box[2]) / 2
        y = cy - piece.height / 2 + (box[1] + box[3]) / 2
        out = math.atan2(y - cy, x - cx)                      # 과녁 중심에서 조각 쪽 방향 (라디안)
        speed = random.uniform(80, 160)
        shards.append(Particle(RotationCache(img), x, y,
                               math.cos(out) * speed, math.sin(out) * speed - 180,   # -180: 살짝 위로 튀게 함
                               0, random.uniform(-300, 300)))
    return shards


def make_debris(img, cx, cy, radius):
    """과녁 그림에서 색을 뽑아서 테마마다 파편 색이 자동으로 바뀜"""
    w, h = img.size
    debris = []
    for _ in range(DEBRIS_COUNT):
        t = random.uniform(0, 2 * math.pi)
        d = radius * math.sqrt(random.random()) * 0.9        # sqrt를 써야 원 안에 고르게 퍼짐
        sx, sy = w / 2 + d * math.cos(t), h / 2 + d * math.sin(t)
        color = img.getpixel((int(sx), int(sy)))
        if color[3] < 200:                                   # 투명한 곳은 건너뜀
            continue
        size = random.randint(2, 4)
        dot = Image.new("RGBA", (size, size), color[:3] + (255,))
        speed = random.uniform(120, 280)
        debris.append(Particle(RotationCache(dot), cx - w / 2 + sx, cy - h / 2 + sy,
                               math.cos(t) * speed, math.sin(t) * speed - 150))
    return debris


def make_flash(img):
    """과녁 모양 그대로 흰색으로 칠함 (부서지는 순간 번쩍임)"""
    flash = Image.new("RGBA", img.size, (255, 255, 255, 255))
    flash.putalpha(img.getchannel("A"))
    return flash
