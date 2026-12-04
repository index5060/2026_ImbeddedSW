"""게임 규칙: 회전 과녁 + 칼 던지기 + 충돌 판정 + 스테이지 진행.

규칙:  스테이지마다 칼 8개를 꽂으면 과녁이 부서지고 다음 스테이지로 (stages.py)
       꽂힌 칼이나 보스의 장애물(가지·가시)에 부딪히면 실패
각도:  0° = 과녁 맨 아래, 시계 방향으로 증가

클래스
  Target      과녁 + 꽂힌 칼을 '그림 한 장'으로 합쳐서 관리 (해결책 2)
  Hud         점수·스테이지·남은 칼 표시. 바뀔 때만 다시 그림 (해결책 3)
  KnifeThrow  위 둘과 효과(effects.py)를 묶어 게임을 진행
"""
import math
import random

from PIL import Image, ImageDraw

from config import (BANNER_TIME, BG_COLOR, BREAK_TIME, DARK_GRAY, EMBED, FAIL_TIME,
                    FLASH_TIME, GOLD, KNIFE_LENGTH, KNIFE_READY_Y, KNIFE_SPEED, MIN_GAP,
                    RED, RELOAD_DELAY, SCREEN_H, SCREEN_W, SHAKE_PX, SHAKE_TIME, SPIKE_HALF,
                    TARGET_CX, TARGET_CY, TARGET_RADIUS, TARGET_SIZE, WHITE, knife_info)
from effects import Particle, Spark, make_debris, make_flash, make_shards
from resources import RotationCache, composite_center, paste_center
from stages import (KNIVES_PER_STAGE, STAGES, THEME_NAMES, obstacle_list,
                    rotation_speed, target_files)

SURFACE = TARGET_RADIUS - EMBED     # 과녁 중심 → 꽂힌 칼끝까지 거리


def angle_diff(a, b):
    """두 각도 사이의 최소 차이 (0~180도)."""
    d = abs(a - b) % 360
    return min(d, 360 - d)


def knife_position(angle, surface, knife_h, cx, cy):
    """중심 (cx, cy)인 과녁에 angle 방향으로 꽂힌 칼의 '칼 중심' 좌표."""
    t = math.radians(angle)
    dist = surface + knife_h / 2
    return cx - dist * math.sin(t), cy + dist * math.cos(t)


def bake(target_img, surface, knives):
    """해결책 2: 과녁 그림 + 꽂힌 칼들을 투명 캔버스 '한 장'으로 합친다.

    knives: [(과녁 기준 각도, 칼의 RotationCache), ...]
    → 매 프레임 칼 N개 + 과녁을 따로 돌리는 대신, 이 한 장만 돌리면 된다.
    """
    longest = max((rot.img.height for _, rot in knives), default=0)
    size = max(target_img.width, target_img.height, 2 * (surface + longest) + 20)
    size += size % 2                              # 짝수로 맞춰 중심이 정확히 가운데
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    c = size // 2
    for angle, rot in knives:                     # 칼을 먼저 → 칼끝이 과녁에 가려져 '박힌' 느낌
        x, y = knife_position(angle, surface, rot.img.height, c, c)
        composite_center(canvas, rot.get(angle), x, y)
    composite_center(canvas, target_img, c, c)
    return canvas


