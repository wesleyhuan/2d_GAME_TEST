import random

import pygame
import pytest

from conftest import make_keys
from emberwatch import settings
from emberwatch.audio import Audio, build_sounds, synth
from emberwatch.enemy import Enemy


def test_synth_length_and_range():
    s = synth(22050, 0.1, 440)
    assert len(s) == 2205
    assert max(abs(v) for v in s) <= 32767


def test_envelope_fades_out():
    s = synth(22050, 0.2, 440, wave="square", volume=1.0)
    head = max(abs(v) for v in s[200:600])
    tail = max(abs(v) for v in s[-300:])
    assert tail < head * 0.05                       # 結尾幾乎無聲：不會「喀」一聲切掉


def test_noise_is_reproducible():
    assert synth(22050, 0.05, 0, wave="noise", seed=3) == synth(22050, 0.05, 0, wave="noise", seed=3)


def test_all_game_sounds_exist():
    sounds = build_sounds(22050)
    assert {"shoot", "hit", "kill", "pickup", "hurt", "levelup", "gameover"} <= sounds.keys()
    assert all(len(s) > 0 for s in sounds.values())


def test_disabled_audio_is_silent_and_safe():
    a = Audio(enabled=False)
    assert not a.available
    a.play("shoot")                                 # 不會出錯


def test_missing_sound_device_is_handled(monkeypatch):
    monkeypatch.setattr(pygame.mixer, "get_init", lambda: None)

    def boom(*args, **kwargs):
        raise pygame.error("no audio device")
    monkeypatch.setattr(pygame.mixer, "init", boom)
    a = Audio()
    assert not a.available
    a.play("hurt")


class FakeSound:
    def __init__(self):
        self.plays = 0

    def play(self):
        self.plays += 1


def test_mute_toggle():
    a = Audio(enabled=False)
    a.available, a.sounds = True, {"shoot": FakeSound()}
    a.play("shoot")
    a.toggle_mute()
    a.play("shoot")
    assert a.sounds["shoot"].plays == 1
    a.toggle_mute()
    a.play("shoot")
    assert a.sounds["shoot"].plays == 2


class RecordingAudio:
    available, muted = True, False

    def __init__(self):
        self.played = []

    def play(self, name):
        self.played.append(name)

    def toggle_mute(self):
        self.muted = not self.muted


def test_game_plays_each_sound_once_per_frame(pygame_ready):
    from emberwatch.game import Game
    rec = RecordingAudio()
    g = Game(pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)),
             rng=random.Random(0), audio=rec)
    g.spawner.max_enemies = 0
    g.weapon.count = 5                              # 一次射 5 顆
    g.enemies.append(Enemy(150, 0))
    g.step(1 / 60, make_keys())
    assert rec.played.count("shoot") == 1           # 5 顆火球也只播一次


def test_m_key_toggles_mute_in_game(pygame_ready):
    from emberwatch.game import Game
    rec = RecordingAudio()
    g = Game(pygame.Surface((320, 240)), audio=rec)
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m))
    g.handle_events()
    assert rec.muted


def test_real_audio_with_dummy_driver(pygame_ready):
    """測試環境用 dummy 音效驅動：能初始化就要把每個音效都建好。"""
    a = Audio()
    if a.available:
        assert set(a.sounds) == set(build_sounds(22050))
        a.play("levelup")
