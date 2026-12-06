from pyrogram import Client, filters
from pyrogram.types import Message
from handlers.admin import owner_filter
from core.broadcast import broadcast_to_allowed_groups


def register_message_handlers(bot: Client):
    @bot.on_message(filters.command("broadcast") & owner_filter)
    async def broadcast_cmd(_, message: Message):
        if not message.reply_to_message:
            return await message.reply_text(
                "⚠️ किसी मैसेज (Text, Photo, Video, Document) को **Reply** करके `/broadcast` लिखें।"
            )

        status = await message.reply_text(
            "📢 सभी सक्रिय IDs से अनुमति प्राप्त ग्रुप्स में ब्रॉडकास्ट शुरू हो रहा है..."
        )
        result = await broadcast_to_allowed_groups(message.reply_to_message)

        if "error" in result:
            return await status.edit_text(f"❌ {result['error']}")

        report = (
            "✅ **Broadcast पूरा हुआ!**

"
            f"• **सक्रिय IDs:** `{result['accounts_count']}`
"
            f"• **अनुमति प्राप्त ग्रुप्स:** `{result['groups_count']}`
"
            f"• **कुल सफल मैसेज:** `{result['total_sent']}`
"
            f"• **विफल:** `{result['total_failed']}`

"
            f"**अकाउंट रिपोर्ट:**
{result['details']}"
        )
        await status.edit_text(report)
