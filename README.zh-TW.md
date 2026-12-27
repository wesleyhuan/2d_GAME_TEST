# 燼燈守夜 Emberwatch

[English](README.md) | **繁體中文**

原創的倖存者類 2D 動作遊戲，用 Python + [pygame-ce](https://pyga.me/) 從零開始寫。
你是提燈守夜人「露米」，在黑暗中被灰燼影包圍。攻擊是自動的，你只要負責走位、撿經驗、選強化——能撐多久？

## 需求
- Python 3.10 以上
- Windows / macOS / Linux 都可以

## 安裝
```bash
git clone https://github.com/wesleyhuan/2d_GAME_TEST.git
cd 2d_GAME_TEST
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```
> 如果同一個環境裡裝過舊的 `pygame`，請先 `pip uninstall pygame`。它和 `pygame-ce` 都叫 `import pygame`，同時存在會衝突。

## 執行
```bash
python main.py
```

## 操作
| 按鍵 | 功能 |
|---|---|
| WASD / 方向鍵 | 移動（攻擊是自動的） |
| 1 / 2 / 3 或滑鼠點卡片 | 升級時選強化 |
| P | 暫停 / 繼續（切到別的視窗也會自動暫停） |
| M | 靜音 / 取消靜音 |
| R 或 Enter | 遊戲結束後再玩一次 |
| Esc | 離開 |

## 遊戲內容
- **敵人**
  - 灰燼影：一般敵人。
  - 疾影：30 秒後出現，速度接近你，但很脆。
  - 岩殼：60 秒後出現，又大又硬，打倒會掉金色大寶石。
  - 時間越久，新出現的敵人血量越高；玩家移動時，部分敵人會從前進方向冒出來。
- **武器**
  - 燼火彈：開局就有，自動射向射程內最近的敵人。
  - 守燈螢：從升級卡取得，螢火蟲繞著你轉，灼燒碰到的敵人。
- **強化**（升級時三選一）：疾火（射更快）、熾芯（傷害 +1）、分燼（多射一顆）、遠焰（射程）、輕靴（移速）、引燼（拾取範圍）、守燈螢、暖燈（生命上限與回血）。
- **生命**：碰到敵人會扣血，被打到後有短暫無敵時間。血量歸零就結束。
- **分數** = 打倒敵人的分數 + 存活秒數。最高分存在 `highscore.json`，刪掉這個檔案就能重置。
- **音效**全部用程式即時合成，不需要任何音效檔。電腦沒有音效裝置時會自動改成靜音。

## 跑測試
```bash
python -m pytest -v
```
測試會用「假的」顯示與音效驅動，不需要開視窗，也能在沒有螢幕的伺服器上跑。

## 開發工具
```bash
python tools/benchmark.py          # 比較「逐一比對」和「空間分格」的碰撞速度
python tools/balance.py            # 用兩個自動玩家測難度（預設每局最多 240 秒、3 局）
python tools/balance.py 600 5      # 每局最多 600 秒、5 局
```
`balance.py` 有兩個機器人，代表兩種極端，真人大概落在中間：
- `wander`：不看敵人，固定繞方框走。
- `dodge`：只顧著躲開附近的敵人。

調完數值後跑一次，可以看出有沒有調得太難或太簡單。

## 調整數值
- `emberwatch/settings.py`：玩家速度、生命、武器、生成速度、前方生成機率（`SPAWN_AHEAD_CHANCE`）等。
- `emberwatch/enemy_types.py`：每種敵人的血量、速度、傷害、出現時間。要新增敵人，在這裡多加一筆就好。
- `emberwatch/upgrades.py`：升級選項。要新增強化，在 `UPGRADES` 多加一筆就好。

## 專案結構
| 檔案 | 用途 |
|---|---|
| `main.py` | 程式進入點 |
| `emberwatch/game.py` | 主迴圈與遊戲狀態（遊玩、選升級、暫停、結束） |
| `emberwatch/player.py`、`enemy.py`、`enemy_types.py` | 玩家與敵人 |
| `emberwatch/weapon.py`、`orbit.py` | 兩種武器 |
| `emberwatch/spawner.py` | 敵人生成 |
| `emberwatch/spatial_grid.py`、`separation.py` | 空間分格碰撞優化、敵人互相推開 |
| `emberwatch/gems.py`、`progression.py`、`upgrades.py` | 經驗寶石、等級、強化 |
| `emberwatch/ui.py`、`fonts.py`、`particles.py`、`audio.py` | 畫面、字型、特效、音效 |
| `tests/` | 測試 |
| `tools/` | 效能與難度測試工具 |

## 開發歷程
- [x] 1. WASD 移動與跟隨鏡頭
- [x] 2. 畫面外生成敵人並追玩家
- [x] 3. 自動攻擊最近的敵人
- [x] 4. 經驗寶石與升級三選一
- [x] 5. 空間分格碰撞優化
- [x] 擴充：受傷與遊戲結束、計時與分數、新敵人、第二武器、音效
- [x] 平衡調整、暫停、擊殺特效、受傷紅光
- [ ] 換成自己畫的角色圖片
