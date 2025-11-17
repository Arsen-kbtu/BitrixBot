import requests
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class Bitrix24API:
    """Class for interacting with Bitrix24 API"""
    
    def __init__(self, webhook_url: str, timezone: str = '+03:00'):
        """
        Initialize Bitrix24 API client
        
        Args:
            webhook_url: Bitrix24 webhook URL
            timezone: Timezone offset (e.g., +03:00, +06:00)
        """
        self.webhook_url = webhook_url.rstrip('/')
        self.timezone = timezone
        
    def _make_request(self, method: str, params: dict = None) -> dict:
        """
        Make API request to Bitrix24
        
        Args:
            method: API method name
            params: Request parameters
            
        Returns:
            API response data
        """
        url = f"{self.webhook_url}/{method}"
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'result' in data:
                return data['result']
            elif 'error' in data:
                logger.error(f"Bitrix24 API error: {data.get('error')} - {data.get('error_description')}")
                return {}
            else:
                logger.error(f"Unexpected API response: {data}")
                return {}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making request to Bitrix24: {e}")
            try:
                error_data = response.json()
                logger.error(f"Response data: {error_data}")
            except Exception:
                pass
            return {}
    
    def get_expired_leads(self, hours: int = 2) -> list:
        """
        Get leads with status 'NEW' created more than specified hours ago
        
        Args:
            hours: Number of hours to consider lead as expired
            
        Returns:
            List of expired leads
        """
        # Calculate the time threshold with timezone
        threshold_time = datetime.now() - timedelta(hours=hours)
        threshold_str = threshold_time.strftime(f'%Y-%m-%dT%H:%M:%S{self.timezone}')
        
        # Bitrix24 API parameters for filtering leads
        # Using correct filter prefix: <= (less than or equal) for date
        params = {
            'filter[STATUS_ID]': 'NEW',
            'filter[<=DATE_CREATE]': threshold_str,
            'select[0]': 'ID',
            'select[1]': 'TITLE',
            'select[2]': 'NAME',
            'select[3]': 'LAST_NAME',
            'select[4]': 'PHONE',
            'select[5]': 'DATE_CREATE',
            'select[6]': 'STATUS_ID'
        }
        
        logger.info(f"Fetching leads created before or at {threshold_str}")
        leads = self._make_request('crm.lead.list', params)
        
        if isinstance(leads, list):
            logger.info(f"Found {len(leads)} expired leads")
            
            # Log leads to console
            for lead in leads:
                phone = self._extract_phone(lead.get('PHONE'))
                logger.info(
                    f"Lead ID: {lead.get('ID')}, "
                    f"Name: {lead.get('NAME', '')} {lead.get('LAST_NAME', '')}, "
                    f"Phone: {phone}"
                )
            
            return leads
        
        return []
    
    def _extract_phone(self, phone_data) -> str:
        """
        Extract phone number from Bitrix24 phone data structure
        
        Args:
            phone_data: Phone data from Bitrix24 API
            
        Returns:
            Phone number as string
        """
        if isinstance(phone_data, list) and len(phone_data) > 0:
            return phone_data[0].get('VALUE', 'N/A')
        return 'N/A'
    
    def add_lead_comment(self, lead_id: str, comment: str) -> bool:
        """
        Add comment to lead in Bitrix24
        
        Args:
            lead_id: Lead ID
            comment: Comment text
            
        Returns:
            True if successful, False otherwise
        """
        params = {
            'fields[ENTITY_ID]': lead_id,
            'fields[ENTITY_TYPE]': 'lead',
            'fields[COMMENT]': comment
        }
        
        result = self._make_request('crm.timeline.comment.add', params)
        
        if result:
            logger.info(f"Comment added to lead {lead_id}: {comment}")
            return True
        
        logger.error(f"Failed to add comment to lead {lead_id}")
        return False
    
    def create_task(self, title: str, description: str, deadline_hours: int = 2, responsible_id: int = 1) -> bool:
        """
        Create task in Bitrix24
        
        Args:
            title: Task title
            description: Task description
            deadline_hours: Deadline in hours from now
            responsible_id: ID of responsible user (default: 1 - admin)
            
        Returns:
            True if successful, False otherwise
        """
        deadline = datetime.now() + timedelta(hours=deadline_hours)
        # Add timezone offset from config
        deadline_str = deadline.strftime(f'%Y-%m-%dT%H:%M:%S{self.timezone}')
        logger.info(f"Creating task: {title} with deadline at {deadline_str}")
        
        params = {
            'fields[TITLE]': title,
            'fields[DESCRIPTION]': description,
            'fields[DEADLINE]': deadline_str,
            'fields[RESPONSIBLE_ID]': responsible_id
        }
        
        result = self._make_request('tasks.task.add', params)
        
        if result:
            task_id = result.get('task', {}).get('id', 'unknown')
            logger.info(f"Task created: {task_id} - {title}")
            return True
        
        logger.error(f"Failed to create task: {title}")
        return False
    
    def update_lead_status(self, lead_id: str, status: str) -> bool:
        """
        Update lead status in Bitrix24
        
        Args:
            lead_id: Lead ID
            status: New status
            
        Returns:
            True if successful, False otherwise
        """
        params = {
            'id': lead_id,
            'fields[STATUS_ID]': status
        }
        
        result = self._make_request('crm.lead.update', params)
        
        if result:
            logger.info(f"Lead {lead_id} status updated to {status}")
            return True
        
        logger.error(f"Failed to update lead {lead_id} status")
        return False
