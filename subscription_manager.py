from abc import ABC, abstractmethod
import logging
from typing import Dict, Any
import requests
from retrying import retry
from datetime import datetime, timedelta

# Constants
MAX_RETRIES = 3
RETRY_DELAY = 60  # seconds

class APIHandlerError(Exception):
    pass

class Handler(ABC):
    """Abstract base class for SaaS platform handlers."""
    
    @abstractmethod
    def sign_up(self, data: Dict[str, str]) -> str:
        pass
    
    @abstractmethod
    def renew Subscription(self, subscription_id: str) -> None:
        pass
    
    @abstractmethod
    def cancel Subscription(self, subscription_id: str) -> None:
        pass
    
    @abstractmethod
    def check_status(self, subscription_id: str) -> bool:
        pass

class SaaSHandler(Handler):
    """Concrete implementation for a specific SaaS platform handler."""
    
    def __init__(self, api_key: str, endpoint: str):
        self.api_key = api_key
        self.endpoint = endpoint
        
    @retry(stop_max_attempt_number=MAX_RETRIES, wait_fixed=RETRY_DELAY)
    def _make_request(self, method: str, path: str, **kwargs) -> requests.Response:
        """Common method for making API requests with retry logic."""
        try:
            response = getattr(requests, method)(self.endpoint + path, headers={'Authorization': f'Bearer {self.api_key}'}, **kwargs)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            raise APIHandlerError(f"API request failed: {str(e)}")
    
    @retry(stop_max_attempt_number=MAX_RETRIES, wait_fixed=RETRY_DELAY)
    def sign_up(self, data: Dict[str, str]) -> str:
        """Handle subscription sign-up for the SaaS platform."""
        try:
            response = self._make_request('post', '/subscriptions', json=data)
            return response.json()['subscription_id']
        except APIHandlerError as e:
            raise RuntimeError(f"Failed to sign up: {str(e)}")
    
    @retry(stop_max_attempt_number=MAX_RETRIES, wait_fixed=RETRY_DELAY)
    def renew Subscription(self, subscription_id: str) -> None:
        """Handle subscription renewal."""
        self._make_request('post', f'/subscriptions/{subscription_id}/renew')
    
    @retry(stop_max_attempt_number=MAX_RETRIES, wait_fixed=RETRY_DELAY)
    def cancel Subscription(self, subscription_id: str) -> None:
        """Handle subscription cancellation."""
        self._make_request('delete', f'/subscriptions/{subscription_id}')
    
    @retry(stop_max_attempt_number=MAX_RETRIES, wait_fixed=RETRY_DELAY)
    def check_status(self, subscription_id: str) -> bool:
        """Check if the subscription is still active."""
        response = self._make_request('get', f'/subscriptions/{subscription_id}')
        return response.json()['status'] == 'active'

class SubscriptionManager:
    """Manages multiple SaaS platform handlers and coordinates subscription operations."""
    
    def __init__(self, handlers: Dict[str, Handler]):
        self.handlers = handlers
        self.logger = logging.getLogger(__name__)
        
    @retry(stop_max_attempt_number=MAX_RETRIES, wait_fixed=RETRY_DELAY)
    def _handle_subscription(self, handler: Handler, action: str, data: Dict[str, Any]) -> None:
        """Internal method to handle subscription operations with retry logic."""
        try:
            if action == 'sign_up':
                subscription_id = handler.sign_up(data)
                self.logger.info(f"Successfully signed up subscription {subscription_id}")
            elif action in ['renew', 'cancel']:
                getattr(handler, action)(data['subscription_id'])
                self.logger.info(f"Successfully {action}d subscription {data['subscription_id']}")
            else:
                raise ValueError("Invalid action")
        except Exception as e:
            self.logger.error(f"Failed to {action} subscription: {str(e)}")
            raise
    
    def schedule_renewal(self, handler_name: str, subscription_id: str) -> None:
        """Schedule a renewal for a specific subscription."""
        handler = self.handlers.get(handler_name)
        if not handler:
            raise ValueError(f"Handler {handler_name} not found")
            
        self._handle_subscription(handler, 'renew', {'subscription_id': subscription_id})
    
    def cancel Subscription(self, handler_name: str, subscription_id: str) -> None:
        """Cancel a specific subscription."""
        handler = self.handlers.get(handler_name)
        if not handler:
            raise ValueError(f"Handler {handler_name} not found")
            
        self._handle_subscription(handler, 'cancel', {'subscription_id': subscription_id})
    
    def sign_up(self, handler_name: str, data: Dict[str, str]) -> None:
        """Sign up for a new subscription."""
        handler = self.handlers.get(handler_name)
        if not handler:
            raise ValueError(f"Handler {handler_name} not found")
            
        self._handle_subscription(handler, 'sign_up', data)

# Example usage
if __name__ == '__main__':
    import logging
    
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    
    # Initialize handlers
    handlers = {
        'platform1': SaaSHandler('api_key_1', 'https://api.platform1.com'),
        'platform2': SaaSHandler('api_key_2', 'https://api.platform2.com')
    }
    
    manager = SubscriptionManager(handlers)
    
    # Example sign-up
    try:
        manager.sign_up('platform1', {'name': 'test', 'email': 'test@example.com'})
    except Exception as e:
        logger.error(f"Sign up failed: {str(e)}")
    
    # Example renewal
    try:
        manager.schedule_renewal('platform1', 'sub_id_1')
    except Exception as e:
        logger.error(f"Renewal failed: {str(e)}")