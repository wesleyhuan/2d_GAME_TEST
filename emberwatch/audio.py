"""音效：不用任何音效檔，全部用數學「合成」出來。

聲音就是空氣的振動。數位聲音 = 每秒取樣很多次（例如 22050 次），
每個樣本是一個 -32768 ~ 32767 的整數，代表那一刻喇叭膜片的位置。

    正弦波 sin：柔和的「嗚——」
    方波 square：有點刺的電子音「嗶」（老遊戲機的聲音）
    雜訊 noise：隨機數字，聽起來像「沙」，適合撞擊聲

再乘上「音量包絡」（一開始大聲、慢慢變小），就是一個短音效。
沒有喇叭或音效卡的電腦上，這個模組會安靜地停用，遊戲照樣能玩。
"""
import math
import random
from array import array

import pygame

from . import settings


def synth(rate: int, duration: float, freq_start: float, freq_end: float | None = None,
          wave: str = "square", volume: float = 0.5, seed: int = 0) -> array:
    """產生一段單聲道 16-bit 聲音。頻率可以從 freq_start 滑到 freq_end（滑音）。"""
    freq_end = freq_start if freq_end is None else freq_end
    n = max(1, int(rate * duration))
    rng = random.Random(seed)
    samples = array("h")
    phase = 0.0
    for i in range(n):
        t = i / n                                   # 0 → 1：進行到哪裡了
        freq = freq_start + (freq_end - freq_start) * t
        # 相位累加：頻率在變的時候，用累加的方式聲音才不會「喀」一聲斷掉
        phase += freq / rate
        if wave == "sine":
            v = math.sin(phase * math.tau)
        elif wave == "square":
            v = 1.0 if (phase % 1.0) < 0.5 else -1.0
        else:  # noise
            v = rng.uniform(-1, 1)
        attack = min(1.0, i / (rate * 0.005))        # 頭 5 毫秒淡入，避免爆音
        envelope = attack * (1 - t) ** 2             # 之後快速衰減
        samples.append(int(v * envelope * volume * 32767))
    return samples


def concat(*parts: array) -> array:
    out = array("h")
    for p in parts:
        out.extend(p)
    return out


def build_sounds(rate: int) -> dict:
    """遊戲用到的所有音效。回傳 {名稱: 樣本陣列}。"""
    return {
        "shoot":   synth(rate, 0.06, 880, 660, "square", 0.18),
        "hit":     synth(rate, 0.05, 0, 0, "noise", 0.25, seed=1),
        "kill":    synth(rate, 0.09, 520, 180, "square", 0.22),
        "pickup":  synth(rate, 0.07, 900, 1500, "sine", 0.30),
        "hurt":    concat(synth(rate, 0.12, 160, 70, "square", 0.40),
                          synth(rate, 0.06, 0, 0, "noise", 0.25, seed=2)),
        "levelup": concat(*(synth(rate, 0.09, f, f, "sine", 0.40) for f in (523, 659, 784, 1047))),
        "gameover": concat(*(synth(rate, 0.22, f, f * 0.9, "square", 0.30) for f in (392, 330, 262, 196))),
    }


class Audio:
    def __init__(self, enabled: bool = True):
        self.available = False
        self.muted = False
        self.sounds = {}
        if not enabled:
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
            rate, fmt, channels = pygame.mixer.get_init()
        except pygame.error:
            return                                  # 沒有音效裝置：靜音模式
        if fmt != -16:
            return                                  # 我們只會產生 16-bit 樣本
        for name, mono in build_sounds(rate).items():
            if channels > 1:
                # 立體聲要求左右聲道交錯排列：L R L R ...
                data = array("h")
                for s in mono:
                    data.extend([s] * channels)
            else:
                data = mono
            sound = pygame.mixer.Sound(buffer=data.tobytes())
            sound.set_volume(settings.MASTER_VOLUME)
            self.sounds[name] = sound
        self.available = True

    def play(self, name: str) -> None:
        if self.available and not self.muted and name in self.sounds:
            self.sounds[name].play()

    def toggle_mute(self) -> None:
        self.muted = not self.muted