# =========================================================================
# 과녁
# =========================================================================
class Target:
    """회전하는 과녁 하나. 칼이 꽂힐 때만 그림을 새로 합치고(bake), 평소엔 회전 캐시에서 꺼내 그린다."""

    def __init__(self, images, spikes, knives):
        self.images = images          # 금 가는 단계별 그림 (보통 1장)
        self.spikes = spikes          # 튀어나온 장애물 각도 목록
        self.knives = knives          # 꽂힌 칼 [(과녁 기준 각도, Knife), ...]
        self.level = 0                # 지금 보여 줄 금 간 단계
        self.rebuild()

    def image(self):
        return self.images[self.level]

    def rebuild(self):
        canvas = bake(self.image(), SURFACE, [(a, k.rot) for a, k in self.knives])
        self.rot = RotationCache(canvas, expand=False)     # 예전 회전 이미지는 버리고 새로

    def add_knife(self, angle, knife, level):
        self.knives.append((angle, knife))
        self.level = min(level, len(self.images) - 1)
        self.rebuild()

    def is_blocked(self, spin_angle):
        """과녁이 spin_angle만큼 돌아 있을 때, 맨 아래(0°)에 칼이 꽂히면 부딪히는지."""
        for angle, _ in self.knives:
            if angle_diff(spin_angle + angle, 0) < MIN_GAP:
                return True
        for spike in self.spikes:
            if angle_diff(spin_angle + spike, 0) < SPIKE_HALF + MIN_GAP / 2:
                return True
        return False

    def draw(self, frame, spin_angle):
        paste_center(frame, self.rot.get(spin_angle), TARGET_CX, TARGET_CY)


