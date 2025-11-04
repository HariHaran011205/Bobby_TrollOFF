# Don't Remove Credit @CodeFlix_Bots, @rohit_1888
# Ask Doubt on telegram @CodeflixSupport
#
# Copyright (C) 2025 by Codeflix-Bots@Github, < https://github.com/Codeflix-Bots >.
#
# This file is part of < https://github.com/Codeflix-Bots/FileStore > project,
# and is released under the MIT License.
# Please see < https://github.com/Codeflix-Bots/FileStore/blob/master/LICENSE >
#
# All rights reserved.
#

import asyncio
import os
import random
from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import UserNotParticipant, FloodWait, RPCError
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, TENC, APIC
from PIL import Image
from bot import Bot
from config import *
from plugins.troll_hooks import troll_before_start
from helper_func import *
from database.database import *

BAN_SUPPORT = f"{BAN_SUPPORT}"

# ✅ Rate-limit delay from config
try:
    RATE_MIN, RATE_MAX = map(float, RATE_LIMIT_DELAY.split(","))
except Exception:
    RATE_MIN, RATE_MAX = (0.5, 1.2)

async def safe_send(func, *args, **kwargs):
    """Wrapper to handle FloodWait / RPC errors automatically."""
    for attempt in range(3):
        try:
            return await func(*args, **kwargs)
        except FloodWait as e:
            print(f"[FloodWait] sleeping {e.value}s")
            await asyncio.sleep(e.value + 1)
        except RPCError as e:
            print(f"[RPCError] {e} – retry {attempt+1}")
            await asyncio.sleep(2 + attempt)
        except Exception as e:
            print(f"[safe_send] unexpected: {e}")
            await asyncio.sleep(2)
    return None


