"""最高分存檔：用 JSON 檔記錄，關掉遊戲再開也還在。"""
import json
import os


def load_best(path: str | None) -> int:
    if not path or not os.path.exists(path):
        return 0
    try:
        with open(path, encoding="utf-8") as f:
            return int(json.load(f).get("best_score", 0))
    except (OSError, ValueError, AttributeError):
        return 0   # 檔案壞掉就當作沒有紀錄，不要讓遊戲因此打不開


def save_best(path: str | None, score: int) -> None:
    if not path:
        return
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"best_score": score}, f)
    except OSError:
        pass       # 存不了檔（例如資料夾唯讀）也不影響遊戲
