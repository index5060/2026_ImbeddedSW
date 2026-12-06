"""Adafruit 1.3" TFT Bonnet의 화면과 버튼을 다룸"""


def init_display(baudrate=24_000_000):
    # Pi에서만 있는 라이브러리라 함수 안에서 import함 (PC에서도 다른 파일을 불러올 수 있게)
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
        y_offset=80,            # 칩 메모리는 240x320이라 보이는 영역이 80줄 밀려 있음
        rotation=180,
    )
    # 백라이트를 켜지 않으면 화면이 계속 검게 보임
    backlight = digitalio.DigitalInOut(board.D26)
    backlight.switch_to_output()
    backlight.value = True
    return disp


class Input:
    def __init__(self):
        import board
        import digitalio

        # 조이스틱 방향은 Adafruit 예제 기준이라 실제 보드에서 확인 필요함
        button_pins = {
            "A": board.D5,
            "B": board.D6,
            "UP": board.D17,
            "DOWN": board.D22,
            "LEFT": board.D27,
            "RIGHT": board.D23,
            "CENTER": board.D4,
        }
        self.pins = {}
        self.now = {}
        for name in button_pins:
            io = digitalio.DigitalInOut(button_pins[name])
            io.direction = digitalio.Direction.INPUT
            io.pull = digitalio.Pull.UP
            self.pins[name] = io
            self.now[name] = False
        self.prev = dict(self.now)

    def poll(self):
        """프레임마다 한 번 호출해야 pressed()가 맞게 동작함"""
        self.prev = self.now
        self.now = {}
        for name in self.pins:
            self.now[name] = not self.pins[name].value    # 누르면 LOW(False)라서 뒤집음

    def pressed(self, name):
        """꾹 누르고 있어도 처음 한 번만 True"""
        return self.now[name] and not self.prev[name]

    def held(self, name):
        return self.now[name]
