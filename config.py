import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration class for bot settings"""
    
    # Telegram settings
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    TELEGRAM_MANAGER_ID = os.getenv('TELEGRAM_MANAGER_ID')
    
    # Bitrix24 settings
    BITRIX24_WEBHOOK_URL = os.getenv('BITRIX24_WEBHOOK_URL')
    BITRIX24_USER_ID = int(os.getenv('BITRIX24_USER_ID', 1))  # Default: 1 (admin)
    BITRIX24_TIMEZONE = os.getenv('BITRIX24_TIMEZONE', '+03:00')  # Default: +03:00 (MSK)
    
    # Bot settings
    CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', 600))  # Default: 10 minutes
    
    @staticmethod
    def validate():
        """Validate that all required config variables are set"""
        required_vars = [
            ('TELEGRAM_BOT_TOKEN', Config.TELEGRAM_BOT_TOKEN),
            ('TELEGRAM_MANAGER_ID', Config.TELEGRAM_MANAGER_ID),
            ('BITRIX24_WEBHOOK_URL', Config.BITRIX24_WEBHOOK_URL),
        ]
        
        missing_vars = [var_name for var_name, var_value in required_vars if not var_value]
        
        if missing_vars:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_vars)}\n"
                f"Please check your .env file"
            )
        
        return True


# Validate config on import
Config.validate()
