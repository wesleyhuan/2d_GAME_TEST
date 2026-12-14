"""所有可調整的數值集中在這裡，方便之後平衡遊戲。"""

# 視窗
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FPS = 60
TITLE = "燼燈守夜 Emberwatch"

# 一幀最多算 0.05 秒：視窗被拖動或卡頓時，避免角色一次「瞬移」很遠
MAX_DT = 0.05

# 玩家（提燈守夜人 Lumi）
PLAYER_SPEED = 220.0   # 每秒移動幾個像素
PLAYER_RADIUS = 14

# 鏡頭：數字越大，跟得越緊；設成 0 代表完全不延遲（硬跟隨）
CAMERA_FOLLOW_SHARPNESS = 10.0

# 地面格子大小（只是視覺參考，讓你看得出自己在移動）
GROUND_TILE = 64

# 顏色 (R, G, B)
COLOR_BG = (18, 16, 28)
COLOR_GRID = (34, 30, 50)
COLOR_GRID_ORIGIN = (70, 50, 40)
COLOR_CLOAK = (60, 80, 140)
COLOR_LANTERN = (255, 190, 90)
COLOR_GLOW = (255, 170, 60)
COLOR_TEXT = (220, 210, 190)
