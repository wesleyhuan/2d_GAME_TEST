"""經驗值與等級。"""
from . import settings


def xp_to_next(level: int) -> int:
    """從 level 升到 level+1 需要多少經驗。線性成長：5, 10, 15, ..."""
    return settings.XP_BASE + settings.XP_GROWTH * (level - 1)


class Experience:
    def __init__(self):
        self.level = 1
        self.xp = 0          # 這一級已經累積的經驗

    @property
    def needed(self) -> int:
        return xp_to_next(self.level)

    @property
    def progress(self) -> float:
        """0.0 ~ 1.0，給經驗條用。"""
        return self.xp / self.needed

    def add(self, amount: int) -> int:
        """加經驗，回傳這次升了幾級（一次撿很多可能連升好幾級）。"""
        self.xp += amount
        gained = 0
        while self.xp >= self.needed:
            self.xp -= self.needed   # 多出來的經驗帶到下一級
            self.level += 1
            gained += 1
        return gained
