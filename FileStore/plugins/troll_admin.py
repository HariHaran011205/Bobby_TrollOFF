from pyrogram import filters
from pyrogram.types import Message
from bot import Bot
from database.database import db
from plugins.troll_hooks import DEBUG_TROLL

# only owner can toggle debug
OWNER_ID = 1103392937


@Bot.on_message(filters.command("troll") & filters.user(OWNER_ID))
async def set_troll(client, message: Message):
    try:
        args = message.text.split()
        if len(args) < 3:
            return await message.reply("Usage: /troll user_id percentage")
        user_id = int(args[1])
        percent = int(args[2].replace("%", ""))
        await db.troll_data.update_one(
            {"_id": user_id},
            {"$set": {"percentage": percent}},
            upsert=True
        )
        await message.reply(f"✅ User {user_id} will now be trolled {percent}% of the time.")
    except Exception as e:
        await message.reply(f"❌ Error: {e}")


@Bot.on_message(filters.command("rmtroll") & filters.user(OWNER_ID))
async def remove_troll(client, message: Message):
    try:
        args = message.text.split()
        if len(args) < 2:
            return await message.reply("Usage: /rmtroll user_id")
        user_id = int(args[1])
        await db.troll_data.delete_one({"_id": user_id})
        await message.reply(f"✅ User {user_id} removed from troll list.")
    except Exception as e:
        await message.reply(f"❌ Error: {e}")


@Bot.on_message(filters.command("troll_list") & filters.user(OWNER_ID))
async def troll_list(client, message: Message):
    trolls = await db.troll_data.find().to_list(length=None)
    if not trolls:
        return await message.reply("No troll users set.")
    text = "<b>🎭 Troll Users:</b>\n\n"
    for u in trolls:
        percent = u.get("percentage", 100)  # default 100%
        text += f"👤 {u['_id']} → {percent}% chance\n"
    await message.reply(text)



@Bot.on_message(filters.command("debug_troll_on") & filters.user(OWNER_ID))
async def debug_on(client, message: Message):
    from plugins import troll_hooks
    troll_hooks.DEBUG_TROLL = True
    await message.reply("🐞 Troll debug logging enabled.")


@Bot.on_message(filters.command("debug_troll_off") & filters.user(OWNER_ID))
async def debug_off(client, message: Message):
    from plugins import troll_hooks
    troll_hooks.DEBUG_TROLL = False
    await message.reply("🐞 Troll debug logging disabled.")
