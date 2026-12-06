"""게임 설정값을 한곳에 모아 둠"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "assets", "images")
TARGET_DIR = os.path.join(IMG_DIR, "target")
KNIFE_DIR = os.path.join(IMG_DIR, "knifes")
EFFECT_DIR = os.path.join(IMG_DIR, "effects")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SCREEN_W, SCREEN_H = 240, 240
BG_COLOR = (30, 30, 40)
WHITE = (255, 255, 255)
GRAY = (130, 130, 150)
DARK_GRAY = (90, 90, 110)
GOLD = (255, 205, 80)
RED = (230, 70, 70)

TARGET_CX, TARGET_CY = SCREEN_W // 2, 75
TARGET_RADIUS = 59              # 칼이 꽂히는 원의 반지름 (px)
TARGET_SIZE = 120               # 보스처럼 큰 그림은 stages.py의 size로 따로 지정함
SPIKE_HALF = 8.5                # 보스 장애물 반폭 (도)

KNIFE_LENGTH = 60               # px
KNIFE_READY_Y = 205
KNIFE_SPEED = 700.0             # px/초
RELOAD_DELAY = 0.15             # 초
EMBED = 8                       # 칼끝이 과녁 안으로 들어가는 깊이 (px)
MIN_GAP = 9.0                   # 꽂힌 칼과 이 각도보다 가까우면 충돌함
HUD_ICON_LEN = 32

# 360의 약수여야 함. 작을수록 부드럽지만 저장하는 그림이 늘어남
ROT_STEP = 3

GRAVITY = 900.0                 # px/초²
BREAK_TIME = 1.0                # 초
FAIL_TIME = 1.5
BANNER_TIME = 1.3
DEBRIS_COUNT = 16
FLASH_TIME = 0.08
SHAKE_TIME = 0.25
SHAKE_PX = 5
SPARK_TIME = 0.12
SPARK_FILE = "hit.png"          # 없으면 코드로 별 모양을 그림

# upright: 그림마다 칼 방향이 달라서 칼끝이 위로 오게 돌릴 각도를 따로 적음
KNIVES = [
    {"id": "basic",  "name": "BASIC",  "file": "knife1.png",       "upright": 203.1, "unlock": None},
    {"id": "forest", "name": "FOREST", "file": "knife_forest.png", "upright": 44.9,  "unlock": "Beat the Forest boss"},
    {"id": "ice",    "name": "ICE",    "file": "knife_ice.png",    "upright": 225.3, "unlock": "Beat the Ice boss"},
    {"id": "castle", "name": "CASTLE", "file": "knife_castle.png", "upright": 133.7, "unlock": "Beat the Castle boss"},
]


def knife_info(knife_id):
    for k in KNIVES:
        if k["id"] == knife_id:
            return k
    return KNIVES[0]            # 모르는 id면 기본 칼을 돌려줌
