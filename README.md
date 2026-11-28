# Imposter Discord Bot

A Discord party game bot with multiple games — all played in a voice channel. Assign secret words, hunt down imposters, and figure out who (or what) you are.

Type `!help` in Discord to see all commands.

---

## Requirements

- Python 3.8+
- A Discord bot token

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/tahsincihan/Imposter-discord-bot.git
cd Imposter-discord-bot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create a Discord bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **New Application**, give it a name, then go to the **Bot** tab
3. Click **Reset Token** and copy your token
4. Under **Privileged Gateway Intents**, enable:
   - **Message Content Intent**
5. Go to **OAuth2 → URL Generator**, select `bot` scope and the following permissions:
   - Send Messages
   - Read Message History
   - Add Reactions
6. Use the generated URL to invite the bot to your server

### 4. Configure your token

Create a `.env` file in the project root:

```
DISCORD_BOT=your_token_here
```

### 5. Run the bot

```bash
python main.py
```

---

## Games

### 🕵️ Imposter

Everyone gets the same secret word — except one person (the imposter) who only gets a vague hint. Players take turns describing their word without saying it. Vote to find the imposter.

| Command | Description |
|---|---|
| `!imposter` | Start a game with random everyday words |
| `!imposterfoot` | Start a game with famous footballers |
| `!reveal` | Count votes and reveal the imposter |

**How to play:**
1. Join a voice channel with at least one other person (max 10)
2. Type `!imposter` or `!imposterfoot`
3. Each player gets a **DM** with their secret word — the imposter gets only a vague hint
4. Take turns describing your word without saying it directly
5. React to the voting message with the number of the player you suspect
6. Type `!reveal` to count votes and unmask the imposter

---

### 🌟 Guess Who

Everyone gets secretly assigned something — a celebrity, an animal, a food, an object, and more. You can see what everyone else is, but not your own. Ask yes/no questions in VC to figure out what you are. First to guess correctly wins!

| Command | Description |
|---|---|
| `!guesswho` | Start a game — everyone gets a secret assignment |
| `!uncover @player` | Reveal a specific player's assignment publicly |
| `!allwords` | Reveal everyone's assignment and end the game |

**How to play:**
1. Join a voice channel with at least one other person
2. Type `!guesswho`
3. Each player gets a **DM** showing what everyone else is — but not themselves
4. Take turns asking yes/no questions out loud in VC
5. When you think you know, say it out loud — use `!uncover @player` to confirm, or `!allwords` to end the game

---

## Notes

- All players must be in the same voice channel when the game starts
- Players must have **DMs enabled** — the bot sends secret assignments privately
- Only one game per type can be active per text channel at a time
- Type `!help` for a quick command reference in Discord
