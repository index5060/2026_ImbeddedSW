"""그림, 폰트를 불러오고 바로 쓸 수 있게 다듬음"""
import os

from PIL import Image, ImageDraw, ImageFont

from config import (EFFECT_DIR, FONT_PATH, HUD_ICON_LEN, KNIFE_DIR,
                    KNIFE_LENGTH, ROT_STEP, SPARK_FILE,
                    TARGET_DIR, knife_info)


def paste_center(frame, sprite, cx, cy):
    """paste()는 왼쪽 위 기준이라 중심 기준으로 붙이려고 만듦. 화면 밖으로 나가도 괜찮음"""
    frame.paste(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)), sprite)


def composite_center(canvas, sprite, cx, cy):
    """투명 그림끼리 겹칠 때 씀. paste()로 하면 가장자리가 검게 번짐. 캔버스 밖으로 나가면 오류남"""
    canvas.alpha_composite(sprite, (round(cx - sprite.width / 2), round(cy - sprite.height / 2)))


def scale(sprite, factor):
    w = max(1, round(sprite.width * factor))       # 0픽셀이 되지 않게 최소 1
    h = max(1, round(sprite.height * factor))
    return sprite.resize((w, h), Image.LANCZOS)


def silhouette(sprite, color=(65, 65, 80)):
    """모양만 남기고 한 색으로 칠함 (잠긴 칼, 다 쓴 칼)"""
    out = Image.new("RGBA", sprite.size, color + (255,))
    out.putalpha(sprite.getchannel("A"))
    return out


class RotationCache:
    """rotate()가 느려서 각도별로 한 번만 돌리고 저장해 둠

    시작할 때 한꺼번에 만들면 화면이 멈춰서 처음 필요할 때 만듦
    """

    def __init__(self, img, expand=True):
        self.img = img
        self.expand = expand         # True면 돌려도 모서리가 잘리지 않게 그림을 키움
        self.images = {}

    def get(self, angle):
        key = round(angle / ROT_STEP) % (360 // ROT_STEP)   # 3도 단위로 반올림한 번호
        if key not in self.images:
            # Pillow는 반시계 방향이 +라서 시계 방향으로 돌리려고 -를 붙임
            self.images[key] = self.img.rotate(-key * ROT_STEP, resample=Image.BILINEAR,
                                               expand=self.expand)
        return self.images[key]


def load_target_image(filename, size):
    img = Image.open(os.path.join(TARGET_DIR, filename)).convert("RGBA")
    if img.size != (size, size):
        img = img.resize((size, size), Image.LANCZOS)
    return img


def load_upright_knife(path, upright):
    """그림마다 방향과 크기가 달라서 칼끝을 위로 세우고 길이를 맞춤"""
    img = Image.open(path).convert("RGBA")
    img = img.rotate(upright, resample=Image.BICUBIC, expand=True)
    img = img.crop(img.getbbox())                # 돌리면서 생긴 빈 곳을 잘라냄
    return scale(img, KNIFE_LENGTH / img.height)


def placeholder_knife(length=KNIFE_LENGTH):
    """칼 그림 파일이 없어도 게임이 돌아가게 임시 칼을 그림"""
    w = 12
    img = Image.new("RGBA", (w, length), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    blade = int(length * 0.65)
    d.polygon([(w / 2, 0), (w - 2, blade), (2, blade)], fill=(200, 205, 215, 255))   # 칼날
    d.rectangle((3, blade, w - 4, length - 1), fill=(120, 80, 50, 255))              # 손잡이
    return img


class Knife:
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
        # 세운 채로 줄이면 가는 칼은 선처럼 보여서 눕혀서 아이콘을 만듦
        self.icon = scale(self.img.rotate(90, expand=True), HUD_ICON_LEN / self.img.height)
        self.icon_used = silhouette(self.icon)


def load_spark():
    """hit.png가 없으면 별 모양을 직접 그림"""
    path = os.path.join(EFFECT_DIR, SPARK_FILE)
    if os.path.exists(path):
        img = Image.open(path).convert("RGBA")
        return scale(img, 24 / max(img.size))
    size = 20
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size / 2
    d.line((c, 0, c, size), fill=(255, 240, 150, 255), width=2)
    d.line((0, c, size, c), fill=(255, 240, 150, 255), width=2)
    d.line((4, 4, size - 4, size - 4), fill=(255, 255, 255, 255), width=1)
    d.line((4, size - 4, size - 4, 4), fill=(255, 255, 255, 255), width=1)
    return img


def load_font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default()          # 폰트 파일이 없어도 글자는 나오게 함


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
