"""게임 전체에서 같이 쓰는 설정값. 숫자를 바꿔 보며 튜닝할 때는 이 파일만 고치면 된다."""
import os

# ---- 경로 ----------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "assets", "images")
TARGET_DIR = os.path.join(IMG_DIR, "target")
KNIFE_DIR = os.path.join(IMG_DIR, "knifes")
EFFECT_DIR = os.path.join(IMG_DIR, "effects")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ---- 화면 ----------------------------------------------------------------
SCREEN_W, SCREEN_H = 240, 240
BG_COLOR = (30, 30, 40)
WHITE = (255, 255, 255)
GRAY = (130, 130, 150)
DARK_GRAY = (90, 90, 110)
GOLD = (255, 205, 80)
RED = (230, 70, 70)

# ---- 과녁 ----------------------------------------------------------------
TARGET_CX, TARGET_CY = SCREEN_W // 2, 75
TARGET_RADIUS = 59              # 과녁 '몸통' 반지름 (px). 칼이 꽂히는 위치
TARGET_SIZE = 120               # 과녁 그림의 기본 크기 (px). 보스처럼 큰 그림은 stages.py의 size로 지정
SPIKE_HALF = 8.5                # 보스 장애물(가지·가시) 하나의 반폭 (도)

# ---- 칼 ------------------------------------------------------------------
KNIFE_LENGTH = 60               # 화면에 보일 칼 길이 (px)
KNIFE_READY_Y = 205             # 대기 중인 칼의 중심 y
KNIFE_SPEED = 700.0             # 날아가는 속도 (px/초)
RELOAD_DELAY = 0.15             # 던진 뒤 다음 칼이 나타날 때까지 (초)
EMBED = 8                       # 칼끝이 과녁 안으로 박히는 깊이 (px)
MIN_GAP = 9.0                   # 꽂힌 칼과 이 각도(도)보다 가까우면 충돌
HUD_ICON_LEN = 32               # HUD에 보일 남은 칼 아이콘 길이 (px, 눕혀서 표시)

# ---- 최적화 (해결책 1) -----------------------------------------------------
ROT_STEP = 3                    # 회전 이미지를 몇 도 간격으로 저장할지 (3도 → 최대 120장). 360의 약수

# ---- 연출 ----------------------------------------------------------------
GRAVITY = 900.0                 # 파편·튕긴 칼이 떨어지는 가속도 (px/초²)
BREAK_TIME = 1.0                # 부서지는 연출 시간 (초)
FAIL_TIME = 1.5                 # 실패 연출 시간 (초)
BANNER_TIME = 1.3               # "FOREST 1-2" 같은 안내 문구 표시 시간 (초)
DEBRIS_COUNT = 16               # 작은 파편 개수
FLASH_TIME = 0.08               # 부서지는 순간 하얗게 번쩍이는 시간 (초)
SHAKE_TIME = 0.25               # 화면 흔들림 시간 (초)
SHAKE_PX = 5                    # 화면 흔들림 최대 폭 (px)
SPARK_TIME = 0.12               # 칼이 꽂힐 때 불꽃 이펙트 표시 시간 (초)
SPARK_FILE = "hit.png"          # assets/images/effects/ 안의 불꽃 그림 (없으면 코드로 그림)

# ---- 칼 목록 -------------------------------------------------------------
# file   : assets/images/knifes/ 안의 파일 이름 (아직 없으면 임시 모양으로 표시)
# upright: 칼끝이 위를 향하도록 돌릴 각도 (반시계, 도). 처음부터 세워진 그림이면 0
# unlock : 해금 조건 설명 (None = 처음부터 사용 가능)
KNIVES = [
    {"id": "basic",  "name": "BASIC",  "file": "knife1.png",       "upright": 203.1, "unlock": None},
    {"id": "forest", "name": "FOREST", "file": "knife_forest.png", "upright": 0,     "unlock": "Beat the Forest boss"},
    {"id": "ice",    "name": "ICE",    "file": "knife_ice.png",    "upright": 0,     "unlock": "Beat the Ice boss"},
    {"id": "castle", "name": "CASTLE", "file": "knife_castle.png", "upright": 0,     "unlock": "Beat the Castle boss"},
]


def knife_info(knife_id):
    for k in KNIVES:
        if k["id"] == knife_id:
            return k
    return KNIVES[0]
