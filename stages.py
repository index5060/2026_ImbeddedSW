"""스테이지 데이터

각도는 게임 전체에서 0도 = 과녁 맨 아래, 시계 방향으로 증가함
rotation: ("const", 속도) / ("wave", 기본속도, 흔들림, 주기) / ("steps", [(속도, 시간), ...])
obstacles: 숫자만 쓰면 기본 칼, (각도, "칼 id")로 쓰면 그 칼이 처음부터 꽂혀 있음
spikes: 과녁 그림에서 튀어나온 장애물 각도. 그림을 바꾸면 같이 고쳐야 함
size: 장애물이 튀어나온 보스 그림은 몸통 크기를 맞추려고 더 크게 지정함
target: 리스트로 주면 칼이 꽂힐수록 다음 그림으로 바뀜 (금 가는 연출)
"""
import math

KNIVES_PER_STAGE = 8

THEME_NAMES = {"forest": "FOREST", "ice": "ICE", "castle": "CASTLE"}

STAGES = [
    # 숲: 일정한 속도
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

    # 얼음: 가속, 감속
    dict(label="2-1", theme="ice", target="normal2.png",
         rotation=("wave", 100, 60, 3.0), obstacles=[]),
    dict(label="2-2", theme="ice", target="normal2.png",
         rotation=("wave", 0, 170, 4.0), obstacles=[180]),       # 기본속도 0이라 좌우로 왔다 갔다 함
    dict(label="2-3", theme="ice", target="normal2.png",
         rotation=("wave", 130, 110, 2.5), obstacles=[60, 180, 300]),
    dict(label="2-B", theme="ice", boss=True, reward="ice",
         target=["boss2_1.png", "boss2_2.png", "boss2_3.png", "boss2_4.png"],
         rotation=("wave", 140, 130, 3.0),
         spikes=[],
         obstacles=[(90, "ice"), (270, "ice")]),

    # 성벽: 갑자기 멈추거나 반대로 돔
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
    """스테이지 시작 후 t초일 때의 회전 속도 (도/초)"""
    kind = pattern[0]
    if kind == "const":
        return pattern[1]
    if kind == "wave":
        base, amp, period = pattern[1:]
        return base + amp * math.sin(2 * math.pi * t / period)
    if kind == "steps":
        steps = pattern[1]
        total = 0
        for speed, duration in steps:
            total += duration
        t = t % total                            # 패턴이 끝나면 처음부터 반복함
        for speed, duration in steps:
            if t < duration:
                return speed
            t -= duration
    return 0.0


def obstacle_list(stage):
    """(각도, 칼 id) 모양으로 통일함"""
    result = []
    for o in stage["obstacles"]:
        if isinstance(o, tuple):
            result.append(o)
        else:
            result.append((o, "basic"))
    return result


def target_files(stage):
    """그림이 한 장이어도 리스트로 돌려줌"""
    files = stage["target"]
    if isinstance(files, list):
        return files
    return [files]
