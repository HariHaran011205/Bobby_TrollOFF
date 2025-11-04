from bot import Bot
import pyrogram.utils
import time
import traceback

pyrogram.utils.MIN_CHANNEL_ID = -1009147483647

if __name__ == "__main__":
    while True:
        try:
            Bot().run()
        except Exception as e:
            print(f"[AUTO-RESTART] Bot crashed due to: {e}")
            traceback.print_exc()
            time.sleep(10)  # wait 5 seconds before restarting
            print("[AUTO-RESTART] Restarting bot...")
