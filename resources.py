"""이미지·폰트 불러오기 + 회전 이미지 캐시(해결책 1)."""
import os

from PIL import Image, ImageDraw, ImageFont

from config import (EFFECT_DIR, FONT_PATH, HUD_ICON_LEN, KNIFE_DIR,
                    KNIFE_LENGTH, ROT_STEP, SPARK_FILE,
                    TARGET_DIR, knife_info)


# =========================================================================
# 그림 붙이기 / 크기 바꾸기
# =========================================================================
def paste_center(frame, sprite, cx, cy):
    """sprite의 중심이 (cx, cy)에 오도록 붙인다. (화면 밖으로 나가도 OK)"""
    frame.paste(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)), sprite)


def composite_center(canvas, sprite, cx, cy):
    """투명한 RGBA 캔버스 위에 겹쳐 그리기. paste와 달리 가장자리가 검게 번지지 않는다.
    (sprite가 캔버스 안에 다 들어가야 함)"""
    canvas.alpha_composite(sprite, (round(cx - sprite.width / 2), round(cy - sprite.height / 2)))


def scale(sprite, factor):
    w = max(1, round(sprite.width * factor))
    h = max(1, round(sprite.height * factor))
    return sprite.resize((w, h), Image.LANCZOS)


def silhouette(sprite, color=(65, 65, 80)):
    """모양(알파)만 남기고 한 가지 색으로 칠함. 잠긴 칼, 다 쓴 칼 표시에 사용."""
    out = Image.new("RGBA", sprite.size, color + (255,))
    out.putalpha(sprite.getchannel("A"))
    return out


# =========================================================================
# 해결책 1: 회전 이미지 캐시
# =========================================================================
class RotationCache:
    """매 프레임 rotate()를 하지 않도록, 각도별 회전 이미지를 저장해 두고 재사용한다.

    - 각도를 ROT_STEP(3도) 단위로 반올림 → 한 그림당 최대 120장
    - 처음 필요할 때 한 번만 만든다 (시작할 때 120장을 한꺼번에 만들면 화면이 멈춤)
    """

    def __init__(self, img, expand=True):
        self.img = img               # 회전 전 원본 (각도 0)
        self.expand = expand         # True: 돌려도 잘리지 않게 그림 크기를 키움
        self.images = {}             # 단계 번호 → 회전된 그림

    def get(self, angle):
        """시계 방향으로 angle도 돌린 그림."""
        key = round(angle / ROT_STEP) % (360 // ROT_STEP)
        if key not in self.images:
            # Pillow rotate(+)는 반시계 방향 → 시계 방향으로 돌리려고 마이너스
            self.images[key] = self.img.rotate(-key * ROT_STEP, resample=Image.BILINEAR,
                                               expand=self.expand)
        return self.images[key]


# =========================================================================
# 과녁 / 칼 / 이펙트 그림
# =========================================================================
def load_target_image(filename, size):
    """과녁 PNG를 size x size 크기로 불러온다."""
    img = Image.open(os.path.join(TARGET_DIR, filename)).convert("RGBA")
    if img.size != (size, size):
        img = img.resize((size, size), Image.LANCZOS)
    return img


def load_upright_knife(path, upright):
    """칼 PNG → 칼끝이 위로 오게 돌리고 → 빈 곳 잘라내고 → 길이를 KNIFE_LENGTH로 맞춤."""
    img = Image.open(path).convert("RGBA")
    img = img.rotate(upright, resample=Image.BICUBIC, expand=True)
    img = img.crop(img.getbbox())
    return scale(img, KNIFE_LENGTH / img.height)


def placeholder_knife(length=KNIFE_LENGTH):
    """아직 그림 파일이 없는 칼 → 간단한 칼 모양을 코드로 그림."""
    w = 12
    img = Image.new("RGBA", (w, length), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    blade = int(length * 0.65)
    d.polygon([(w / 2, 0), (w - 2, blade), (2, blade)], fill=(200, 205, 215, 255))   # 칼날
    d.rectangle((3, blade, w - 4, length - 1), fill=(120, 80, 50, 255))              # 손잡이
    return img


class Knife:
    """칼 한 종류: 세워진 그림 + 회전 캐시 + HUD용 작은 아이콘(해결책 3)."""

    def __init__(self, knife_id):
        info = knife_info(knife_id)
        self.id = info["id"]
        self.name = info["name"]
        path = os.path.join(KNIFE_DIR, info["file"])
        if os.path.exists(path):
            self.img = load_upright_knife(path, info["upright"])
        else:
            self.img = placeholder_knife()
        self.rot = RotationCache(self.img)
        # HUD 아이콘: 가는 칼도 잘 보이게 눕혀서(칼끝이 왼쪽) 작게 줄임
        self.icon = scale(self.img.rotate(90, expand=True), HUD_ICON_LEN / self.img.height)
        self.icon_used = silhouette(self.icon)


def load_spark():
    """칼이 꽂힐 때 보일 불꽃. assets/images/effects/hit.png가 없으면 코드로 그린다."""
    path = os.path.join(EFFECT_DIR, SPARK_FILE)
    if os.path.exists(path):
        img = Image.open(path).convert("RGBA")
        return scale(img, 24 / max(img.size))
    size = 20
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size / 2
    d.line((c, 0, c, size), fill=(255, 240, 150, 255), width=2)        # 세로
    d.line((0, c, size, c), fill=(255, 240, 150, 255), width=2)        # 가로
    d.line((4, 4, size - 4, size - 4), fill=(255, 255, 255, 255), width=1)
    d.line((4, size - 4, size - 4, 4), fill=(255, 255, 255, 255), width=1)
    return img


# =========================================================================
# 폰트
# =========================================================================
def load_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default()


def make_fonts():
    return {
        "title": load_font(22),
        "menu": load_font(16),
        "hud": load_font(14),
        "small": load_font(13),
        "tiny": load_font(10),
        "big": load_font(26),
        "huge": load_font(48),
    }

