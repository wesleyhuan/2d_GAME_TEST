# 燼燈守夜 Emberwatch

原創的倖存者類動作遊戲（Python + pygame-ce），一步一步從零開始做。

## 執行
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py          # WASD / 方向鍵移動，升級時按 1/2/3 或滑鼠點卡片，Esc 離開
python -m pytest -v     # 跑測試
python tools/benchmark.py   # 比較「逐一比對」和「空間分格」的速度
```

## 進度
- [x] 1. WASD 移動與跟隨鏡頭
- [x] 2. 畫面外生成敵人並追玩家
- [x] 3. 自動攻擊最近的敵人
- [x] 4. 經驗寶石與升級三選一
- [x] 5. 空間分格碰撞優化
