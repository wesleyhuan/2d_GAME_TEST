# Emberwatch (燼燈守夜)

**English** | [繁體中文](README.zh-TW.md)

An original 2D survivor-style action game, built from scratch in Python with [pygame-ce](https://pyga.me/).
You are Lumi, a lantern-bearing night warden surrounded by creatures of ash. Attacks fire automatically; you move, collect experience and choose upgrades. How long can you last?

## Requirements
- Python 3.10 or newer
- Windows, macOS or Linux

## Install
```bash
git clone https://github.com/wesleyhuan/2d_GAME_TEST.git
cd 2d_GAME_TEST
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```
> If the old `pygame` package is installed in the same environment, run `pip uninstall pygame` first. Both it and `pygame-ce` are imported as `pygame`, so having both causes conflicts.

## Run
```bash
python main.py
```

## Controls
| Key | Action |
|---|---|
| WASD / arrow keys | Move (attacks are automatic) |
| 1 / 2 / 3 or click a card | Pick an upgrade when you level up |
| P | Pause / resume (also pauses automatically when the window loses focus) |
| M | Mute / unmute |
| R or Enter | Play again after game over |
| Esc | Quit |

## Gameplay
- **Enemies**
  - Ashling: the basic enemy.
  - Flitter: appears after 30 seconds; nearly as fast as you, but fragile.
  - Cinderhulk: appears after 60 seconds; big and tough, drops a large gold gem.
  - Newly spawned enemies get tougher over time, and while you move, some spawn ahead of you.
- **Weapons**
  - Ember Bolt: available from the start; fires at the nearest enemy in range.
  - Wardflies: unlocked from an upgrade card; fireflies circle you and burn enemies they touch.
- **Upgrades** (pick one of three on each level-up): Rapid Flame (fire rate), Searing Core (+1 damage), Split Ember (+1 bolt), Far Flame (range), Light Steps (move speed), Ember Pull (pickup range), Wardflies, Hearth (max HP and healing).
- **Health**: touching enemies costs HP, followed by a short invulnerability window. The run ends at 0 HP.
- **Score** = points from defeated enemies + seconds survived. The best score is stored in `highscore.json`; delete that file to reset it.
- **Sound** effects are synthesized in code, so no audio files are needed. Without an audio device the game runs silently.

The in-game text is in Traditional Chinese when a Chinese font is found on your computer (for example Microsoft JhengHei on Windows), and in English otherwise.

## Run the tests
```bash
python -m pytest -v
```
The tests use dummy video and audio drivers, so they need no window and also run on headless servers.

## Developer tools
```bash
python tools/benchmark.py          # compare brute-force vs. spatial-grid collision speed
python tools/balance.py            # test difficulty with two autoplay bots (default: up to 240 s, 3 runs)
python tools/balance.py 600 5      # up to 600 s per run, 5 runs
```
`balance.py` uses two bots that represent opposite extremes; a real player lands somewhere in between:
- `wander` ignores enemies and walks a fixed square.
- `dodge` does nothing but steer away from nearby enemies.

Run it after changing numbers to check that the game hasn't become far too hard or too easy.

## Tuning
- `emberwatch/settings.py`: player speed and HP, weapons, spawn rate, the chance of spawning ahead of the player (`SPAWN_AHEAD_CHANCE`), and more.
- `emberwatch/enemy_types.py`: HP, speed, damage and unlock time for each enemy. Add one entry here to add a new enemy.
- `emberwatch/upgrades.py`: upgrade options. Add one entry to `UPGRADES` to add a new upgrade.

## Project layout
| File | Purpose |
|---|---|
| `main.py` | Entry point |
| `emberwatch/game.py` | Main loop and game states (playing, choosing an upgrade, paused, game over) |
| `emberwatch/player.py`, `enemy.py`, `enemy_types.py` | Player and enemies |
| `emberwatch/weapon.py`, `orbit.py` | The two weapons |
| `emberwatch/spawner.py` | Enemy spawning |
| `emberwatch/spatial_grid.py`, `separation.py` | Spatial-grid collision optimization and enemy separation |
| `emberwatch/gems.py`, `progression.py`, `upgrades.py` | Experience gems, levels and upgrades |
| `emberwatch/ui.py`, `fonts.py`, `particles.py`, `audio.py` | HUD and menus, fonts, particle effects, sound |
| `tests/` | Tests |
| `tools/` | Performance and difficulty tools |

## Development history
- [x] 1. WASD movement and a follow camera
- [x] 2. Enemies spawn off-screen and chase the player
- [x] 3. Auto-attack the nearest enemy
- [x] 4. Experience gems and pick-one-of-three level-ups
- [x] 5. Spatial-grid collision optimization
- [x] Expansion: damage and game over, timer and score, new enemies, a second weapon, sound
- [x] Balance pass, pause, kill particles, hurt flash
- [ ] Replace the placeholder art with custom character sprites
