"""畫面上的文字與介面：上方狀態列、升級選單、遊戲結束畫面。

和 game.py 分開：game.py 管「遊戲怎麼運作」，這裡只管「怎麼畫出來」。
"""
import pygame

from . import settings


def format_time(seconds: float) -> str:
    """125.7 秒 → '02:05'"""
    s = int(seconds)
    return f"{s // 60:02d}:{s % 60:02d}"


def _overlay(screen) -> None:
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill(settings.COLOR_OVERLAY)
    screen.blit(overlay, (0, 0))


def draw_hud(game) -> None:
    screen, f = game.screen, game.fonts
    w = screen.get_width()
    # 經驗條：最上面一整條
    pygame.draw.rect(screen, settings.COLOR_XP_BAR_BG, (0, 0, w, 8))
    pygame.draw.rect(screen, settings.COLOR_XP_BAR, (0, 0, round(w * game.exp.progress), 8))

    left = (f"{f.pick('等級', 'Lv')} {game.exp.level}   "
            f"HP {game.player.hp}/{game.player.max_hp}   "
            f"{f.pick('擊殺', 'kills')} {game.kills}   "
            f"{f.pick('分數', 'score')} {game.score}")
    screen.blit(f.small.render(left, True, settings.COLOR_TEXT), (10, 14))

    # 存活時間放正中間，大字
    timer = f.body.render(format_time(game.elapsed), True, settings.COLOR_LANTERN)
    screen.blit(timer, timer.get_rect(midtop=(w // 2, 12)))

    right = f"{f.pick('P 暫停', 'P pause')}   FPS {game.clock.get_fps():3.0f}"
    if game.audio.available:
        right = f"{f.pick('M 靜音', 'M mute') if not game.audio.muted else f.pick('M 已靜音', 'M muted')}   " + right
    surf = f.small.render(right, True, settings.COLOR_TEXT)
    screen.blit(surf, surf.get_rect(topright=(w - 10, 14)))


def card_rects(game) -> list:
    w, h = game.screen.get_size()
    n = len(game.choices)
    card_w, card_h, gap = 220, 200, 24
    total = n * card_w + (n - 1) * gap
    left = (w - total) // 2
    top = h // 2 - card_h // 2 + 30
    return [pygame.Rect(left + i * (card_w + gap), top, card_w, card_h) for i in range(n)]


def draw_level_up(game) -> None:
    screen, f = game.screen, game.fonts
    _overlay(screen)
    rects = card_rects(game)
    title = f.title.render(f.pick("燈火更旺了！選一項強化", "Level up! Pick one"),
                           True, settings.COLOR_LANTERN)
    screen.blit(title, title.get_rect(midbottom=(screen.get_width() // 2, rects[0].top - 24)))

    for i, (rect, up) in enumerate(zip(rects, game.choices)):
        pygame.draw.rect(screen, settings.COLOR_CARD, rect, border_radius=12)
        pygame.draw.rect(screen, settings.COLOR_CARD_BORDER, rect, 2, border_radius=12)
        owned = game.upgrade_levels.get(up.key, 0)
        lines = [
            (f.body, f"[{i + 1}] {f.pick(up.name_zh, up.name_en)}", settings.COLOR_LANTERN),
            (f.small, f.pick(up.desc_zh, up.desc_en), settings.COLOR_TEXT),
            (f.small, f"Lv {owned} → {owned + 1} / {up.max_level}", settings.COLOR_GEM),
        ]
        y = rect.top + 28
        for font, text, color in lines:
            surf = font.render(text, True, color)
            screen.blit(surf, surf.get_rect(midtop=(rect.centerx, y)))
            y += surf.get_height() + 22


def draw_game_over(game) -> None:
    screen, f = game.screen, game.fonts
    _overlay(screen)
    cx, cy = screen.get_width() // 2, screen.get_height() // 2
    title = f.title.render(f.pick("燈火熄滅了……", "The lantern went out..."),
                           True, settings.COLOR_HURT)
    screen.blit(title, title.get_rect(center=(cx, cy - 130)))

    rows = [
        (f.pick("存活時間", "Survived"), format_time(game.elapsed)),
        (f.pick("等級", "Level"), str(game.exp.level)),
        (f.pick("擊殺", "Kills"), str(game.kills)),
        (f.pick("分數", "Score"), str(game.score)),
        (f.pick("最高分", "Best"), str(game.best_score)),
    ]
    y = cy - 70
    for label, value in rows:
        l_surf = f.body.render(label, True, settings.COLOR_TEXT)
        v_surf = f.body.render(value, True, settings.COLOR_LANTERN)
        screen.blit(l_surf, l_surf.get_rect(topright=(cx - 16, y)))
        screen.blit(v_surf, v_surf.get_rect(topleft=(cx + 16, y)))
        y += l_surf.get_height() + 8

    if game.new_record:
        badge = f.body.render(f.pick("★ 新紀錄！", "* New record! *"), True, settings.COLOR_GEM_BIG)
        screen.blit(badge, badge.get_rect(center=(cx, y + 18)))
        y += 40
    hint = f.small.render(f.pick("按 R 或 Enter 再玩一次　　Esc 離開",
                                 "Press R or Enter to play again    Esc to quit"),
                          True, settings.COLOR_TEXT)
    screen.blit(hint, hint.get_rect(center=(cx, y + 24)))


def draw_hurt_flash(game) -> None:
    """受傷後畫面四邊閃紅光，隨無敵時間結束淡掉。"""
    p = game.player
    if p.invuln <= 0 or game.game_over:
        return
    strength = p.invuln / settings.PLAYER_INVULN_TIME          # 1 → 0
    alpha = round(settings.HURT_FLASH_ALPHA * strength)
    w, h = game.screen.get_size()
    edge = pygame.Surface((w, h), pygame.SRCALPHA)
    for i in range(6):                                          # 6 層，越往內越淡
        a = alpha * (6 - i) // 6
        pygame.draw.rect(edge, (*settings.COLOR_HURT, a), (i * 6, i * 6, w - i * 12, h - i * 12), 6)
    game.screen.blit(edge, (0, 0))


def draw_pause(game) -> None:
    screen, f = game.screen, game.fonts
    _overlay(screen)
    cx, cy = screen.get_width() // 2, screen.get_height() // 2
    title = f.title.render(f.pick("暫停", "Paused"), True, settings.COLOR_LANTERN)
    screen.blit(title, title.get_rect(center=(cx, cy - 20)))
    hint = f.small.render(f.pick("按 P 繼續　　Esc 離開", "Press P to resume    Esc to quit"),
                          True, settings.COLOR_TEXT)
    screen.blit(hint, hint.get_rect(center=(cx, cy + 30)))
