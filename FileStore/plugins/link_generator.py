#(©)CodeFlix_Bots

from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from bot import Bot
from helper_func import encode, get_message_id, get_shortlink, admin
import math


@Bot.on_message(filters.private & admin & filters.command('batch'))
async def batch(client: Client, message: Message):
    while True:
        try:
            first_message = await client.ask(
                text="Forward the First Message from DB Channel (with Quotes) or send the DB Channel Post Link",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60
            )
        except:
            return

        f_msg_id = await get_message_id(client, first_message)
        if f_msg_id:
            break
        else:
            await first_message.reply(
                "❌ Error\n\nThis Forwarded Post is not from my DB Channel or this link is taken from DB Channel",
                quote=True
            )
            continue

    while True:
        try:
            second_message = await client.ask(
                text="Forward the Last Message from DB Channel (with Quotes) or send the DB Channel Post Link",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60
            )
        except:
            return

        s_msg_id = await get_message_id(client, second_message)
        if s_msg_id:
            break
        else:
            await second_message.reply(
                "❌ Error\n\nThis Forwarded Post is not from my DB Channel or this link is taken from DB Channel",
                quote=True
            )
            continue

    string = f"get-{f_msg_id * abs(client.db_channel.id)}-{s_msg_id * abs(client.db_channel.id)}"
    base64_string = await encode(string)
    direct_link = f"https://telegram.me/{client.username}?start={base64_string}"

    # get alternate shortlink
    short_link = await get_shortlink(direct_link)

    reply_markup = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("🔁 Share Normal", url=f"https://telegram.me/share/url?url={direct_link}"),
                InlineKeyboardButton("✅ Share Short", url=f"https://telegram.me/share/url?url={short_link}")
            ]
        ]
    )

    await second_message.reply_text(
        f"<b>Your Batch Links:</b>\n\n"
        f"<b>Normal Link:</b>\n<code>{direct_link}</code>\n\n"
        f"<b>Shortened Link:</b>\n<code>{short_link}</code>",
        quote=True,
        reply_markup=reply_markup
    )


@Bot.on_message(filters.private & admin & filters.command('genlink'))
async def genlink(client: Client, message: Message):
    while True:
        try:
            channel_message = await client.ask(
                text="Forward Message from DB Channel (with Quotes) or send the DB Channel Post Link",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60
            )
        except:
            return

        msg_id = await get_message_id(client, channel_message)
        if msg_id:
            break
        else:
            await channel_message.reply(
                "❌ Error\n\nThis Forwarded Post is not from my DB Channel or this link is taken from DB Channel",
                quote=True
            )
            continue

    base64_string = await encode(f"get-{msg_id * abs(client.db_channel.id)}")
    direct_link = f"https://telegram.me/{client.username}?start={base64_string}"

    short_link = await get_shortlink(direct_link)

    reply_markup = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("🔁 Share Normal", url=f"https://telegram.me/share/url?url={direct_link}"),
                InlineKeyboardButton("✅ Share Short", url=f"https://telegram.me/share/url?url={short_link}")
            ]
        ]
    )

    await channel_message.reply_text(
        f"<b>Your Gen Links:</b>\n\n"
        f"<b>Normal Link:</b>\n<code>{direct_link}</code>\n\n"
        f"<b>Shortened Link:</b>\n<code>{short_link}</code>",
        quote=True,
        reply_markup=reply_markup
    )


