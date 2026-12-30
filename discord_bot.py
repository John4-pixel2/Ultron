#!/usr/bin/env python3
"""
🎮 Discord Bot Alternative - Funktioniert wo Telegram blockiert ist
"""
import os
import asyncio
from pathlib import Path

# Discord API (einfacher, weniger blockiert)
try:
    import discord
    from discord.ext import commands
except ImportError:
    print("📦 Installiere discord.py...")
    import subprocess

    subprocess.run(["pip", "install", "-q", "discord.py"])
    import discord
    from discord.ext import commands

# Bot-Logik aus telegram_sommelier.py wiederverwenden
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from telegram_sommelier import SommelierContext

# Discord Bot Setup
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Kontext laden
context = SommelierContext.load("config/aios_context.json")


@bot.event
async def on_ready():
    print(f"🎮 Discord Bot online als {bot.user}")


@bot.command()
async def start(ctx):
    """Willkommen"""
    await ctx.send(
        f"""🍷 **Master Sommelier AI**

🎯 Mission: {context.mission}

**Commands:**
• `!level` - Dein Leadership Level
• `!progress` - XP Dashboard
• `!challenge` - Daily Challenge
• `!help` - Alle Commands"""
    )


@bot.command()
async def level(ctx):
    """Leadership Level anzeigen"""
    await ctx.send(
        """🎯 **Your Leadership Level**

📋 Level 1: Position (25%)
⭐ XP: 245 | 🔥 Streak: 3 days

Next: 🤝 Permission (500 XP needed)
"""
    )


@bot.command()
async def progress(ctx):
    """Fortschritt anzeigen"""
    await ctx.send(
        """📈 **Progress Dashboard**

🏅 Level: 2 | XP: 245
📊 Progress: ███░░░░░░░ 25%

🎖️ Badges: 🔰 Explorer, 💡 Contributor
"""
    )


@bot.command()
async def challenge(ctx):
    """Daily Challenge"""
    await ctx.send(
        """🎯 Daily Challenge

Today: Share a resource with the community
💰 Reward: 50 XP

Status: ⏳ Not completed yet
"""
    )


@bot.command()
async def help(ctx):
    """Hilfe anzeigen"""
    await ctx.send(
        """🍷 **Commands:**

🎯 `!level` - Leadership Level
📈 `!progress` - XP Dashboard
🎯 `!challenge` - Daily Challenge
🤖 `!ask [question]` - Frage stellen

Bot läuft ohne Telegram API! 🎉
"""
    )


@bot.command()
async def ask(ctx, *, question):
    """Frage stellen"""
    await ctx.send(
        f"🤖 Du fragst: **{question}**\n\nAntwort: Das ist eine großartige Frage! Nutze `!level` um deinen Status zu sehen."
    )


def main():
    # Token aus .env oder manuell setzen
    token = os.getenv("DISCORD_BOT_TOKEN")

    if not token:
        print("⚠️  DISCORD_BOT_TOKEN nicht gefunden")
        print("1. Gehe zu https://discord.com/developers/applications")
        print("2. New Application → Bot → Enable Message Content Intent")
        print("3. Copy Token → .env: DISCORD_BOT_TOKEN=dein_token")
        print(
            "\nODER: Bot einladen: https://discord.com/oauth2/authorize?client_id=DEINE_ID&permissions=2048&scope=bot"
        )
        return

    print("🚀 Starte Discord Bot...")
    bot.run(token)


if __name__ == "__main__":
    main()
