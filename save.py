"""최고 점수·해금한 칼·선택한 칼 메모리에 저장
"""


class SaveData:
    def __init__(self):
        self.high_score = 0
        self.unlocked = ["basic"]      # 해금한 칼 id 목록
        self.selected = "basic"        # 지금 고른 칼 id

    def is_unlocked(self, knife_id):
        return knife_id in self.unlocked

    def submit_score(self, score):
        """최고 점수 기록"""
        if score > self.high_score:
            self.high_score = score
            return True
        return False

    def select(self, knife_id):
        if self.is_unlocked(knife_id):
            self.selected = knife_id

    def unlock(self, knife_id):
        if knife_id not in self.unlocked:
            self.unlocked.append(knife_id)
