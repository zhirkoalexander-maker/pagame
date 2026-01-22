# ✨ Space Crystals

**Epic space shooter game with leaderboard, customizable settings, and unique ships!**

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.6+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

### Core Gameplay
- 🚀 **8 Unique Ships** with special abilities and different stats
- 🔥 **Meteor System** with spectacular fire particles
- 💥 **Combo System** - Chain kills for bonus points and coins
- 🌊 **Wave System** - Difficulty increases every 30 seconds
- ⚡ **4 Power-ups**: Shield, Speed Boost, Rapid Fire, Double Damage
- 💎 **Collectible Crystals** - Shoot or collect for points

### New Features
- 🏆 **Leaderboard** - View top 10 scores with medals (🥇🥈🥉)
- ⚙️ **Settings Menu**:
  - Display mode (Windowed/Fullscreen)
  - Volume control (0-100%)
  - Difficulty levels (Easy/Normal/Hard/Extreme)
- 💰 **Shop System** - Buy ships with earned coins
- 📊 **Auto-save system** - All progress saved automatically
- 🎨 **Beautiful pastel graphics** with smooth animations

## 🎯 Controls

- **WASD / Arrow Keys** - Move ship left/right
- **SPACE** - Shoot (hold for auto-fire)
- **P** - Pause/Resume game
- **ESC** - Return to main menu
- **F** - Toggle fullscreen (in settings)
- **R** - Restart (when game over)

## 📦 Installation

```bash
# Clone repository
git clone https://github.com/yourusername/space-crystals.git
cd space-crystals

# Create virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# or .venv\Scripts\activate on Windows

# Install pygame
pip install pygame
# or
pip install -r requirements.txt

# Run game
python test.py
```

## 🚀 Ships & Abilities

| Ship | Price | Ability | HP | Special |
|------|-------|---------|----|----|
| **Basic** | Free | Normal shooting | 80 | Balanced starter ship |
| **Rapid Fire** | 100💰 | Fast shooting | 60 | 2x fire rate |
| **Power Shot** | 200💰 | Triple shot | 70 | 3 bullets at once |
| **Rainbow** | 300💰 | Rainbow bullets | 80 | Colorful & powerful |
| **Tank** | 250💰 | High defense | 120 | Maximum HP |
| **Sniper** | 350💰 | Long range | 50 | Fastest bullets |
| **Ghost** | 400💰 | Phase shots | 65 | Bullets pass through |
| **Burst** | 450💰 | 5-shot burst | 60 | Massive spread |

## 🎮 Game Modes & Difficulty

### Difficulty Levels
- **Easy** 🟢 - 30% less damage from enemies
- **Normal** 🟡 - Standard balanced gameplay
- **Hard** 🟠 - 30% more damage from enemies
- **Extreme** 🔴 - 60% more damage, true challenge!

### Enemy Types
- **Crystals** 💎 - Slow moving, 1 HP, worth 15 points
- **Asteroids** 🪨 - Medium speed, 3 HP, worth 25 points
- **Meteors** 🔥 - Fast & fiery, 2 HP, worth 40 points

## 🏆 Leaderboard System

Your top 10 games are automatically saved and ranked by score:
- 🥇 **1st Place** - Gold medal
- 🥈 **2nd Place** - Silver medal
- 🥉 **3rd Place** - Bronze medal
- Tracks: Score, Wave, Max Combo, Coins earned

## 💾 Save System

All data automatically saved to `save.json`:
- Coins and purchases
- Unlocked ships
- Current equipped skin
- High scores
- Leaderboard history
- Settings preferences
- Total game statistics

## 💡 Tips & Strategies

1. **Build Combos** - Destroy enemies quickly to maintain combo multiplier
2. **Manage Health** - Different ships have different HP pools
3. **Collect Power-ups** - They can turn the tide of battle
4. **Choose Ship Wisely** - Each ship excels in different situations
5. **Watch Difficulty** - Start on Easy to learn, then challenge yourself!

## 🛠️ Technical Details

- **Engine**: Pygame 2.6.1
- **Language**: Python 3.13
- **Resolution**: Adaptive (default 1280x720)
- **Save Format**: JSON
- **Platform**: Cross-platform (Windows/macOS/Linux)

## 📈 Future Updates

- [ ] Sound effects and background music
- [ ] Boss battles every 10 waves
- [ ] Achievement system
- [ ] Online leaderboards
- [ ] New ship types
- [ ] Special weapons pickups
- [ ] Gamepad support

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report bugs via Issues
- Suggest features
- Submit Pull Requests
- Improve documentation

## 📄 License

MIT License - see LICENSE file for details

## 👨‍💻 Credits

Developed with ❤️ using Pygame

---

**Have fun and aim for the high score! ✨🚀**
- High scores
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
