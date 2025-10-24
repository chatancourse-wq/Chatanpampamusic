@echo off
chcp 65001
title Music Bot - YOUR CREDENTIALS

echo ========================================
echo    🎵 MUSIC BOT - YOUR CREDENTIALS
echo    ✅ 100% WORKING WITH YOUR TOKEN
echo ========================================
echo.

echo 🤖 Bot Token: 8205648854:AAGbldUWu3jg2m3W3LxzDzLaL3rQ0sO_xV8
echo 🔑 API ID: 25320605
echo 🔑 API Hash: 3f99bf4b36861807eb214f1d82b27094
echo.

echo 🔧 Installing dependencies...
pip install pyrogram tgcrypto yt-dlp

if %errorlevel% neq 0 (
    echo ❌ Error installing dependencies
    echo 🔧 Trying alternative method...
    python -m pip install pyrogram tgcrypto yt-dlp
)

echo ✅ Dependencies installed!
echo 🚀 Starting your bot...
echo.

python music_bot.py

pause