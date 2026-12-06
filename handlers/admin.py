from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
import config
from core.accounts import db
from core.sessions import session_manager

# In-memory state for interactive session input
WAITING_FOR_SESSION = set()


def is_owner(_, __, message: Message) -> bool:
    user = message.from_user
    return bool(user and user.id == config.OWNER_ID)


owner_filter = filters.create(is_owner)


def get_admin_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("➕ Add String Session", callback_data="panel_add_session"),
                InlineKeyboardButton("👥 Active IDs", callback_data="panel_list_ids"),
            ],
            [
                InlineKeyboardButton("✅ Allowed Groups", callback_data="panel_list_groups"),
                InlineKeyboardButton("🎙 Voice Chat Help", callback_data="panel_vc_help"),
            ],
            [
                InlineKeyboardButton("📢 Broadcast Guide", callback_data="panel_broadcast_help"),
                InlineKeyboardButton("🔄 Refresh Status", callback_data="panel_refresh"),
            ],
        ]
    )


async def send_panel(target):
    active_count = len(session_manager.clients)
    groups = await db.get_allowed_groups()
    text = (
        "🎛 **LeoMultiIDManager — Admin Control Panel**

"
        f"• **Active Telegram IDs:** `{active_count}`
"
        f"• **Allowed Broadcast Groups:** `{len(groups)}`
"
        f"• **Broadcast Delay:** `{config.BROADCAST_DELAY}s`

"
        "नीचे दिए गए बटन से सभी अकाउंट्स, ग्रुप और वॉयस चैट कंट्रोल करें:"
    )
    if isinstance(target, Message):
        await target.reply_text(text, reply_markup=get_admin_keyboard())
    elif isinstance(target, CallbackQuery):
        await target.message.edit_text(text, reply_markup=get_admin_keyboard())


