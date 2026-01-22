# Space Crystals 

A chill space shooter I made for fun. Shoot stuff, collect crystals, try not to die.

## What's in it

- 8 different ships you can unlock (some are way better than others lol)
- Enemies get harder the longer you survive
- Combo system - more kills = more points
- Power-ups that actually help
- A shop to spend your coins
- Leaderboard to track high scores
- Settings for volume, difficulty, fullscreen, etc

The whole thing has this pastel/relaxing vibe going on. Not your typical dark space shooter.

## How to play

WASD or arrows to move, space to shoot. Pretty standard stuff.
- Hold space for continuous fire
- Press P to pause
- ESC goes back to menu
- F for fullscreen toggle

## Installation

You'll need Python (3.8+) and pygame:

```bash
git clone https://github.com/zhirkoalexander-maker/pagame.git
cd pagame

pip install pygame

python test.py
```

That's it. Should just work.

## 🚀 Ships & Abilities

| Ship | Price | Ability | HP | Special |
|------|-------|---------|----|----|
| **Basic** | Free | Normal shooting | 80 | Balanced starter ship |
| **Rapid Fire** | 100💰 | Fast shooting | 60 | 2x fire rate |
| **Power Shot** | 200💰 | Triple shot | 70 | 3 bullets at once |
| *Ships

Start with the basic ship (it's okay), then buy better ones with coins:

- **Rapid Fire** (100 coins) - shoots faster but less health
- **Power Shot** (200 coins) - triple shot
- **Rainbow** (300 coins) - colorful bullets, pretty solid
- **Tank** (250 coins) - tanky boi with 120 HP
- **Sniper** (350 coins) - super fast bullets, glass cannon
- **Ghost** (400 coins) - bullets go through enemies
- **Burst** (450 coins) - 5 bullets at once, kinda OP

Each ship feels different, try them all.

## Difficulty settings

Easy mode if you're learning. Normal is balanced. Hard/Extreme for when you want pain.
Basically just changes how much damage you take from enemies.

## Saves & Leaderboard

Everything saves automatically to save.json. Your top scores, unlocked ships, settings, all that.

Leaderboard shows your best 10 runs with medals for top 3.

## Tips

- Keep your combo going for bonus points
- Power-ups are clutch, grab them when you can
- Tank ship is great for beginners
- Burst ship melts everything but you gotta be accurate
- On Extreme difficulty... good luck

## Notes

Made with Pygame. Runs on Windows/Mac/Linux.

Works best at 1280x720 but scales to other resolutions. You can go fullscreen if you want.

## TODO (maybe)

Might add sound effects and music later. Boss fights could be cool. Online leaderboard would be sick but that's a lot of work.

If you find bugs or have ideas, open an issue or whatever.

---

Have fun!
- Leaderboard history
- Settings preferences
- Total game statistics

## 🎯 Enemies

- **Crystals** (15 pts) - Collect for points
- **Asteroids** (25 pts) - 3 HP, dangerous
- **Meteors** (40 pts) - 2 HP, fire effect, fast!

## 💎 Power-ups

- ⚡ **Speed Boost** - Move faster (6s)
- 🔥 **Rapid Fire** - 3x fire rate (8s)
- 🛡️ **Shield** - Invincibility (5s)
- 💥 **Double Damage** - 2x damage (7s)

## 📊 Scoring System

- Crystals: 15 pts + combo bonus
- Asteroids: 25 pts + combo bonus
- Meteors: 40 pts + combo bonus
- Keep combo alive for multipliers!

## 🏆 High Score

Beat your high score and earn coins to unlock all ships!

## 🛠 Technical Details

- **Engine**: Pygame 2.5+
- **Python**: 3.7+
- **Resolution**: Resizable (default 1280x720)
- **FPS**: 60

## 📝 License

MIT License - feel free to modify and share!

## 🤝 Contributing

Pull requests welcome! Add new ships, enemies, or power-ups.

## 👨‍💻 Author

Made with ❤️ for space shooter fans

---

**Enjoy the game! 🎮✨**
