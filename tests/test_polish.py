"""暫停、碎片特效、受傷紅光。"""
import random

import pygame
import pytest

from conftest import make_keys
from emberwatch import settings
from emberwatch.enemy import Enemy
from emberwatch.game import Game
from emberwatch.particles import ParticleSystem


@pytest.fixture
def game(pygame_ready):
    g = Game(pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)),
             rng=random.Random(3))
    g.spawner.max_enemies = 0
    return g


def press(key):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))


# ---- 暫停 ----
def test_p_pauses_and_resumes(game):
    press(pygame.K_p)
    game.handle_events()
    assert game.paused
    for _ in range(30):
        game.step(1 / 60, make_keys(pygame.K_d))
    assert game.player.pos == pygame.Vector2(0, 0) and game.elapsed == 0
    press(pygame.K_p)
    game.handle_events()
    game.step(1 / 60, make_keys(pygame.K_d))
    assert game.player.pos.x > 0


def test_losing_window_focus_pauses(game):
    pygame.event.post(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    game.handle_events()
    assert game.user_paused


def test_pause_key_ignored_during_level_up_and_game_over(game):
    game.pending_levelups = 1
    game.open_next_choice()
    game.toggle_pause()
    assert not game.user_paused
    game.choices = []
    game.game_over = True
    game.toggle_pause()
    assert not game.user_paused


def test_restart_clears_pause(game):
    game.user_paused = True
    game.reset()
    assert not game.paused


# ---- 碎片特效 ----
def test_burst_flies_out_fades_and_disappears():
    ps = ParticleSystem(seed=1)
    ps.burst((0, 0), (255, 0, 0), count=10)
    assert len(ps.particles) == 10
    ps.update(0.1)
    assert all(p.pos.length() > 0 for p in ps.particles)       # 往外飛了
    for _ in range(60):
        ps.update(1 / 60)
    assert ps.particles == []                                  # 0.5 秒內全部消失


def test_particle_limit():
    ps = ParticleSystem(limit=20)
    for _ in range(10):
        ps.burst((0, 0), (255, 255, 255), count=8)
    assert len(ps.particles) == 20


def test_kill_spawns_particles(game):
    e = Enemy(0, 300)
    e.hp = 0
    game.enemies.append(e)
    game.step(1 / 60, make_keys())
    assert len(game.particles.particles) == settings.KILL_PARTICLES


def test_particles_do_not_change_gameplay_randomness(pygame_ready):
    """特效用自己的亂數：同一個種子，敵人生成的位置不受特效影響。"""
    def spawn_positions(with_fx):
        g = Game(pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)),
                 rng=random.Random(8))
        g.weapon.cooldown = g.weapon.timer = 1e9
        if with_fx:
            for _ in range(20):
                g.particles.burst((0, 0), (255, 255, 255))
        for _ in range(120):
            g.step(1 / 60, make_keys())
        return [tuple(e.pos) for e in g.enemies]
    assert spawn_positions(False) == spawn_positions(True)


# ---- 受傷紅光 ----
def test_hurt_flash_draws_red_edge(game):
    game.step(1 / 60, make_keys())
    calm = game.screen.get_at((2, 270))
    game.player.take_damage(1)
    game.draw()
    hurt = game.screen.get_at((2, 270))
    assert hurt.r > calm.r + 30