def register_admin_handlers(bot: Client):
    @bot.on_message(filters.command(["start", "panel"]) & owner_filter)
    async def panel_cmd(_, message: Message):
        WAITING_FOR_SESSION.discard(message.from_user.id)
        await send_panel(message)

    @bot.on_message(filters.command("addsession") & owner_filter)
    async def add_session_cmd(_, message: Message):
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            WAITING_FOR_SESSION.add(message.from_user.id)
            return await message.reply_text(
                "🔑 कृपया अपना **Pyrogram String Session** भेजें।
"
                "(रद्द करने के लिए `/panel` लिखें)"
            )

        session_str = parts[1].strip()
        status_msg = await message.reply_text("⏳ String Session लॉगिन हो रहा है...")
        ok, info = await session_manager.start_session(session_str)
        if ok:
            await status_msg.edit_text(f"✅ नया अकाउंट जुड़ गया: {info}")
        else:
            await status_msg.edit_text(f"❌ लॉगिन विफल: `{info}`")

    @bot.on_message(filters.text & filters.private & owner_filter, group=1)
    async def catch_session_input(_, message: Message):
        uid = message.from_user.id
        if uid not in WAITING_FOR_SESSION or message.text.startswith("/"):
            return
        WAITING_FOR_SESSION.discard(uid)
        session_str = message.text.strip()
        status_msg = await message.reply_text("⏳ String Session जाँचा जा रहा है...")
        ok, info = await session_manager.start_session(session_str)
        if ok:
            await status_msg.edit_text(f"✅ अकाउंट सफलतापूर्वक जुड़ गया: {info}")
        else:
            await status_msg.edit_text(f"❌ अमान्य String Session:
`{info}`")

    @bot.on_message(filters.command("delsession") & owner_filter)
    async def del_session_cmd(_, message: Message):
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2 or not parts[1].strip().isdigit():
            return await message.reply_text("⚠️ उपयोग: `/delsession <user_id>`")
        target_id = int(parts[1].strip())
        await session_manager.stop_session(target_id)
        removed = await db.remove_session(target_id)
        if removed:
            await message.reply_text(f"🗑 ID `{target_id}` को हटा दिया गया है।")
        else:
            await message.reply_text("❌ यह ID डेटाबेस में नहीं मिली।")

    @bot.on_message(filters.command("allow") & owner_filter)
    async def allow_group_cmd(_, message: Message):
        parts = message.text.split(maxsplit=2)
        if len(parts) >= 2:
            try:
                chat_id = int(parts[1])
                title = parts[2] if len(parts) > 2 else f"Group {chat_id}"
            except ValueError:
                return await message.reply_text("⚠️ सही Chat ID दें (जैसे `-1001234567890`)।")
        elif message.chat.type != "private":
            chat_id = message.chat.id
            title = message.chat.title or str(chat_id)
        else:
            return await message.reply_text("⚠️ उपयोग: `/allow -1001234567890 Group Name` या ग्रुप में जाकर `/allow` लिखें।")

        await db.allow_group(chat_id, title)
        await message.reply_text(f"✅ ग्रुप को ब्रॉडकास्ट की अनुमति मिल गई:
**{title}** (`{chat_id}`)")

    @bot.on_message(filters.command("disallow") & owner_filter)
    async def disallow_group_cmd(_, message: Message):
        parts = message.text.split(maxsplit=1)
        if len(parts) >= 2:
            try:
                chat_id = int(parts[1])
            except ValueError:
                return await message.reply_text("⚠️ सही Chat ID दें।")
        elif message.chat.type != "private":
            chat_id = message.chat.id
        else:
            return await message.reply_text("⚠️ उपयोग: `/disallow -1001234567890`")

        removed = await db.disallow_group(chat_id)
        if removed:
            await message.reply_text(f"🚫 ग्रुप `{chat_id}` की अनुमति हटा दी गई।")
        else:
            await message.reply_text("❌ यह ग्रुप Allowed List में नहीं था।")

    @bot.on_message(filters.command("joinvc") & owner_filter)
    async def join_vc_cmd(_, message: Message):
        parts = message.text.split(maxsplit=2)
        if len(parts) < 2:
            return await message.reply_text("⚠️ उपयोग: `/joinvc <chat_id> [optional_stream_url]`")
        try:
            chat_id = int(parts[1])
        except ValueError:
            return await message.reply_text("⚠️ अमान्य Chat ID।")

        stream_url = parts[2] if len(parts) > 2 else None
        wait = await message.reply_text("🎙 सभी सक्रिय IDs को Voice Chat से जोड़ा जा रहा है...")
        res = await session_manager.join_vc_all(chat_id, stream_url)
        lines = [f"• `{uid}`: {status}" for uid, status in res.items()] or ["कोई सक्रिय ID नहीं है।"]
        await wait.edit_text("**Voice Chat Join रिपोर्ट:**

" + "
".join(lines))

    @bot.on_message(filters.command("leavevc") & owner_filter)
    async def leave_vc_cmd(_, message: Message):
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            return await message.reply_text("⚠️ उपयोग: `/leavevc <chat_id>`")
        try:
            chat_id = int(parts[1])
        except ValueError:
            return await message.reply_text("⚠️ अमान्य Chat ID।")

        res = await session_manager.leave_vc_all(chat_id)
        lines = [f"• `{uid}`: {status}" for uid, status in res.items()] or ["कोई सक्रिय ID नहीं है।"]
        await message.reply_text("**Voice Chat Leave रिपोर्ट:**

" + "
".join(lines))

    @bot.on_callback_query(owner_filter)
    async def panel_callbacks(_, query: CallbackQuery):
        data = query.data
        back_btn = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Panel", callback_data="panel_refresh")]])

        if data == "panel_refresh":
            WAITING_FOR_SESSION.discard(query.from_user.id)
            await send_panel(query)

        elif data == "panel_add_session":
            WAITING_FOR_SESSION.add(query.from_user.id)
            await query.message.edit_text(
                "🔑 **नया String Session जोड़ें**

"
                "अपना Pyrogram String Session सीधे यहाँ पेस्ट करें और भेजें।",
                reply_markup=back_btn,
            )

        elif data == "panel_list_ids":
            if not session_manager.meta:
                txt = "⚠️ अभी कोई भी Telegram ID लॉगिन नहीं है।"
            else:
                rows = [
                    f"• **{m['name']}** (@{m['username'] or 'N/A'}) — `{uid}`"
                    for uid, m in session_manager.meta.items()
                ]
                txt = (
                    "👥 **सक्रिय Telegram IDs:**

"
                    + "
".join(rows)
                    + "

हटाने के लिए: `/delsession <user_id>`"
                )
            await query.message.edit_text(txt, reply_markup=back_btn)

        elif data == "panel_list_groups":
            groups = await db.get_allowed_groups()
            if not groups:
                txt = "⚠️ कोई भी Allowed Group नहीं जोड़ा गया है।
जोड़ने के लिए: `/allow -100xxxx GroupName`"
            else:
                rows = [f"• **{g['title']}** (`{g['chat_id']}`)" for g in groups]
                txt = (
                    "✅ **अनुमति प्राप्त ग्रुप्स (Allowed Groups):**

"
                    + "
".join(rows)
                    + "

हटाने के लिए: `/disallow <chat_id>`"
                )
            await query.message.edit_text(txt, reply_markup=back_btn)

        elif data == "panel_vc_help":
            await query.message.edit_text(
                "🎙 **Voice Chat Support कमांड्स:**

"
                "• `/joinvc <chat_id>` — सभी सक्रिय IDs को ग्रुप के Voice Chat में जोड़ें।
"
                "• `/leavevc <chat_id>` — सभी IDs को Voice Chat से बाहर निकालें।",
                reply_markup=back_btn,
            )

        elif data == "panel_broadcast_help":
            await query.message.edit_text(
                "📢 **Group Message Broadcast गाइड:**

"
                "1. पहले `/allow <chat_id>` से ग्रुप्स को अनुमति दें।
"
                "2. किसी भी टेक्स्ट, फोटो या वीडियो मैसेज को Reply करके `/broadcast` लिखें।
"
                "3. सभी सक्रिय IDs केवल अनुमति प्राप्त ग्रुप्स में वह मैसेज भेज देंगी।",
                reply_markup=back_btn,
            )
