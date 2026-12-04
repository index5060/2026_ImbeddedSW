"""Adafruit 1.3" TFT Bonnet 하드웨어: ST7789 디스플레이 + 버튼 2개 + 5방향 조이스틱."""

# 버튼 이름 → GPIO 핀. 모두 누르면 LOW(False).
# 조이스틱 방향 매핑은 Adafruit 예제 기준이라 실제 보드에서 확인 필요.
BUTTON_PINS = {
    "A": "D5",
    "B": "D6",
    "UP": "D17",
    "DOWN": "D22",
    "LEFT": "D27",
    "RIGHT": "D23",
    "CENTER": "D4",
}


def init_display(baudrate=24_000_000):
    """ST7789 디스플레이 초기화 + 백라이트 켜기."""
    import board
    import digitalio
    from adafruit_rgb_display import st7789

    disp = st7789.ST7789(
        board.SPI(),
        cs=digitalio.DigitalInOut(board.CE0),
        dc=digitalio.DigitalInOut(board.D25),
        rst=digitalio.DigitalInOut(board.D24),
        baudrate=baudrate,
        width=240,
        height=240,
        x_offset=0,
        y_offset=80,
        rotation=180,
    )
    backlight = digitalio.DigitalInOut(board.D26)
    backlight.switch_to_output()
    backlight.value = True
    return disp


class Input:
    """모든 버튼을 매 프레임 한 번 읽고, '방금 눌림'을 판별한다.

    사용법:  inp.poll()  (프레임마다 한 번)
             inp.pressed("A")  → 이번 프레임에 막 눌렸으면 True (꾹 눌러도 한 번만)
             inp.held("A")     → 지금 눌려 있으면 True
    """

    def __init__(self):
        import board
        import digitalio

        self.pins = {}
        for name, pin in BUTTON_PINS.items():
            io = digitalio.DigitalInOut(getattr(board, pin))
            io.direction = digitalio.Direction.INPUT
            io.pull = digitalio.Pull.UP     # 보드 풀업이 없는 핀도 안전하게
            self.pins[name] = io
        self.now = {name: False for name in BUTTON_PINS}
        self.prev = dict(self.now)

    def poll(self):
        self.prev = self.now
        self.now = {name: not io.value for name, io in self.pins.items()}

    def pressed(self, name):
        return self.now[name] and not self.prev[name]

    def held(self, name):
        return self.now[name]
