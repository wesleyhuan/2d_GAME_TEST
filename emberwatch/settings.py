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

# 敵人（灰燼影 Ashling：從黑暗中爬出、被燈火吸引的小影子）
ENEMY_SPEED = 90.0          # 比玩家慢，玩家才逃得掉
ENEMY_RADIUS = 12
COLOR_ENEMY = (90, 60, 110)
COLOR_ENEMY_EYES = (255, 120, 80)

# 生成器
SPAWN_MARGIN = 60           # 生成點離畫面邊緣再往外多遠（像素）
SPAWN_INTERVAL_START = 1.0  # 開局時每幾秒生一隻
SPAWN_INTERVAL_MIN = 0.2    # 最快每幾秒生一隻
SPAWN_RAMP_SECONDS = 120.0  # 花幾秒從「開局速度」加快到「最快速度」
MAX_ENEMIES = 1000          # 同時存在的上限（第 5 步加了空間分格，撐得住更多）
ENEMY_HP = 3
COLOR_ENEMY_HIT = (230, 220, 255)   # 被打中時閃一下的顏色
ENEMY_HIT_FLASH = 0.08              # 閃幾秒

# 武器：燼火彈 Ember Bolt —— 燈籠自動射出的小火球
BOLT_COOLDOWN = 0.5        # 每幾秒射一發
BOLT_RANGE = 380.0         # 只打這個距離內的敵人（大約是畫面高度的 70%）
BOLT_SPEED = 520.0
BOLT_DAMAGE = 1
BOLT_RADIUS = 5
BOLT_LIFETIME = 1.2        # 沒打中的火球飛幾秒後消失
COLOR_BOLT = (255, 210, 120)

# 經驗寶石：餘燼結晶 Ember Shard
GEM_VALUE = 1
GEM_RADIUS = 5
PICKUP_RANGE = 90.0        # 進入這個距離，寶石就會被燈火吸過來
GEM_PULL_SPEED = 420.0     # 被吸過來的速度
COLOR_GEM = (120, 220, 255)

# 升級所需經驗：第 1 級要 5，之後每級多 5（5, 10, 15, ...）
XP_BASE = 5
XP_GROWTH = 5

COLOR_XP_BAR = (120, 220, 255)
COLOR_XP_BAR_BG = (40, 40, 60)
COLOR_OVERLAY = (0, 0, 0, 160)
COLOR_CARD = (44, 38, 66)
COLOR_CARD_BORDER = (255, 190, 90)

# 空間分格：每格邊長（像素）。
# 太大 → 每格塞太多敵人，又變回一個一個比；太小 → 一次查詢要翻很多格。
# 推擠只看相鄰格子，所以不能小於「兩隻敵人碰到的距離」= 2 × ENEMY_RADIUS = 24。
# 實測 1000 隻敵人時整幀時間：24 → 7.0 ms、32 → 8.5 ms、64 → 14.8 ms。
# 取 32：幾乎一樣快，又保留空間給之後體型稍大的敵人。
GRID_CELL_SIZE = 32
# 敵人互相推開的力道（0~1）：1 = 一幀就完全分開，小一點看起來比較柔和
SEPARATION_STRENGTH = 0.5