@Bot.on_message(filters.command('start') & filters.private)
async def start_command(client: Client, message: Message):
    user_id = message.from_user.id

    if not await db.present_user(user_id):
        try:
            await db.add_user(user_id)
        except:
            pass

    banned_users = await db.get_ban_users()
    if user_id in banned_users:
        return await message.reply_text(
            "<b>Sorry. Something Went Wrong</b>"
            "<i>Please Try Again</i>",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("Contact Support", url=BAN_SUPPORT)]]
            )
        )

    start_param = None
    if len(message.text.split()) > 1:
        start_param = message.text.split(maxsplit=1)[1]

    if not await is_subscribed(client, user_id):
        return await not_joined(client, message, start_param)

    # ✅ TROLL HOOK
    ctx = await troll_before_start(client, message)
    if ctx.get("ignore"):
        return
    troll_mode = bool(ctx.get("troll_mode"))
    troll_delay = ctx.get("delay_between_files")
    troll_delay_skip_first = bool(ctx.get("delay_skip_first", False))

    FILE_AUTO_DELETE = await db.get_del_timer()
    text = message.text
    is_retry = False
    if len(text) > 7:
        try:
            base64_string = text.split(" ", 1)[1]
            if base64_string.endswith("-retry"):
                is_retry = True
                base64_string = base64_string.replace("-retry", "")
            string = await decode(base64_string)
            argument = string.split("-")
        except Exception:
            return

        ids = []
        try:
            if len(argument) == 3:
                start = int(int(argument[1]) / abs(client.db_channel.id))
                end = int(int(argument[2]) / abs(client.db_channel.id))
                ids = range(start, end + 1) if start <= end else range(start, end - 1, -1)
            elif len(argument) == 2:
                ids = [int(int(argument[1]) / abs(client.db_channel.id))]
        except Exception:
            return

        # ✅ Queue/Waitlist warning
        await message.reply(
            "⚠️ Too many requests are incoming.\n\n"
            "Your request has been added to the processing queue.\n\n"
            "<b>Please wait and avoid spamming. Requests will be fulfilled in order.</b>"
        )

        temp_msg = await message.reply("<b>Please wait...</b>")
        try:
            messages = await get_messages(client, ids)
        except Exception as e:
            print(f"Error getting messages: {e}")
            await temp_msg.delete()
            return
        await temp_msg.delete()

        codeflix_msgs = []
        total = len(messages)

        for i, msg in enumerate(messages):
            caption = (CUSTOM_CAPTION.format(
                previouscaption=msg.caption.html if msg.caption else "",
                filename=msg.document.file_name
            ) if CUSTOM_CAPTION and msg.document else (msg.caption.html if msg.caption else ""))
            reply_markup = msg.reply_markup if DISABLE_CHANNEL_BUTTON else None

            # last mp3 with tagging
            if i == total - 1 and msg.audio and msg.audio.file_name.lower().endswith(".mp3"):
                file_path = None
                thumb_path = None
                try:
                    file_path = await msg.download()
                    await asyncio.sleep(0.1)

                    audio = MP3(file_path, ID3=ID3)
                    if audio.tags is None:
                        audio.add_tags()
                    apic_frames = audio.tags.getall("APIC") if audio.tags else []
                    audio.tags.add(TENC(encoding=3, text=f"Audio_Versee {user_id}"))
                    audio.save(v2_version=3)

                    if apic_frames:
                        try:
                            apic0 = apic_frames[0]
                            cover_data = apic0.data
                            raw_path = f"{file_path}_raw.jpg"
                            with open(raw_path, "wb") as imgf:
                                imgf.write(cover_data)
                            thumb_path = f"{file_path}_thumb.jpg"
                            with Image.open(raw_path) as img:
                                img = img.convert("RGB")
                                img.thumbnail((320, 320))
                                img.save(thumb_path, format="JPEG", quality=90)
                            os.remove(raw_path)
                        except Exception as e:
                            print(f"[thumb] failed: {e}")
                            thumb_path = None

                    sent = await safe_send(
                        client.send_audio,
                        chat_id=message.from_user.id,
                        audio=file_path,
                        caption=caption,
                        parse_mode=ParseMode.HTML,
                        duration=msg.audio.duration,
                        performer=msg.audio.performer,
                        title=msg.audio.title,
                        reply_markup=reply_markup,
                        protect_content=PROTECT_CONTENT,
                        thumb=thumb_path if thumb_path else None
                    )
                    if sent:
                        codeflix_msgs.append(sent)

                    await asyncio.sleep(random.uniform(RATE_MIN, RATE_MAX))

                    if troll_delay:
                        if troll_delay_skip_first:
                            troll_delay_skip_first = False
                        else:
                            await asyncio.sleep(troll_delay)
                except Exception as e_send:
                    print(f"[send_audio fail] {e_send}")
                    if not is_retry and message.command and len(message.command) > 1:
                        regenerate_url = f"https://t.me/{client.username}?start={message.command[1]}-retry"
                        await message.reply(
                            "❌ Sorry, your last file failed to generate.\n\n"
                            "Click below to try again 👇",
                            reply_markup=InlineKeyboardMarkup(
                                [[InlineKeyboardButton("🔄 Regenerate Last File", url=regenerate_url)]]
                            )
                        )
                    else:
                        try:
                            copied = await safe_send(
                                msg.copy,
                                chat_id=message.from_user.id,
                                caption=caption,
                                parse_mode=ParseMode.HTML,
                                reply_markup=reply_markup,
                                protect_content=PROTECT_CONTENT
                            )
                            if copied:
                                codeflix_msgs.append(copied)
                        except Exception as e_copy:
                            print(f"[retry fallback copy] failed: {e_copy}")
                finally:
                    for path in [file_path, thumb_path]:
                        try:
                            if path and os.path.exists(path):
                                os.remove(path)
                        except:
                            pass

            elif not is_retry:
                copied = await safe_send(
                    msg.copy,
                    chat_id=message.from_user.id,
                    caption=caption,
                    parse_mode=ParseMode.HTML,
                    reply_markup=reply_markup,
                    protect_content=PROTECT_CONTENT
                )
                if copied:
                    codeflix_msgs.append(copied)

                await asyncio.sleep(random.uniform(RATE_MIN, RATE_MAX))

                if troll_delay:
                    if troll_delay_skip_first:
                        troll_delay_skip_first = False
                    else:
                        await asyncio.sleep(troll_delay)

        if FILE_AUTO_DELETE > 0:
            notice = await message.reply(
                f"<b>Tʜɪs Fɪʟᴇ ᴡɪʟʟ ʙᴇ Dᴇʟᴇᴛᴇᴅ ɪɴ {get_exp_time(FILE_AUTO_DELETE)}.</b>"
            )
            reload_url = None
            if message.command and len(message.command) > 1:
                reload_url = f"https://t.me/{client.username}?start={message.command[1]}"
            asyncio.create_task(schedule_auto_delete(client, codeflix_msgs, notice, FILE_AUTO_DELETE, reload_url))
    else:
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("• ᴍᴏʀᴇ ᴄʜᴀɴɴᴇʟs •", url="https://t.me/+_TheQRWoclRjYTA1")],
            [InlineKeyboardButton("• ᴀʙᴏᴜᴛ", callback_data="about"),
             InlineKeyboardButton("ʜᴇʟᴘ •", callback_data="help")]
        ])
        await message.reply_photo(
            photo=START_PIC,
            caption=START_MSG.format(
                first=message.from_user.first_name,
                last=message.from_user.last_name,
                username=None if not message.from_user.username else '@' + message.from_user.username,
                mention=message.from_user.mention,
                id=message.from_user.id
            ),
            reply_markup=markup,
            message_effect_id=5104841245755180586
        )


