# Bitrix24 Lead Manager Bot 🤖

A Telegram bot that integrates with Bitrix24 CRM to help managers track and respond to expired leads.

## 📋 Features

- **Automatic Lead Monitoring**: Checks for leads with "NEW" status created more than 2 hours ago
- **Telegram Notifications**: Sends notifications to the manager with lead details (ID, name, phone, creation date)
- **Quick Actions**: Inline buttons for fast lead processing:
  - ✅ **Called** - Adds "Manager called" comment to lead
  - 💬 **Wrote** - Adds "Manager wrote" comment to lead
  - ⏳ **Postpone 2h** - Creates a follow-up task in Bitrix24 with 2-hour deadline
- **Periodic Checks**: Automatically checks for expired leads every 10 minutes (configurable)
- **Manual Check**: Use `/check` command to check for leads on demand

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Bitrix24 account with API access (webhook)
- Telegram Bot Token (from @BotFather)

### Installation

1. **Clone or download the project**

```powershell
cd "c:\Users\zhexa\OneDrive\Рабочий стол\code\testing"
```

2. **Create virtual environment with Python 3.11**

```powershell
py -3.11 -m venv venv
.\venv\Scripts\activate
```

3. **Install dependencies**

```powershell
pip install -r requirements.txt
```

4. **Configure environment variables**

Copy `.env.example` to `.env`:

```powershell
Copy-Item .env.example .env
```

Edit `.env` file with your credentials:

```env
# Get token from @BotFather in Telegram
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# Your Telegram user ID (get from @userinfobot)
TELEGRAM_MANAGER_ID=123456789

# Your Bitrix24 webhook URL
BITRIX24_WEBHOOK_URL=https://your-domain.bitrix24.com/rest/1/your_webhook_code/

# Check interval in seconds (optional, default: 600 = 10 minutes)
CHECK_INTERVAL=600
```

### Getting Required Credentials

#### 1. Telegram Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` command
3. Follow instructions to create your bot
4. Copy the token provided

#### 2. Telegram Manager ID

1. Open Telegram and search for [@userinfobot](https://t.me/userinfobot)
2. Start the bot and it will send you your user ID
3. Copy your ID

#### 3. Bitrix24 Webhook

1. Log in to your Bitrix24 account
2. Go to **Settings** → **Developer resources** → **Other** → **Inbound webhook**
3. Create a new webhook or use existing one
4. Set required permissions:
   - **CRM** (crm) - for lead management
   - **Tasks** (task) - for creating tasks
5. Copy the webhook URL

## 🎯 Usage

### Start the bot

```powershell
python bot.py
```

### Bot Commands

- `/start` - Show welcome message and bot information
- `/help` - Display help and available actions
- `/check` - Manually check for expired leads (only for authorized manager)

### How It Works

1. **Automatic Monitoring**: 
   - Bot checks Bitrix24 every 10 minutes (or custom interval)
   - Finds leads with status "NEW" created more than 2 hours ago

2. **Notification**: 
   - Sends a message to the manager with lead details
   - Each lead has 3 action buttons

3. **Action Processing**:
   - **✅ Called**: Adds comment "Manager called" to the lead in Bitrix24
   - **💬 Wrote**: Adds comment "Manager wrote" to the lead in Bitrix24
   - **⏳ Postpone 2h**: Creates a task in Bitrix24 with 2-hour deadline for follow-up

## 📁 Project Structure

```
testing/
├── bot.py                 # Main bot application with handlers
├── bitrix24_api.py        # Bitrix24 API integration module
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example           # Example environment variables
├── .env                   # Your environment variables (create this)
├── .gitignore            # Git ignore file
└── README.md             # This file
```

## 🔧 Configuration

Edit `.env` file to customize:

- `TELEGRAM_BOT_TOKEN` - Your Telegram bot token
- `TELEGRAM_MANAGER_ID` - Manager's Telegram user ID
- `BITRIX24_WEBHOOK_URL` - Bitrix24 webhook URL
- `CHECK_INTERVAL` - How often to check for leads (in seconds, default: 600)

## 📝 Example Workflow

1. Manager starts the bot and receives periodic notifications about expired leads
2. Bot shows: "Lead ID: 123, Name: John Doe, Phone: +1234567890"
3. Manager clicks "✅ Called" button
4. Bot adds comment "Manager called" to lead #123 in Bitrix24
5. Message updates to show action was completed

## 🛠️ Technical Details

### Technologies Used

- **aiogram 3.3.0** - Modern Telegram Bot framework
- **requests** - HTTP library for Bitrix24 API calls
- **python-dotenv** - Environment variable management
- **aiohttp** - Async HTTP client

### API Methods Used

**Bitrix24:**
- `crm.lead.list` - Get list of leads with filters
- `crm.timeline.comment.add` - Add comments to leads
- `tasks.task.add` - Create tasks
- `crm.lead.update` - Update lead status (if needed)

**Telegram:**
- Inline keyboards for action buttons
- Callback queries for button handling
- HTML message formatting

## 🐛 Troubleshooting

### Bot doesn't start

- Check that all environment variables are set correctly in `.env`
- Verify Python version (3.8+)
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### Not receiving notifications

- Verify `TELEGRAM_MANAGER_ID` is correct (use @userinfobot)
- Check that you've started a conversation with your bot (send `/start`)
- Review bot logs for errors

### Bitrix24 actions fail

- Verify webhook URL is correct and includes trailing slash
- Check webhook permissions include CRM and Tasks
- Test webhook in Bitrix24 settings

### Invalid phone or missing data

- Some leads may not have phone numbers - they will show as "N/A"
- Check Bitrix24 lead fields configuration

## 📊 Logging

The bot logs all activities to console:
- Lead checks and results
- API requests to Bitrix24
- Button actions and their results
- Errors and warnings

## 🔒 Security Notes

- Never commit `.env` file to version control
- Keep your bot token and webhook URL private
- Use environment variables for all sensitive data
- The `.gitignore` file excludes `.env` automatically

## 📞 Support

For issues or questions, contact: [@webrocketpm](https://t.me/webrocketpm)

## 📄 License

This project is created as a test task and is free to use and modify.

---

**Note**: This bot is designed for a single manager. For multi-user scenarios, additional authorization logic would be needed.