@Bot.on_message(filters.private & admin & filters.command('batch_pro'))
async def batch_pro(client: Client, message: Message):
    print("✅ batch_pro command triggered")
    # Step 1: Get the first message ID
    while True:
        try:
            first_message = await client.ask(
                text="Forward the First Message from DB Channel (with Quotes) or send the DB Channel Post Link",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60
            )
        except:
            return

        f_msg_id = await get_message_id(client, first_message)
        if f_msg_id:
            break
        else:
            await first_message.reply("❌ Error\n\nThis is not from the DB Channel or invalid link.", quote=True)

    # Step 2: Total files
    while True:
        try:
            total_files_message = await client.ask(
                text="Enter the total number of files to process:",
                chat_id=message.from_user.id,
                filters=filters.text,
                timeout=60
            )
        except:
            return
        if total_files_message.text.isdigit():
            total_files = int(total_files_message.text)
            break
        else:
            await total_files_message.reply("❌ Error\n\nPlease enter a valid number.", quote=True)

    # Step 3: Last message
    while True:
        try:
            last_message = await client.ask(
                text="Forward the Last Message from DB Channel (with Quotes) or send the DB Channel Post Link",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60
            )
        except:
            return

        l_msg_id = await get_message_id(client, last_message)
        if l_msg_id:
            break
        else:
            await last_message.reply("❌ Error\n\nThis is not from the DB Channel or invalid link.", quote=True)

    # Step 4: Batch size
    while True:
        try:
            batch_size_message = await client.ask(
                text="Enter the number of files per batch:",
                chat_id=message.from_user.id,
                filters=filters.text,
                timeout=60
            )
        except:
            return
        if batch_size_message.text.isdigit():
            batch_size = int(batch_size_message.text)
            break
        else:
            await batch_size_message.reply("❌ Error\n\nPlease enter a valid number.", quote=True)

    # Step 5: Episode range
    while True:
        try:
            ep_range_message = await client.ask(
                text="Enter the Episode Range (e.g. 101-200):",
                chat_id=message.from_user.id,
                filters=filters.text,
                timeout=60
            )
        except:
            return
        if "-" in ep_range_message.text:
            try:
                ep_start, ep_end = map(int, ep_range_message.text.split("-"))
                break
            except:
                await ep_range_message.reply("❌ Error\n\nPlease enter in format like 101-200.", quote=True)
        else:
            await ep_range_message.reply("❌ Error\n\nPlease enter in format like 101-200.", quote=True)

    batching_msg = await message.reply_text("📦 Generating batch links, please wait...")

    # Calculate number of batches
    num_batches = math.ceil(total_files / batch_size)
    batch_links = []

    for i in range(num_batches):
        start_id = f_msg_id + i * batch_size
        end_id = min(f_msg_id + (i + 1) * batch_size - 1, l_msg_id)
        batch_string = f"get-{start_id * abs(client.db_channel.id)}-{end_id * abs(client.db_channel.id)}"
        base64_string = await encode(batch_string)
        direct_link = f"https://telegram.me/{client.username}?start={base64_string}"

        short_link = await get_shortlink(direct_link)

        # Episode range for this batch
        ep_start_batch = ep_start + i * batch_size
        ep_end_batch = min(ep_start + (i + 1) * batch_size - 1, ep_end)
        batch_links.append((f"{ep_start_batch}-{ep_end_batch}", short_link))

    # Prepare final output in pairs like your Controller Bot style
    lines = []
    for i in range(0, len(batch_links), 2):
        if i + 1 < len(batch_links):
            lines.append(f"{batch_links[i][0]} - {batch_links[i][1]} | {batch_links[i+1][0]} - {batch_links[i+1][1]}")
        else:
            lines.append(f"{batch_links[i][0]} - {batch_links[i][1]}")

    # Join batches
    final_text = "\n".join(lines)

    # Add tutorial + issues block safely at the end
    final_text = (
        f"{final_text}\n\n"
        "Tutorial 🎥 - https://t.me/PFM_Shorten_Links_Opening_Videos/48 | "
        "Issues ⁉️ - https://t.me/+Quk1FdZ07QpmZDFl"
    )

    await batching_msg.edit_text(
        f"<b>Your batch_pro Links:</b>\n\n{final_text}"
    )


