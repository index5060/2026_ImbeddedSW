<a id="top"></a>

<div align="center">

# 🔪 Knife Throw

**Raspberry Pi 4 + 1.3" TFT 화면에서 돌아가는 칼 던지기 게임**

회전하는 과녁에 칼 8개를 꽂으면 과녁이 부서진다. 이미 꽂힌 칼에 부딪히면 끝!


***<img src="docs/images/demo.gif" width="240" alt="게임 플레이 데모">***

</div>

---

## 🎬 플레이 영상


[![Knife Throw 게임 시연 영상](https://img.youtube.com/vi/4QmOsHLVdFk/maxresdefault.jpg)](https://youtu.be/4QmOsHLVdFk)


---

## ✨ 주요 기능

- 🎯 **12개 스테이지**: 숲 → 얼음 → 성벽, 테마마다 일반 3개 + 보스 1개
- 🌀 **테마별 회전 패턴**: 일정한 속도(숲), 미끄러지듯 가감속(얼음), 갑자기 멈추고 반대로(성벽)
- 👹 **보스**: 가지·가시 같은 장애물, 금이 점점 가는 과녁, 처치하면 테마 칼 해금
- 🔪 **칼 4종**: 기본 칼 + 보스 보상 칼 3개, 메뉴에서 골라 쓰기
- 💥 **연출**: 과녁 조각 파편, 튕겨 나가는 칼, 꽂힘 불꽃, 번쩍임, 화면 흔들림
- 🏆 **최고 점수**: 게임을 켜 둔 동안 기록
- 🧩 **게임 라이브러리 없이** Pillow로 직접 그리고, Adafruit 라이브러리로 화면에 출력

---

## 📸 스크린샷

| 메인 메뉴 | 칼 선택 | 일반 스테이지 | 과녁 부서짐 |
|:---:|:---:|:---:|:---:|
| <img src="docs/images/menu.png" width="180"> | <img src="docs/images/knives.png" width="180"> | <img src="docs/images/stage_1-2.png" width="180"> | <img src="docs/images/break.png" width="180"> |
| **숲 보스** | **얼음 보스** | **성벽 보스** | **결과** |
| <img src="docs/images/boss_forest.png" width="180"> | <img src="docs/images/boss_ice.png" width="180"> | <img src="docs/images/boss_castle.png" width="180"> | <img src="docs/images/result.png" width="180"> |


---

## 🧰 하드웨어

| 부품 | 설명 |
|---|---|
| Raspberry Pi 4 | 게임 실행 |
| Adafruit 1.3" Color TFT Bonnet (#4506) | 240×240 ST7789 화면 (SPI) + 5방향 조이스틱 + 버튼 2개 |

<details>
<summary><b>핀 배치 (펼치기)</b></summary>

| 기능 | GPIO |
|---|---|
| 화면 CS / DC / RST | CE0 / GPIO25 / GPIO24 |
| 화면 백라이트 | GPIO26 |
| 버튼 A / B | GPIO5 / GPIO6 |
| 조이스틱 상 / 하 / 좌 / 우 / 가운데 | GPIO17 / GPIO22 / GPIO27 / GPIO23 / GPIO4 |

</details>

---

## ⚙️ 설치

Raspberry Pi OS 기준이다.

```bash
# 1. SPI 켜기: Interface Options → SPI → Yes
sudo raspi-config

# 2. 폰트 (대부분 이미 설치돼 있음)
sudo apt install fonts-dejavu-core

# 3. 가상환경 + 라이브러리
python3 -m venv venv
source venv/bin/activate
pip install adafruit-blinka adafruit-circuitpython-rgb-display pillow numpy
```

| 라이브러리 | 용도 |
|---|---|
| `Pillow` | 그림 불러오기, 회전, 합치기, 글자 그리기 |
| `adafruit-blinka` | `board`, `digitalio`: GPIO 핀과 버튼 |
| `adafruit-circuitpython-rgb-display` | ST7789 화면에 그림 전송 |
| `numpy` | 화면 라이브러리가 그림을 화면 색 형식(RGB565)으로 바꿀 때 사용. **없으면 매우 느려짐** |

---

## ▶️ 실행과 조작

```bash
python3 main.py            # 기본 SPI 64MHz
python3 main.py 48000000   # 화면이 깨지면 SPI 속도를 낮춰서 실행
```

| 입력 | 메뉴 | 플레이 중 |
|---|---|---|
| **A** | 선택 | 칼 던지기 |
| **B** | 뒤로 | 메뉴로 나가기 |
| 조이스틱 ↑↓ / ←→ | 항목 이동 / 칼 고르기 | – |
| 조이스틱 가운데 | 선택 | – |

종료는 `Ctrl+C`. 실행하는 동안 콘솔에 1초마다 FPS가 찍힌다.

### FPS 개선 기록 (Raspberry Pi 4)

| 단계 | FPS | 이유 |
|---|---|---|
| 처음 | 3.1 | numpy가 없어서 화면 색 변환을 픽셀마다 파이썬으로 처리함 |
| numpy 설치 | 19 | 색 변환이 빨라짐 |
| SPI 24MHz → 64MHz | **33** | 그림 한 장 전송 시간 38ms → 14ms |

---

## 🗺️ 스테이지

| 테마 | 스테이지 | 회전 패턴 | 보스 특징 | 보상 |
|---|---|---|---|---|
| 🌲 숲 | 1-1 ~ 1-3, 1-B | 일정한 속도, 갈수록 빨라짐 | 나뭇가지 3개 | FOREST 칼 |
| ❄️ 얼음 | 2-1 ~ 2-3, 2-B | sin 곡선으로 가속·감속 | 칼이 꽂힐수록 금이 감 | ICE 칼 |
| 🏰 성벽 | 3-1 ~ 3-3, 3-B | 갑자기 멈추거나 반대로 회전 | 가시 4개 | CASTLE 칼 |

모든 스테이지는 칼 8개를 꽂으면 클리어다. 스테이지 데이터는 [`stages.py`](stages.py)에서 바꿀 수 있다.

---

## 🏗️ 구조

```mermaid
flowchart LR
    main["main.py<br/>메인 loop"]
    hw["hardware.py<br/>버튼 읽기"]
    scenes["scenes.py<br/>전체 화면 관리"]
    play["play.py<br/>게임 실행"]
    ada["adafruit 화면 재생"]
    fx["effects.py<br/>이펙트 구현"]
    res["resources.py<br/>그림 및 폰트 준비"]
    spi["SPI 전송"]

    main --> hw
    main --> scenes
    scenes --> play
    scenes --> ada
    play --> fx
    play --> res
    ada --> spi

    classDef sw fill:#dae8fc,stroke:#6c8ebf,color:#000
    classDef hwc fill:#d5e8d4,stroke:#82b366,color:#000
    class main,scenes,play,fx,res sw
    class hw,ada,spi hwc
```

| 파일 | 하는 일 |
|---|---|
| [`main.py`](main.py) | 실행, 메인 루프, `App`(공용 데이터와 그림 캐시), FPS 출력 |
| [`config.py`](config.py) | 모든 설정값 (화면, 칼 속도, 연출 시간 등) |
| [`hardware.py`](hardware.py) | 화면 초기화, 버튼 입력 |
| [`resources.py`](resources.py) | 그림·폰트 불러오기, `RotationCache`, `Knife` |
| [`play.py`](play.py) | 게임 규칙: `Target`, `Hud`, `KnifeThrow` |
| [`effects.py`](effects.py) | 파편, 튕기는 칼, 불꽃, 번쩍임 |
| [`stages.py`](stages.py) | 12개 스테이지 데이터와 회전 패턴 |
| [`scenes.py`](scenes.py) | 메뉴, 플레이, 결과, 최고 점수, 칼 선택 화면 |
| [`save.py`](save.py) | 최고 점수와 해금한 칼 (실행 중에만 기억) |



---

## 📜 출처

### 원본 게임

이 프로젝트는 Ketchapp의 모바일 게임 **[Knife Hit](https://www.ketchappgames.com/)** (2018)의 장르와 규칙(회전하는 과녁에 칼 꽂기)을 참고해 만든 학습용 게임이다.
캐릭터·그림·스테이지 구성은 원작과 다르며, 원작 및 Ketchapp과는 관계가 없다.

### README 양식

- [matiassingers/awesome-readme](https://github.com/matiassingers/awesome-readme)


### 라이브러리

| 라이브러리 | 라이선스 |
|---|---|
| [Pillow](https://github.com/python-pillow/Pillow) | MIT-CMU (HPND) |
| [Adafruit Blinka](https://github.com/adafruit/Adafruit_Blinka) | MIT |
| [Adafruit CircuitPython RGB Display](https://github.com/adafruit/Adafruit_CircuitPython_RGB_Display) | MIT |
| [DejaVu 폰트](https://dejavu-fonts.github.io/) | Bitstream Vera 기반 무료 라이선스 |

