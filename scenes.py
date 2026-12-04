"""메뉴화면 설정"""
from PIL import Image, ImageDraw

from config import (BG_COLOR, GOLD, GRAY, KNIVES, RED, SCREEN_H, SCREEN_W, WHITE)
from resources import RotationCache, load_target_image, paste_center, scale, silhouette


# =========================================================================
# 메인 메뉴
# =========================================================================
class MenuScene:
    ITEMS = ["START", "HIGH SCORE", "KNIVES"]
    DECO_CENTER = (SCREEN_W // 2, 88)

    def __init__(self, app, cursor=0):
        self.app = app
        self.cursor = cursor
        self.angle = 0.0
        # 장식: 작은 과녁에 지금 고른 칼 3개가 꽂혀서 천천히 돔
        # 게임과 똑같이 '한 장으로 합치기(bake) + 회전 캐시'를 써서 가볍게 그린다
        target = load_target_image("normal3.png", 70)
        knife = RotationCache(scale(app.knife(app.save.selected).img, 0.42))
        canvas = bake(target, 32, [(0, knife), (120, knife), (240, knife)])
        self.deco = RotationCache(canvas, expand=False)

    def update(self, dt, inp):
        self.angle = (self.angle + 60 * dt) % 360
        if inp.pressed("UP"):
            self.cursor = (self.cursor - 1) % len(self.ITEMS)
        if inp.pressed("DOWN"):
            self.cursor = (self.cursor + 1) % len(self.ITEMS)
        if inp.pressed("A") or inp.pressed("CENTER"):
            item = self.ITEMS[self.cursor]
            if item == "START":
                return GameScene(self.app)
            if item == "HIGH SCORE":
                return HighScoreScene(self.app)
            if item == "KNIVES":
                return KnifeSelectScene(self.app)
        return None

    def draw(self):
        frame = Image.new("RGB", (SCREEN_W, SCREEN_H), BG_COLOR)
        self.draw_deco(frame)
        d = ImageDraw.Draw(frame)
        f = self.app.fonts
        d.text((SCREEN_W / 2, 20), "KNIFE THROW", font=f["title"], fill=GOLD, anchor="mm")

        for i, item in enumerate(self.ITEMS):
            y = 162 + i * 22
            if i == self.cursor:
                d.rounded_rectangle((50, y - 10, 190, y + 10), radius=5, fill=(70, 70, 95))
                d.text((60, y), "▶", font=f["small"], fill=GOLD, anchor="lm")
                d.text((SCREEN_W / 2, y), item, font=f["menu"], fill=WHITE, anchor="mm")
            else:
                d.text((SCREEN_W / 2, y), item, font=f["menu"], fill=GRAY, anchor="mm")

        d.text((SCREEN_W / 2, 230), "UP/DOWN: move   A: select", font=f["tiny"], fill=GRAY, anchor="mm")
        return frame

    def draw_deco(self, frame):
        paste_center(frame, self.deco.get(self.angle), *self.DECO_CENTER)


# =========================================================================
# 게임 / 게임 오버
# =========================================================================
class GameScene:
    def __init__(self, app):
        self.app = app
        self.game = Game(app)

    def update(self, dt, inp):
        if inp.pressed("B"):                       # 게임 중 B = 메뉴로 나가기
            return MenuScene(self.app)
        if inp.pressed("A"):
            self.game.throw()
        self.game.update(dt)
        for knife_id in self.game.new_unlocks:            # 보스 처치 → 칼 해금 저장
            self.app.save.unlock(knife_id)
        self.game.new_unlocks.clear()
        if self.game.game_over:
            new_best = self.app.save.submit_score(self.game.score)
            return GameOverScene(self.app, self.game.draw(show_fail=False), self.game.score, new_best,
                                 self.game.all_clear)
        return None

    def draw(self):
        return self.game.draw()


class GameOverScene:
    def __init__(self, app, last_frame, score, new_best, all_clear=False):
        self.app = app
        self.all_clear = all_clear
        self.score = score
        self.new_best = new_best
        # 마지막 게임 화면을 어둡게 깔고 그 위에 결과 표시
        self.bg = Image.blend(last_frame, Image.new("RGB", last_frame.size, (0, 0, 0)), 0.6)

    def update(self, dt, inp):
        if inp.pressed("A") or inp.pressed("CENTER"):
            return GameScene(self.app)
        if inp.pressed("B"):
            return MenuScene(self.app)
        return None

    def draw(self):
        frame = self.bg.copy()
        d = ImageDraw.Draw(frame)
        f = self.app.fonts
        if self.all_clear:
            d.text((SCREEN_W / 2, 60), "ALL CLEAR!", font=f["title"], fill=GOLD, anchor="mm")
        else:
            d.text((SCREEN_W / 2, 60), "GAME OVER", font=f["title"], fill=RED, anchor="mm")
        d.text((SCREEN_W / 2, 105), str(self.score), font=f["huge"], fill=WHITE, anchor="mm")
        if self.new_best:
            d.text((SCREEN_W / 2, 145), "NEW BEST!", font=f["menu"], fill=GOLD, anchor="mm")
        else:
            d.text((SCREEN_W / 2, 145), f"BEST {self.app.save.high_score}", font=f["menu"], fill=GRAY, anchor="mm")
        d.text((SCREEN_W / 2, 205), "A: retry    B: menu", font=f["small"], fill=WHITE, anchor="mm")
        return frame


# =========================================================================
# 최고 점수
# =========================================================================
class HighScoreScene:
    def __init__(self, app):
        self.app = app

    def update(self, dt, inp):
        if inp.pressed("B") or inp.pressed("A") or inp.pressed("CENTER"):
            return MenuScene(self.app, cursor=1)
        return None

    def draw(self):
        frame = Image.new("RGB", (SCREEN_W, SCREEN_H), BG_COLOR)
        d = ImageDraw.Draw(frame)
        f = self.app.fonts
        d.text((SCREEN_W / 2, 40), "HIGH SCORE", font=f["title"], fill=GOLD, anchor="mm")
        d.text((SCREEN_W / 2, 115), str(self.app.save.high_score), font=f["huge"], fill=WHITE, anchor="mm")
        d.text((SCREEN_W / 2, 160), "knives stuck", font=f["small"], fill=GRAY, anchor="mm")
        d.text((SCREEN_W / 2, 230), "B: back", font=f["tiny"], fill=GRAY, anchor="mm")
        return frame


# =========================================================================
# 칼 선택
# =========================================================================
class KnifeSelectScene:
    SLOT_W = SCREEN_W // len(KNIVES)
    SLOT_TOP, SLOT_BOTTOM = 45, 150

    def __init__(self, app):
        self.app = app
        ids = [k["id"] for k in KNIVES]
        self.cursor = ids.index(app.save.selected) if app.save.selected in ids else 0
        self.sprites = []
        for k in KNIVES:
            sprite = scale(app.knife(k["id"]).img, 1.4)          # 선택 화면에서는 크게
            if not app.save.is_unlocked(k["id"]):
                sprite = silhouette(sprite)
            self.sprites.append(sprite)

    def update(self, dt, inp):
        if inp.pressed("LEFT"):
            self.cursor = (self.cursor - 1) % len(KNIVES)
        if inp.pressed("RIGHT"):
            self.cursor = (self.cursor + 1) % len(KNIVES)
        if inp.pressed("A") or inp.pressed("CENTER"):
            self.app.save.select(KNIVES[self.cursor]["id"])       # 잠긴 칼이면 무시됨
        if inp.pressed("B"):
            return MenuScene(self.app, cursor=2)
        return None

    def draw(self):
        frame = Image.new("RGB", (SCREEN_W, SCREEN_H), BG_COLOR)
        d = ImageDraw.Draw(frame)
        f = self.app.fonts
        save = self.app.save
        d.text((SCREEN_W / 2, 20), "KNIVES", font=f["title"], fill=GOLD, anchor="mm")

        for i, k in enumerate(KNIVES):
            x0 = i * self.SLOT_W
            box = (x0 + 4, self.SLOT_TOP, x0 + self.SLOT_W - 4, self.SLOT_BOTTOM)
            equipped = save.selected == k["id"]
            if i == self.cursor:
                d.rounded_rectangle(box, radius=6, fill=(60, 60, 85), outline=GOLD, width=2)
            else:
                d.rounded_rectangle(box, radius=6, outline=(70, 70, 90), width=1)
            cx, cy = x0 + self.SLOT_W / 2, (self.SLOT_TOP + self.SLOT_BOTTOM) / 2
            paste_center(frame, self.sprites[i], cx, cy)
            if not save.is_unlocked(k["id"]):
                d.text((cx, cy), "?", font=f["menu"], fill=WHITE, anchor="mm")
            if equipped:
                d.text((cx, self.SLOT_BOTTOM - 9), "✔", font=f["small"], fill=GOLD, anchor="mm")

        k = KNIVES[self.cursor]
        d.text((SCREEN_W / 2, 172), k["name"], font=f["menu"], fill=WHITE, anchor="mm")
        if not save.is_unlocked(k["id"]):
            status, color = k["unlock"], GRAY
        elif save.selected == k["id"]:
            status, color = "EQUIPPED", GOLD
        else:
            status, color = "A: equip", WHITE
        d.text((SCREEN_W / 2, 195), status, font=f["small"], fill=color, anchor="mm")
        d.text((SCREEN_W / 2, 230), "LEFT/RIGHT: move   B: back", font=f["tiny"], fill=GRAY, anchor="mm")
        return frame