# ----------------- NEW batch_plus -----------------
@Bot.on_message(filters.private & admin & filters.command('batch_plus'))
async def batch_plus(client: Client, message: Message):
    print("✅ batch_plus command triggered")
    # Step 1: Get the first message ID
    while True:
        try:
            first_message = await client.ask(
                text="Forward the First Message from DB Channel (with Quotes) or send the DB Channel Post Link",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60
            )
        except:
            return

        f_msg_id = await get_message_id(client, first_message)
        if f_msg_id:
            break
        else:
            await first_message.reply("❌ Error\n\nThis is not from the DB Channel or invalid link.", quote=True)

    # Step 2: Total files
    while True:
        try:
            total_files_message = await client.ask(
                text="Enter the total number of files to process:",
                chat_id=message.from_user.id,
                filters=filters.text,
                timeout=60
            )
        except:
            return
        if total_files_message.text.isdigit():
            total_files = int(total_files_message.text)
            break
        else:
            await total_files_message.reply("❌ Error\n\nPlease enter a valid number.", quote=True)

    # Step 3: Last message
    while True:
        try:
            last_message = await client.ask(
                text="Forward the Last Message from DB Channel (with Quotes) or send the DB Channel Post Link",
                chat_id=message.from_user.id,
                filters=(filters.forwarded | (filters.text & ~filters.forwarded)),
                timeout=60
            )
        except:
            return

        l_msg_id = await get_message_id(client, last_message)
        if l_msg_id:
            break
        else:
            await last_message.reply("❌ Error\n\nThis is not from the DB Channel or invalid link.", quote=True)

    # Step 4: Batch size
    while True:
        try:
            batch_size_message = await client.ask(
                text="Enter the number of files per batch:",
                chat_id=message.from_user.id,
                filters=filters.text,
                timeout=60
            )
        except:
            return
        if batch_size_message.text.isdigit():
            batch_size = int(batch_size_message.text)
            break
        else:
            await batch_size_message.reply("❌ Error\n\nPlease enter a valid number.", quote=True)

    # Step 5: Episode range
    while True:
        try:
            ep_range_message = await client.ask(
                text="Enter the Episode Range (e.g. 101-200):",
                chat_id=message.from_user.id,
                filters=filters.text,
                timeout=60
            )
        except:
            return
        if "-" in ep_range_message.text:
            try:
                ep_start, ep_end = map(int, ep_range_message.text.split("-"))
                break
            except:
                await ep_range_message.reply("❌ Error\n\nPlease enter in format like 101-200.", quote=True)
        else:
            await ep_range_message.reply("❌ Error\n\nPlease enter in format like 101-200.", quote=True)

    batching_msg = await message.reply_text("📦 Generating batch_plus direct links, please wait...")

    # Calculate number of batches
    num_batches = math.ceil(total_files / batch_size)
    batch_links = []

    for i in range(num_batches):
        start_id = f_msg_id + i * batch_size
        end_id = min(f_msg_id + (i + 1) * batch_size - 1, l_msg_id)
        batch_string = f"get-{start_id * abs(client.db_channel.id)}-{end_id * abs(client.db_channel.id)}"
        base64_string = await encode(batch_string)
        direct_link = f"https://telegram.me/{client.username}?start={base64_string}"

        # Episode range for this batch
        ep_start_batch = ep_start + i * batch_size
        ep_end_batch = min(ep_start + (i + 1) * batch_size - 1, ep_end)
        batch_links.append((f"{ep_start_batch}-{ep_end_batch}", direct_link))

    # Prepare final output in pairs like Controller Bot style
    lines = []
    for i in range(0, len(batch_links), 2):
        if i + 1 < len(batch_links):
            lines.append(f"{batch_links[i][0]} - {batch_links[i][1]} | {batch_links[i+1][0]} - {batch_links[i+1][1]}")
        else:
            lines.append(f"{batch_links[i][0]} - {batch_links[i][1]}")

    # Join batches
    final_text = "\n".join(lines)

    # Add tutorial + issues block safely at the end
    final_text = (
        f"{final_text}\n\n"
        "Tutorial 🎥 - https://t.me/PFM_Shorten_Links_Opening_Videos/48 | "
        "Issues ⁉️ - https://t.me/+Quk1FdZ07QpmZDFl"
    )

    await batching_msg.edit_text(
        f"<b>Your batch_plus Direct Links:</b>\n\n{final_text}"
    )