# =========================================================================
# HUD
# =========================================================================
class Hud:
    """해결책 3: 화면 위쪽(스테이지·점수·진행 점)과 왼쪽 아래(남은 칼 아이콘)를
    투명 그림 한 장에 그려 두고, 내용이 바뀔 때만 다시 그린다."""

    def __init__(self, fonts, knife):
        self.font = fonts["hud"]
        self.knife = knife
        self.last = None              # 마지막으로 그린 내용
        self.img = None

    def get(self, stage_index, used, score):
        now = (stage_index, used, score)
        if now != self.last:
            self.last = now
            self.img = self.draw(stage_index, used, score)
        return self.img

    def draw(self, stage_index, used, score):
        img = Image.new("RGBA", (SCREEN_W, SCREEN_H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text((6, 4), STAGES[stage_index]["label"], font=self.font, fill=WHITE)
        d.text((SCREEN_W - 6, 4), str(score), font=self.font, fill=GOLD, anchor="ra")

        # 테마 진행 점 4개 (마지막 = 보스, 빨간색)
        first = stage_index - stage_index % 4
        for j in range(4):
            x, y = SCREEN_W / 2 + (j - 1.5) * 16, 11
            r = 5 if j == 3 else 4
            color = RED if j == 3 else WHITE
            i = first + j
            if i < stage_index:
                d.ellipse((x - r, y - r, x + r, y + r), fill=color)
            elif i == stage_index:
                d.ellipse((x - r - 1, y - r - 1, x + r + 1, y + r + 1), fill=GOLD)
            else:
                d.ellipse((x - r, y - r, x + r, y + r), outline=color if j == 3 else DARK_GRAY)

        # 남은 칼: 지금 고른 칼을 눕힌 작은 아이콘을 왼쪽 아래부터 위로 쌓음.
        # 다 쓴 칼(아래쪽부터)은 어두운 실루엣
        y = SCREEN_H - 6
        for i in range(KNIVES_PER_STAGE):
            icon = self.knife.icon_used if i < used else self.knife.icon
            y -= icon.height + 3
            img.alpha_composite(icon, (6, y))
        return img


# =========================================================================
# 게임
# =========================================================================
class KnifeThrow:
    def __init__(self, app, start_stage=0):
        """app: 저장 데이터·폰트·그림을 갖고 있는 main.App"""
        self.app = app
        self.fonts = app.fonts
        self.knife = app.knife(app.save.selected)       # 플레이어 칼
        self.background = Image.new("RGB", (SCREEN_W, SCREEN_H), BG_COLOR)
        self.hud = Hud(app.fonts, self.knife)
        self.restart(start_stage)

    def restart(self, stage_index=0):
        """새 게임: 점수까지 초기화."""
        self.score = 0               # 꽂은 칼 총 개수 (스테이지가 바뀌어도 유지)
        self.finished = False       # 실패 연출이 끝나거나 전부 클리어하면 True
        self.all_clear = False
        self.new_unlocks = []        # 이번에 해금된 칼 id (바깥에서 저장 후 비움)
        self.effects = []            # 파편·튕긴 칼·불꽃 (effects.py)
        self.start_stage(stage_index)

    # ---- 스테이지 --------------------------------------------------------
    def start_stage(self, index):
        self.stage_index = index
        self.stage = STAGES[index]
        size = self.stage.get("size", TARGET_SIZE)
        files = target_files(self.stage)
        images = [self.app.target_image(f, size) for f in files]
        # 부서질 때 쓸 조각 그림은 스테이지 시작 때 미리 불러 둠 (금 간 단계마다 따로)
        self.pieces = [self.app.target_pieces(f, size) for f in files]
        knives = [(a % 360, self.app.knife(k)) for a, k in obstacle_list(self.stage)]
        self.target = Target(images, self.stage.get("spikes", []), knives)
        self.hit_line = TARGET_CY + TARGET_RADIUS        # 과녁 맨 아래 y

        self.state = "PLAY"          # PLAY / BREAK / FAIL
        self.angle = 0.0             # 과녁 회전 각도
        self.speed = 0.0             # 현재 회전 속도 (도/초)
        self.stage_time = 0.0
        self.player_stuck = 0        # 이번 스테이지에서 플레이어가 꽂은 개수
        self.flying = []             # 날아가는 칼들의 중심 y
        self.reload_timer = 0.0
        self.state_timer = 0.0
        self.flash_timer = 0.0
        self.flash_img = None
        self.shake_timer = 0.0
        theme = THEME_NAMES[self.stage["theme"]]
        if self.stage.get("boss"):
            self.set_banner(f"{theme} BOSS!")
        else:
            self.set_banner(f"{theme} {self.stage['label']}")

    def set_banner(self, text, duration=BANNER_TIME):
        self.banner, self.banner_timer = text, duration

    # ---- 입력 ------------------------------------------------------------
    def throw(self):
        if self.state == "PLAY" and self.reload_timer <= 0:
            self.flying.append(float(KNIFE_READY_Y))
            self.reload_timer = RELOAD_DELAY

    # ---- 업데이트 --------------------------------------------------------
    def update(self, dt):
        if self.finished:
            return
        self.stage_time += dt
        self.speed = rotation_speed(self.stage["rotation"], self.stage_time)
        self.angle = (self.angle + self.speed * dt) % 360
        self.reload_timer -= dt
        self.flash_timer -= dt
        self.shake_timer -= dt
        self.banner_timer -= dt
        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if e.alive]

        if self.state == "PLAY":
            self.update_flying(dt)
            return
        self.state_timer -= dt
        if self.state_timer > 0:
            return
        if self.state == "FAIL":
            self.finished = True                    # 실패 화면에서 멈춤
        elif self.stage_index + 1 < len(STAGES):
            self.start_stage(self.stage_index + 1)   # 다음 스테이지
        else:
            self.all_clear = self.finished = True   # 12스테이지 전부 클리어

    def update_flying(self, dt):
        still_flying = []
        for y in self.flying:
            y -= KNIFE_SPEED * dt
            tip_y = y - KNIFE_LENGTH / 2
            if tip_y > self.hit_line:          # 아직 과녁에 안 닿음
                still_flying.append(y)
                continue

            # ① 이번 프레임에 경계를 지나감 → 닿은 '순간'의 과녁 각도로 되돌려서 판정
            overshoot = self.hit_line - tip_y
            hit_angle = self.angle - self.speed * (overshoot / KNIFE_SPEED)

            # ② 꽂힌 칼·장애물과 겹치면 실패
            if self.target.is_blocked(hit_angle):
                self.fail(self.hit_line + KNIFE_LENGTH / 2)
                return

            # ③ 꽂힘: 과녁 기준 각도로 저장하고 과녁 그림을 새로 합침
            self.player_stuck += 1
            self.score += 1
            level = self.player_stuck * len(self.target.images) // KNIVES_PER_STAGE
            self.target.add_knife((-hit_angle) % 360, self.knife, level)
            self.effects.append(Spark(self.app.spark, TARGET_CX, self.hit_line))
            if self.player_stuck >= KNIVES_PER_STAGE:
                self.break_target()
                return
        self.flying = still_flying

    def fail(self, y):
        """꽂힌 칼에 부딪힘 → 칼이 빙글빙글 튕겨 나감."""
        self.state, self.state_timer = "FAIL", FAIL_TIME
        self.flying = []
        self.effects.append(Particle(self.knife.rot, TARGET_CX, y,
                                     random.choice((-1, 1)) * 60, 250, 0, 720))

    def break_target(self):
        """과녁을 조각 + 파편으로 부수고, 꽂힌 칼들도 떨어뜨림."""
        self.state, self.state_timer = "BREAK", BREAK_TIME
        self.flying = []

        reward = self.stage.get("reward")
        if reward:                                       # 보스 처치 → 테마 칼 해금
            self.new_unlocks.append(reward)
            self.set_banner(f"{knife_info(reward)['name']} KNIFE UNLOCKED!", BREAK_TIME)

        img = self.target.image().rotate(-self.angle, resample=Image.BILINEAR)
        self.effects += make_shards(self.pieces[self.target.level], self.angle, TARGET_CX, TARGET_CY)
        self.effects += make_debris(img, TARGET_CX, TARGET_CY, TARGET_RADIUS)
        self.flash_img = make_flash(img)
        self.flash_timer = FLASH_TIME
        self.shake_timer = SHAKE_TIME

        for angle, knife in self.target.knives:          # 꽂힌 칼은 바깥쪽으로 튕겨 나감
            world = self.angle + angle
            x, y = knife_position(world, SURFACE, knife.img.height, TARGET_CX, TARGET_CY)
            t = math.radians(world)
            self.effects.append(Particle(knife.rot, x, y,
                                         -math.sin(t) * 150, math.cos(t) * 150 - 150,
                                         world, random.uniform(-360, 360)))

    # ---- 그리기 ----------------------------------------------------------
    def draw(self, show_fail=True):
        frame = self.background.copy()

        if self.state != "BREAK":
            self.target.draw(frame, self.angle)          # 과녁 + 꽂힌 칼 = 한 번에
        for y in self.flying:
            paste_center(frame, self.knife.img, TARGET_CX, y)
        for e in self.effects:
            e.draw(frame)
        if self.flash_timer > 0:
            paste_center(frame, self.flash_img, TARGET_CX, TARGET_CY)
        if self.state == "PLAY" and self.reload_timer <= 0:
            paste_center(frame, self.knife.img, TARGET_CX, KNIFE_READY_Y)   # 대기 칼 = 조준 커서

        if self.shake_timer > 0:
            # 남은 시간에 비례해 약해지는 흔들림: 프레임 전체를 살짝 밀어서 다시 붙임
            amp = SHAKE_PX * self.shake_timer / SHAKE_TIME
            shaken = self.background.copy()
            shaken.paste(frame, (round(random.uniform(-amp, amp)), round(random.uniform(-amp, amp))))
            frame = shaken

        hud = self.hud.get(self.stage_index, self.player_stuck, self.score)
        frame.paste(hud, (0, 0), hud)

        d = ImageDraw.Draw(frame)
        if self.banner_timer > 0 and self.state != "FAIL":
            d.text((SCREEN_W / 2, 162), self.banner, font=self.fonts["menu"], fill=GOLD,
                   anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0))
        if self.state == "FAIL" and show_fail:
            d.text((SCREEN_W / 2, 175), "FAIL", font=self.fonts["big"], fill=RED, anchor="mm")
        return frame
