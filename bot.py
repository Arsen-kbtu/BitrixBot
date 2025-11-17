import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage

from config import Config
from bitrix24_api import Bitrix24API

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
bot = Bot(token=Config.TELEGRAM_BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Initialize Bitrix24 API
bitrix = Bitrix24API(Config.BITRIX24_WEBHOOK_URL, Config.BITRIX24_TIMEZONE)


def create_lead_keyboard(lead_id: str) -> InlineKeyboardMarkup:
    """
    Create inline keyboard with action buttons for a lead
    
    Args:
        lead_id: Lead ID
        
    Returns:
        InlineKeyboardMarkup with action buttons
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Called", callback_data=f"called_{lead_id}"),
            InlineKeyboardButton(text="💬 Wrote", callback_data=f"wrote_{lead_id}")
        ],
        [
            InlineKeyboardButton(text="⏳ Postpone 2h", callback_data=f"postpone_{lead_id}")
        ]
    ])
    return keyboard


def format_lead_message(lead: dict) -> str:
    """
    Format lead information as a message
    
    Args:
        lead: Lead data from Bitrix24
        
    Returns:
        Formatted message string
    """
    lead_id = lead.get('ID', 'N/A')
    name = f"{lead.get('NAME', '')} {lead.get('LAST_NAME', '')}".strip() or 'No name'
    title = lead.get('TITLE', 'No title')
    
    # Extract phone
    phone_data = lead.get('PHONE')
    if isinstance(phone_data, list) and len(phone_data) > 0:
        phone = phone_data[0].get('VALUE', 'N/A')
    else:
        phone = 'N/A'
    
    date_create = lead.get('DATE_CREATE', 'N/A')
    
    message = (
        f"🔔 <b>Expired Lead</b>\n\n"
        f"<b>ID:</b> {lead_id}\n"
        f"<b>Title:</b> {title}\n"
        f"<b>Name:</b> {name}\n"
        f"<b>Phone:</b> {phone}\n"
        f"<b>Created:</b> {date_create}\n\n"
        f"Choose action:"
    )
    
    return message


@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Handle /start command"""
    await message.answer(
        "👋 <b>Bitrix24 Lead Manager Bot</b>\n\n"
        "I will notify you about expired leads (NEW status, >2 hours old).\n\n"
        "Commands:\n"
        "/start - Show this message\n"
        "/check - Check for expired leads now\n"
        "/help - Show help",
        parse_mode="HTML"
    )


@dp.message(Command("help"))
async def cmd_help(message: Message):
    """Handle /help command"""
    await message.answer(
        "ℹ️ <b>Help</b>\n\n"
        "This bot checks for expired leads in Bitrix24 and sends notifications.\n\n"
        "<b>Expired lead criteria:</b>\n"
        "- Status: NEW\n"
        "- Created: >2 hours ago\n\n"
        "<b>Available actions:</b>\n"
        "✅ Called - Add 'Manager called' comment\n"
        "💬 Wrote - Add 'Manager wrote' comment\n"
        "⏳ Postpone 2h - Create task with 2h deadline\n\n"
        "<b>Commands:</b>\n"
        "/check - Check for expired leads now",
        parse_mode="HTML"
    )


@dp.message(Command("check"))
async def cmd_check(message: Message):
    """Handle /check command - manually check for expired leads"""
    # Only allow manager to use this command
    if str(message.from_user.id) != str(Config.TELEGRAM_MANAGER_ID):
        await message.answer("⛔ You are not authorized to use this bot.")
        return
    
    await message.answer("🔍 Checking for expired leads...")
    await check_and_notify_leads()


@dp.callback_query(F.data.startswith("called_"))
async def handle_called(callback: CallbackQuery):
    """Handle 'Called' button press"""
    lead_id = callback.data.split("_")[1]
    
    # Add comment to lead
    success = bitrix.add_lead_comment(lead_id, "Manager called")
    
    if success:
        await callback.message.edit_text(
            f"{callback.message.text}\n\n✅ <b>Action completed:</b> Called",
            parse_mode="HTML"
        )
        await callback.answer("✅ Comment added: Manager called")
    else:
        await callback.answer("❌ Failed to add comment", show_alert=True)


@dp.callback_query(F.data.startswith("wrote_"))
async def handle_wrote(callback: CallbackQuery):
    """Handle 'Wrote' button press"""
    lead_id = callback.data.split("_")[1]
    
    # Add comment to lead
    success = bitrix.add_lead_comment(lead_id, "Manager wrote")
    
    if success:
        await callback.message.edit_text(
            f"{callback.message.text}\n\n✅ <b>Action completed:</b> Wrote",
            parse_mode="HTML"
        )
        await callback.answer("✅ Comment added: Manager wrote")
    else:
        await callback.answer("❌ Failed to add comment", show_alert=True)


@dp.callback_query(F.data.startswith("postpone_"))
async def handle_postpone(callback: CallbackQuery):
    """Handle 'Postpone 2h' button press"""
    lead_id = callback.data.split("_")[1]
    
    # Create task in Bitrix24
    title = f"Follow up on lead #{lead_id}"
    description = f"Follow up on lead #{lead_id}. Created from Telegram bot."
    
    success = bitrix.create_task(title, description, deadline_hours=2, responsible_id=Config.BITRIX24_USER_ID)
    
    if success:
        await callback.message.edit_text(
            f"{callback.message.text}\n\n✅ <b>Action completed:</b> Task created (2h deadline)",
            parse_mode="HTML"
        )
        await callback.answer("✅ Task created with 2h deadline")
    else:
        await callback.answer("❌ Failed to create task", show_alert=True)


async def check_and_notify_leads():
    """Check for expired leads and send notifications to manager"""
    logger.info("Checking for expired leads...")
    
    # Get expired leads from Bitrix24
    leads = bitrix.get_expired_leads(hours=2)
    
    if not leads:
        logger.info("No expired leads found")
        return
    
    # Send notification for each lead
    for lead in leads:
        message_text = format_lead_message(lead)
        keyboard = create_lead_keyboard(lead.get('ID'))
        
        try:
            await bot.send_message(
                chat_id=Config.TELEGRAM_MANAGER_ID,
                text=message_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            logger.info(f"Notification sent for lead {lead.get('ID')}")
            
            # Small delay to avoid rate limiting
            await asyncio.sleep(0.5)
            
        except Exception as e:
            logger.error(f"Error sending notification for lead {lead.get('ID')}: {e}")


async def periodic_check():
    """Periodically check for expired leads"""
    while True:
        try:
            await check_and_notify_leads()
        except Exception as e:
            logger.error(f"Error in periodic check: {e}")
        
        # Wait for next check
        logger.info(f"Next check in {Config.CHECK_INTERVAL} seconds")
        await asyncio.sleep(Config.CHECK_INTERVAL)


async def main():
    """Main function to run the bot"""
    logger.info("Starting bot...")
    
    # Start periodic check task
    asyncio.create_task(periodic_check())
    
    # Start polling
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot error: {e}")
