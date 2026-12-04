"""연출용 효과: 날아가는 파편·칼, 꽂힐 때 불꽃, 부서질 때 번쩍임.

모든 효과는 같은 모양을 가진다.
  update(dt)   시간 진행
  alive        아직 보여야 하면 True (False가 되면 게임에서 지움)
  draw(frame)  화면에 그리기
"""
import math
import random

from PIL import Image

from resources import RotationCache, paste_center
from config import DEBRIS_COUNT, GRAVITY, SCREEN_H, SPARK_TIME


class Particle:
    """중력을 받아 날아가며 빙글빙글 도는 그림 (과녁 조각, 튕겨 나간 칼 등)."""

    def __init__(self, rot, x, y, vx, vy, angle=0.0, spin=0.0):
        self.rot = rot               # RotationCache → 회전 그림을 매번 새로 만들지 않음
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.angle, self.spin = angle, spin

    def update(self, dt):
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angle += self.spin * dt

    @property
    def alive(self):
        return self.y < SCREEN_H + 80        # 화면 아래로 사라지면 끝

    def draw(self, frame):
        paste_center(frame, self.rot.get(self.angle), self.x, self.y)


class Spark:
    """칼이 꽂히는 자리에 잠깐 보이는 불꽃 (해결책 4: PNG 이펙트)."""

    def __init__(self, img, x, y):
        self.img, self.x, self.y = img, x, y
        self.life = SPARK_TIME

    def update(self, dt):
        self.life -= dt

    @property
    def alive(self):
        return self.life > 0

    def draw(self, frame):
        paste_center(frame, self.img, self.x, self.y)


def make_shards(pieces, angle, cx, cy):
    """미리 잘라 둔 조각 그림(원래이름_번호_break.png)을 사방으로 날린다. (해결책 1)

    pieces: 과녁과 같은 크기의 투명 그림들. 각 그림에는 자기 조각 부분만 그려져 있어서
            전부 같은 자리에 겹치면 원래 과녁이 된다 → 위치를 따로 계산할 필요가 없음
    angle:  지금 과녁이 돌아간 각도
    """
    shards = []
    for piece in pieces:
        img = piece.rotate(-angle, resample=Image.BILINEAR)   # 과녁이 돈 만큼 같이 돌림
        box = img.getbbox()                                   # 조각이 실제로 있는 영역
        if box is None:
            continue
        img = img.crop(box)
        x = cx - piece.width / 2 + (box[0] + box[2]) / 2      # 조각 중심의 화면 위치
        y = cy - piece.height / 2 + (box[1] + box[3]) / 2
        out = math.atan2(y - cy, x - cx)                      # 과녁 중심 → 조각 중심 방향
        speed = random.uniform(80, 160)
        shards.append(Particle(RotationCache(img), x, y,
                               math.cos(out) * speed, math.sin(out) * speed - 180,   # 바깥쪽 + 살짝 위로
                               0, random.uniform(-300, 300)))
    return shards


def make_debris(img, cx, cy, radius):
    """과녁에서 색을 뽑아 만든 작은 점들 → 테마 색 파편이 자동으로 나온다."""
    w, h = img.size
    debris = []
    for _ in range(DEBRIS_COUNT):
        t = random.uniform(0, 2 * math.pi)
        d = radius * math.sqrt(random.random()) * 0.9        # 원 안의 무작위 점
        sx, sy = w / 2 + d * math.cos(t), h / 2 + d * math.sin(t)
        color = img.getpixel((int(sx), int(sy)))
        if color[3] < 200:                                   # 투명한 곳이면 건너뜀
            continue
        size = random.randint(2, 4)
        dot = Image.new("RGBA", (size, size), color[:3] + (255,))
        speed = random.uniform(120, 280)
        debris.append(Particle(RotationCache(dot), cx - w / 2 + sx, cy - h / 2 + sy,
                               math.cos(t) * speed, math.sin(t) * speed - 150))
    return debris


def make_flash(img):
    """과녁 모양 그대로의 흰색 실루엣 (부서지는 순간 번쩍임)."""
    flash = Image.new("RGBA", img.size, (255, 255, 255, 255))
    flash.putalpha(img.getchannel("A"))
    return flash
