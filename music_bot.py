import os
import logging
import asyncio
import yt_dlp
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
from config import *

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create downloads folder
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Initialize bot with YOUR credentials
app = Client(
    "music_bot", 
    api_id=API_ID, 
    api_hash=API_HASH, 
    bot_token=BOT_TOKEN
)

print("🤖 Bot initialized with your credentials!")
print(f"✅ API ID: {API_ID}")
print(f"✅ API HASH: {API_HASH}")
print(f"✅ BOT TOKEN: {BOT_TOKEN[:10]}...")

class MusicDownloader:
    def __init__(self):
        self.ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
            'restrictfilenames': True,
            'noplaylist': True,
            'nocheckcertificate': True,
            'ignoreerrors': False,
            'logtostderr': False,
            'quiet': True,
            'no_warnings': True,
            'default_search': 'auto',
        }
    
    def download_audio(self, query):
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(query, download=True)
                filename = ydl.prepare_filename(info)
                return filename, info
        except Exception as e:
            logger.error(f"Download error: {e}")
            return None, None

downloader = MusicDownloader()

@app.on_message(filters.command("start"))
async def start_handler(client, message: Message):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎵 Download Music", switch_inline_query_current_chat="")],
        [InlineKeyboardButton("📞 Contact", url=SUPPORT_CHAT)]
    ])
    
    await message.reply_text(
        f"🎵 **Music Downloader Bot**\n\n"
        f"**🤖 Bot Status:** ✅ ACTIVE\n"
        f"**👤 Owner:** {SUPPORT_CHAT}\n\n"
        f"**📋 Commands:**\n"
        f"• /play <song_name> - Download music\n"
        f"• /help - Show all commands\n"
        f"• /info - Bot information\n\n"
        f"**Example:** `/play shape of you`",
        reply_markup=keyboard
    )

@app.on_message(filters.command("play"))
async def play_handler(client, message: Message):
    if len(message.command) < 2:
        await message.reply_text("❌ **Usage:** /play <song_name_or_url>\n\n**Example:** `/play tum hi ho`")
        return
    
    query = " ".join(message.command[1:])
    
    # Send searching message
    progress_msg = await message.reply_text(f"🔍 **Searching for:** `{query}`\n\n⏳ Please wait...")
    
    try:
        # Download audio
        file_path, info = downloader.download_audio(query)
        
        if file_path and os.path.exists(file_path):
            # Check file size (Telegram limit ~50MB)
            file_size = os.path.getsize(file_path) / (1024 * 1024)
            
            if file_size > 50:
                await progress_msg.edit_text("❌ File too large! Max 50MB")
                os.remove(file_path)
                return
            
            # Get audio info
            title = info.get('title', 'Unknown Title')
            artist = info.get('uploader', 'Unknown Artist')
            duration = info.get('duration', 0)
            
            # Convert duration to minutes:seconds
            if duration > 0:
                minutes = duration // 60
                seconds = duration % 60
                duration_str = f"{minutes}:{seconds:02d}"
            else:
                duration_str = "Unknown"
            
            await progress_msg.edit_text("📤 **Uploading audio...**")
            
            # Send audio file
            await message.reply_audio(
                audio=file_path,
                title=title[:64],
                performer=artist[:64],
                duration=duration,
                caption=f"🎵 **{title}**\n👤 **{artist}**\n⏰ **Duration:** {duration_str}\n\n✅ Downloaded via @{client.me.username}"
            )
            
            await progress_msg.delete()
            
            # Clean up
            try:
                os.remove(file_path)
                logger.info(f"Downloaded and sent: {title}")
            except Exception as e:
                logger.error(f"Cleanup error: {e}")
                
        else:
            await progress_msg.edit_text("❌ Download failed! Try different song or check the URL.")
            
    except Exception as e:
        logger.error(f"Error in play handler: {e}")
        await progress_msg.edit_text("❌ Error occurred! Please try again later.")

@app.on_message(filters.command("help"))
async def help_handler(client, message: Message):
    help_text = """
🎵 **Music Bot Help Guide**

**📋 Available Commands:**
/start - Start the bot
/play <song> - Download music from YouTube
/help - Show this help message
/info - Bot information

**🎯 Examples:**
• `/play tum hi ho`
• `/play https://youtube.com/watch?v=xxx`
• `/play shape of you ed sheeran`

**⚡ Features:**
• High quality audio downloads
• Fast YouTube search
• Support for all audio formats
• 24/7 available

**👤 Owner:** @CHATAN_CHEAT_OP
**🤖 Bot:** @{bot_username}
""".format(bot_username=client.me.username)
    
    await message.reply_text(help_text)

@app.on_message(filters.command("info"))
async def info_handler(client, message: Message):
    # Count files in download directory
    try:
        file_count = len([f for f in os.listdir(DOWNLOAD_DIR) if os.path.isfile(os.path.join(DOWNLOAD_DIR, f))])
    except:
        file_count = 0
    
    info_text = f"""
🤖 **Bot Information**

**📊 Status:** ✅ ACTIVE & WORKING
**👤 Username:** @{client.me.username}
**🆔 Bot ID:** {client.me.id}
**📞 Support:** {SUPPORT_CHAT}

**💾 Storage:**
• Download Folder: `{DOWNLOAD_DIR}`
• Files Processed: `{file_count}`

**🔧 Technical:**
• API ID: `{API_ID}`
• API Hash: `{API_HASH}`
• Bot Token: `{BOT_TOKEN[:10]}...`

**🎵 Powered by:** Pyrogram & yt-dlp
"""
    await message.reply_text(info_text)

print("🎵 Music Bot Starting...")
print("✅ All handlers registered")
print("🚀 Connecting to Telegram...")

if __name__ == "__main__":
    try:
        app.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        print("🔧 Please check your credentials and internet connection")