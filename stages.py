"""12개 스테이지 데이터 + 회전 패턴 계산.

각도 규칙 (게임 전체 공통):  0° = 과녁 맨 아래, 시계 방향으로 증가
회전 속도: 양수 = 시계 방향, 음수 = 반시계 방향 (도/초)

rotation 패턴 3종류
  ("const", 속도)                          일정한 속도               → 숲
  ("wave",  기본속도, 흔들림폭, 주기초)     sin 곡선으로 가속·감속     → 얼음
  ("steps", [(속도, 유지초), ...])          구간마다 속도가 확 바뀜    → 성벽 (반전·정지)

obstacles: 처음부터 꽂혀 있는 칼
  숫자만 쓰면 기본 칼, (각도, "칼 id")로 쓰면 그 칼 (보스의 테마 칼)

spikes: 과녁 그림에서 튀어나온 장애물(가지·가시)의 각도. 여기에 칼이 닿으면 실패
size:   과녁 그림의 화면 크기 (px). 생략하면 config.TARGET_SIZE
        (장애물이 튀어나온 보스 그림은 몸통 반지름이 TARGET_RADIUS가 되도록 더 크게)

target: 과녁 파일 이름. 리스트로 주면 칼이 꽂힐수록 다음 그림으로 바뀜 (금 가는 연출)
"""
import math

KNIVES_PER_STAGE = 8            # 모든 스테이지: 칼 8개를 꽂으면 과녁이 부서짐

THEME_NAMES = {"forest": "FOREST", "ice": "ICE", "castle": "CASTLE"}

STAGES = [
    # ---- 1. 숲: 일정한 속도, 스테이지마다 빨라짐 -------------------------
    dict(label="1-1", theme="forest", target="normal1.png",
         rotation=("const", 90), obstacles=[]),
    dict(label="1-2", theme="forest", target="normal1.png",
         rotation=("const", -110), obstacles=[90, 270]),
    dict(label="1-3", theme="forest", target="normal1.png",
         rotation=("const", 140), obstacles=[0, 120, 240]),
    dict(label="1-B", theme="forest", target="boss1.png", size=191, boss=True, reward="forest",
         rotation=("const", 150),
         spikes=[30, 150, 270],                                  # 나뭇가지
         obstacles=[(90, "forest"), (210, "forest")]),

    # ---- 2. 얼음: 미끄러지듯 가속·감속 -----------------------------------
    dict(label="2-1", theme="ice", target="normal2.png",
         rotation=("wave", 100, 60, 3.0), obstacles=[]),
    dict(label="2-2", theme="ice", target="normal2.png",
         rotation=("wave", 0, 170, 4.0), obstacles=[180]),       # 좌우로 왔다 갔다
    dict(label="2-3", theme="ice", target="normal2.png",
         rotation=("wave", 130, 110, 2.5), obstacles=[60, 180, 300]),
    dict(label="2-B", theme="ice", boss=True, reward="ice",
         target=["boss2_1.png", "boss2_2.png", "boss2_3.png", "boss2_4.png"],
         rotation=("wave", 140, 130, 3.0),
         spikes=[],                                              # 튀어나온 곳 없음 (금만 감)
         obstacles=[(90, "ice"), (270, "ice")]),

    # ---- 3. 성벽: 갑자기 멈추거나 반대로 돔 ------------------------------
    dict(label="3-1", theme="castle", target="normal3.png",
         rotation=("steps", [(120, 1.6), (0, 0.4), (-120, 1.6), (0, 0.4)]), obstacles=[]),
    dict(label="3-2", theme="castle", target="normal3.png",
         rotation=("steps", [(160, 1.2), (-200, 0.6), (160, 1.2), (0, 0.5)]), obstacles=[0, 180]),
    dict(label="3-3", theme="castle", target="normal3.png",
         rotation=("steps", [(200, 1.0), (0, 0.3), (-250, 0.8), (60, 0.6)]), obstacles=[0, 90, 180, 270]),
    dict(label="3-B", theme="castle", target="boss3.png", size=163, boss=True, reward="castle",
         rotation=("steps", [(220, 1.0), (-220, 1.0), (0, 0.3), (300, 0.6), (-120, 0.8)]),
         spikes=[45, 135, 225, 315],                             # 가시
         obstacles=[(0, "castle"), (180, "castle")]),
]


def rotation_speed(pattern, t):
    """스테이지 시작 후 t초일 때의 회전 속도 (도/초)."""
    kind = pattern[0]
    if kind == "const":
        return pattern[1]
    if kind == "wave":
        base, amp, period = pattern[1:]
        return base + amp * math.sin(2 * math.pi * t / period)
    if kind == "steps":
        steps = pattern[1]
        t %= sum(d for _, d in steps)                 # 패턴을 계속 반복
        for speed, duration in steps:
            if t < duration:
                return speed
            t -= duration
    return 0.0


def obstacle_list(stage):
    """obstacles를 (각도, 칼 id) 모양으로 통일. 기본 칼은 'basic'."""
    return [o if isinstance(o, tuple) else (o, "basic") for o in stage["obstacles"]]


def target_files(stage):
    files = stage["target"]
    return files if isinstance(files, list) else [files]
