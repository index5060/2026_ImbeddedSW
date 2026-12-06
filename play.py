"""게임 한 판의 규칙: 과녁 회전, 칼 던지기, 충돌 판정, 스테이지 진행"""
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

SURFACE = TARGET_RADIUS - EMBED     # 과녁 중심에서 꽂힌 칼끝까지 거리


def angle_diff(a, b):
    """350도와 10도의 차이를 340이 아니라 20으로 계산함"""
    d = abs(a - b) % 360
    return min(d, 360 - d)


def knife_position(angle, surface, knife_h, cx, cy):
    # 0도가 맨 아래라서 sin, cos 부호가 수학 좌표계와 다름
    t = math.radians(angle)
    dist = surface + knife_h / 2
    return cx - dist * math.sin(t), cy + dist * math.cos(t)


def bake(target_img, surface, knives):
    """과녁과 꽂힌 칼을 그림 한 장으로 합침

    칼마다 따로 돌리면 칼이 늘수록 느려져서, 꽂힐 때 한 번만 합치고 매 프레임에는 이 한 장만 돌림
    knives: [(각도, 칼 RotationCache), ...]
    """
    longest = 0
    for angle, rot in knives:
        if rot.img.height > longest:
            longest = rot.img.height

    # 칼이 꽂혀 바깥으로 튀어나와도 잘리지 않을 만큼 캔버스를 크게 잡음
    size = max(target_img.width, target_img.height, 2 * (surface + longest) + 20)
    size += size % 2                              # 짝수여야 중심이 정확히 가운데에 옴
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    c = size // 2
    for angle, rot in knives:                     # 칼을 먼저 그려야 칼끝이 과녁에 가려져 박힌 것처럼 보임
        x, y = knife_position(angle, surface, rot.img.height, c, c)
        composite_center(canvas, rot.get(angle), x, y)
    composite_center(canvas, target_img, c, c)
    return canvas


class Target:
    def __init__(self, images, spikes, knives):
        self.images = images          # 금 가는 단계별 그림
        self.spikes = spikes
        self.knives = knives          # [(과녁 기준 각도, Knife), ...]
        self.level = 0
        self.rebuild()

    def image(self):
        return self.images[self.level]

    def rebuild(self):
        """칼이 꽂힐 때만 부름. 회전 캐시도 새로 만들어서 예전 그림은 버려짐"""
        knife_rots = []
        for angle, knife in self.knives:
            knife_rots.append((angle, knife.rot))
        canvas = bake(self.image(), SURFACE, knife_rots)
        self.rot = RotationCache(canvas, expand=False)   # 정사각형 캔버스라 키울 필요 없음

    def add_knife(self, angle, knife, level):
        self.knives.append((angle, knife))
        self.level = min(level, len(self.images) - 1)
        self.rebuild()

    def is_blocked(self, spin_angle):
        """칼은 항상 맨 아래(0도)에 꽂히므로 과녁이 돈 각도를 더해서 비교함"""
        for angle, _ in self.knives:
            if angle_diff(spin_angle + angle, 0) < MIN_GAP:
                return True
        for spike in self.spikes:
            if angle_diff(spin_angle + spike, 0) < SPIKE_HALF + MIN_GAP / 2:
                return True
        return False

    def draw(self, frame, spin_angle):
        paste_center(frame, self.rot.get(spin_angle), TARGET_CX, TARGET_CY)


class Hud:
    """화면이 작아서 글자 대신 아이콘과 점으로 표시함. 값이 바뀔 때만 다시 그림"""

    def __init__(self, fonts, knife):
        self.font = fonts["hud"]
        self.knife = knife
        self.last = None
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

        # 테마 안에서의 진행 점 4개. 마지막은 보스라 빨간색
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

        # 남은 칼은 아래부터 쌓고, 쓴 칼은 어둡게 함
        y = SCREEN_H - 6
        for i in range(KNIVES_PER_STAGE):
            icon = self.knife.icon_used if i < used else self.knife.icon
            y -= icon.height + 3
            img.alpha_composite(icon, (6, y))
        return img


