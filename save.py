"""파일에 저장하지 않아서 게임을 끄면 처음 상태로 돌아감"""


class SaveData:
    def __init__(self):
        self.high_score = 0
        self.unlocked = ["basic"]
        self.selected = "basic"

    def is_unlocked(self, knife_id):
        return knife_id in self.unlocked

    def submit_score(self, score):
        """최고 점수를 넘었으면 True를 돌려줌 (NEW BEST 표시용)"""
        if score > self.high_score:
            self.high_score = score
            return True
        return False

    def select(self, knife_id):
        if self.is_unlocked(knife_id):       # 잠긴 칼은 고를 수 없음
            self.selected = knife_id

    def unlock(self, knife_id):
        if knife_id not in self.unlocked:
            self.unlocked.append(knife_id)