async def not_joined(client: Client, message: Message, start_param: str = None):
    temp = await message.reply("<b><i>ᴡᴀɪᴛ ᴀ sᴇᴄ..</i></b>")
    user_id = message.from_user.id
    buttons = []
    try:
        all_channels = await db.show_channels()
        for chat_id in all_channels:
            try:
                await client.get_chat_member(chat_id, user_id)
            except UserNotParticipant:
                chat = await client.get_chat(chat_id)
                name = chat.title
                if chat.username:
                    url = f"https://t.me/{chat.username}"
                else:
                    invite = await client.create_chat_invite_link(chat_id)
                    url = invite.invite_link
                buttons.append([InlineKeyboardButton(text=name, url=url)])
    except Exception as e:
        print(f"not_joined error: {e}")

    if buttons:
        if start_param:
            buttons.append([InlineKeyboardButton("♻️ Tʀʏ Aɢᴀɪɴ", url=f"https://t.me/{client.username}?start={start_param}")])
        else:
            buttons.append([InlineKeyboardButton("♻️ Tʀʏ Aɢᴀɪɴ", url=f"https://t.me/{client.username}")])
        await message.reply_photo(
            photo=FORCE_PIC,
            caption=FORCE_MSG.format(
                first=message.from_user.first_name,
                last=message.from_user.last_name,
                username=None if not message.from_user.username else '@' + message.from_user.username,
                mention=message.from_user.mention,
                id=message.from_user.id
            ),
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    await temp.delete()


async def schedule_auto_delete(client: Client, codeflix_msgs: list, notification_msg: Message, file_auto_delete: int, reload_url: str = None):
    try:
        await asyncio.sleep(file_auto_delete)
    except Exception as e:
        print(f"[schedule_auto_delete] sleep interrupted: {e}")

    for snt_msg in codeflix_msgs:
        if not snt_msg:
            continue
        try:
            await snt_msg.delete()
        except Exception as e:
            mid = getattr(snt_msg, "message_id", None) or getattr(snt_msg, "id", None)
            print(f"[schedule_auto_delete] Error deleting message {mid}: {e}")

    try:
        keyboard = InlineKeyboardMarkup(
            [[InlineKeyboardButton("ɢᴇᴛ ғɪʟᴇs ᴀɢᴀɪɴ!", url=reload_url)]]
        ) if reload_url else None

        await notification_msg.edit(
            "<b>ʏᴏᴜʀ ꜰɪʟᴇs ʜᴀᴠᴇ ʙᴇᴇɴ ꜱᴜᴄᴄᴇꜱꜰᴜʟʟʏ ᴅᴇʟᴇᴛᴇᴅ.\n\nᴄʟɪᴄᴋ ᴛʜᴇ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ ᴛᴏ ɢᴇᴛ ᴛʜᴇᴍ ʙᴀᴄᴋ 👇</b>",
            reply_markup=keyboard
        )
    except Exception as e:
        print(f"Error updating notification with 'Get File Again' button: {e}")