class KnifeThrow:
    def __init__(self, app, start_stage=0):
        self.app = app
        self.fonts = app.fonts
        self.knife = app.knife(app.save.selected)
        self.background = Image.new("RGB", (SCREEN_W, SCREEN_H), BG_COLOR)
        self.hud = Hud(app.fonts, self.knife)
        self.restart(start_stage)

    def restart(self, stage_index=0):
        self.score = 0               # 스테이지가 바뀌어도 이어짐
        self.finished = False
        self.all_clear = False
        self.new_unlocks = []        # 바깥(GameScene)에서 저장하고 비움
        self.effects = []
        self.start_stage(stage_index)

    def start_stage(self, index):
        self.stage_index = index
        self.stage = STAGES[index]
        size = self.stage.get("size", TARGET_SIZE)
        files = target_files(self.stage)

        # 부서질 때 끊기지 않게 조각 그림도 미리 불러 둠
        images = []
        self.pieces = []
        for f in files:
            images.append(self.app.target_image(f, size))
            self.pieces.append(self.app.target_pieces(f, size))

        knives = []
        for angle, knife_id in obstacle_list(self.stage):
            knives.append((angle % 360, self.app.knife(knife_id)))

        self.target = Target(images, self.stage.get("spikes", []), knives)
        self.hit_line = TARGET_CY + TARGET_RADIUS        # 칼끝이 이 y에 닿으면 꽂힘

        self.state = "PLAY"          # PLAY / BREAK / FAIL
        self.angle = 0.0
        self.speed = 0.0
        self.stage_time = 0.0
        self.player_stuck = 0
        self.flying = []             # 날아가는 칼들의 y 위치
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
        self.banner = text
        self.banner_timer = duration

    def throw(self):
        # 연타해도 RELOAD_DELAY마다 하나씩만 나감
        if self.state == "PLAY" and self.reload_timer <= 0:
            self.flying.append(float(KNIFE_READY_Y))
            self.reload_timer = RELOAD_DELAY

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

        alive = []
        for e in self.effects:
            e.update(dt)
            if e.is_alive():
                alive.append(e)
        self.effects = alive

        if self.state == "PLAY":
            self.update_flying(dt)
            return
        # BREAK, FAIL은 연출 시간이 끝난 뒤에 다음으로 넘어감
        self.state_timer -= dt
        if self.state_timer > 0:
            return
        if self.state == "FAIL":
            self.finished = True
        elif self.stage_index + 1 < len(STAGES):
            self.start_stage(self.stage_index + 1)
        else:
            self.all_clear = True
            self.finished = True

    def update_flying(self, dt):
        still_flying = []
        for y in self.flying:
            y -= KNIFE_SPEED * dt
            tip_y = y - KNIFE_LENGTH / 2
            if tip_y > self.hit_line:
                still_flying.append(y)
                continue

            # 한 프레임에 칼이 경계를 지나쳐 버리므로, 실제로 닿은 순간의 과녁 각도로 되돌려서 판정함
            overshoot = self.hit_line - tip_y
            hit_angle = self.angle - self.speed * (overshoot / KNIFE_SPEED)

            if self.target.is_blocked(hit_angle):
                self.fail(self.hit_line + KNIFE_LENGTH / 2)
                return

            self.player_stuck += 1
            self.score += 1
            level = self.player_stuck * len(self.target.images) // KNIVES_PER_STAGE
            # 과녁과 같이 돌아야 해서 화면 각도가 아니라 과녁 기준 각도로 저장함
            self.target.add_knife((-hit_angle) % 360, self.knife, level)
            self.effects.append(Spark(self.app.spark, TARGET_CX, self.hit_line))
            if self.player_stuck >= KNIVES_PER_STAGE:
                self.break_target()
                return
        self.flying = still_flying

    def fail(self, y):
        self.state = "FAIL"
        self.state_timer = FAIL_TIME
        self.flying = []
        # 부딪힌 칼이 좌우 중 한쪽으로 돌면서 떨어짐
        self.effects.append(Particle(self.knife.rot, TARGET_CX, y,
                                     random.choice((-1, 1)) * 60, 250, 0, 720))

    def break_target(self):
        self.state = "BREAK"
        self.state_timer = BREAK_TIME
        self.flying = []

        reward = self.stage.get("reward")
        if reward:
            self.new_unlocks.append(reward)
            self.set_banner(f"{knife_info(reward)['name']} KNIFE UNLOCKED!", BREAK_TIME)

        img = self.target.image().rotate(-self.angle, resample=Image.BILINEAR)
        self.effects += make_shards(self.pieces[self.target.level], self.angle, TARGET_CX, TARGET_CY)
        self.effects += make_debris(img, TARGET_CX, TARGET_CY, TARGET_RADIUS)
        self.flash_img = make_flash(img)
        self.flash_timer = FLASH_TIME
        self.shake_timer = SHAKE_TIME

        # 꽂혀 있던 칼은 과녁 바깥쪽으로 튕겨 나감
        for angle, knife in self.target.knives:
            world = self.angle + angle
            x, y = knife_position(world, SURFACE, knife.img.height, TARGET_CX, TARGET_CY)
            t = math.radians(world)
            self.effects.append(Particle(knife.rot, x, y,
                                         -math.sin(t) * 150, math.cos(t) * 150 - 150,
                                         world, random.uniform(-360, 360)))

    def draw(self, show_fail=True):
        frame = self.background.copy()

        if self.state != "BREAK":
            self.target.draw(frame, self.angle)
        for y in self.flying:
            paste_center(frame, self.knife.img, TARGET_CX, y)
        for e in self.effects:
            e.draw(frame)
        if self.flash_timer > 0:
            paste_center(frame, self.flash_img, TARGET_CX, TARGET_CY)
        if self.state == "PLAY" and self.reload_timer <= 0:
            paste_center(frame, self.knife.img, TARGET_CX, KNIFE_READY_Y)   # 대기 칼이 조준 커서 역할을 함

        # 남은 시간에 비례해서 흔들림이 점점 약해짐
        if self.shake_timer > 0:
            amp = SHAKE_PX * self.shake_timer / SHAKE_TIME
            dx = round(random.uniform(-amp, amp))
            dy = round(random.uniform(-amp, amp))
            shaken = self.background.copy()
            shaken.paste(frame, (dx, dy))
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
