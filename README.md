# Orbit Defender
A small arcade game built with Python and pygame. Control a ship orbiting a planet, 
shoot asteroids, survive waves that progressively gets difficult, and spend scrap on upgrades.

## Game Controls
- **A/D:** Move around the planet
- **SPACE:** Shoot
- **1-9:** Buy corresponding upgrade in the shop
- **ENTER:** Start game
- **R:** Restart after game over
- **ESC:** Pause/Resume
- **M:** Go back to main menu when paused

## Running the game
1. Install Python.
2. Install pygame: `python -m pip install pygame-ce`.
3. From the project folder, run `python main.py`.

## Game files
- `main.py` - Game loops, input, collisions, UIs, and states
- `entities.py` - Asteroids and wave builder
- `assets.py` - image, music, and sfx loader
- `settings.py` - Game constants, difficulty, and upgrades settings used for balancing
- `boss.py` - contains boss classes and its related functions
- `assets/` - Image, sfx, font, and music assets
- `art/` - Image assets in .ase format
- `docs/` - Balance changes logs and game design document

## Credits and licenses
See [CREDITS.md](CREDITS.md) for assets credit and licenses