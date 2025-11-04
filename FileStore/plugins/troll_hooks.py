import random
import logging
from database.database import db

# enable logs
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# toggle this from admin cmd if needed
DEBUG_TROLL = True  


async def troll_before_start(client, message):
    """
    Decide if this user should be trolled and how.
    Returns a context dict consumed by start.py
    """
    user_id = message.from_user.id
    ctx = {"troll_mode": False}

    # check if troll user
    troll = await db.troll_data.find_one({"_id": user_id})
    if not troll:
        return ctx

    percent = troll.get("percentage", 100)

    # probability only
    chance = random.randint(1, 100)
    if chance > percent:
        return ctx  # not trolled this time

    # user is trolled
    ctx["troll_mode"] = True

    # pick a behavior
    behaviors = ["please_wait_ignore", "delay"]
    behavior = random.choice(behaviors)
    ctx["behavior"] = behavior

    if behavior == "please_wait_ignore":
        ctx["ignore"] = True
    elif behavior == "delay":
        ctx["delay_between_files"] = random.randint(60, 90)
        ctx["delay_skip_first"] = True

    if DEBUG_TROLL:
        logger.info(f"[TROLL-DEBUG] user {user_id}: behavior={behavior}, ctx={ctx}")

    return ctx
