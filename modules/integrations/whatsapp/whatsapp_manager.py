"""
MONO WhatsApp Integration
Send messages, receive notifications, manage contacts via WhatsApp Cloud API.
Also supports WhatsApp Web automation as fallback.
"""

import os
import json
import requests
import time
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime


class WhatsAppManager:
    """
    WhatsApp controller for MONO.

    Two modes:
    1. Cloud API (Official) - Requires Meta Business verification
    2. Web Automation (Unofficial) - Uses WhatsApp Web via browser
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent.parent / "config" / "whatsapp_config.json"

        self.config_path = Path(config_path)
        self.config = self._load_config()

        # Cloud API
        self.api_url = "https://graph.facebook.com/v21.0"
        self.access_token = self.config.get('access_token')
        self.phone_number_id = self.config.get('phone_number_id')

        # Web automation fallback
        self.web_driver = None

        print("  WhatsApp manager initialized")

    def _load_config(self) -> Dict:
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {}

    def _save_config(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    # ─── Cloud API Setup ───────────────────────────────────────

    def setup_cloud_api(self, access_token: str, phone_number_id: str) -> str:
        """Configure WhatsApp Cloud API"""
        self.config['access_token'] = access_token
        self.config['phone_number_id'] = phone_number_id
        self.config['mode'] = 'cloud_api'
        self._save_config()

        self.access_token = access_token
        self.phone_number_id = phone_number_id

        # Test connection
        return self._test_connection()

    def _test_connection(self) -> str:
        """Test API connection"""
        try:
            url = f"{self.api_url}/{self.phone_number_id}"
            headers = {"Authorization": f"Bearer {self.access_token}"}

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return f"✅ WhatsApp Cloud API connected! Number: {data.get('display_phone_number', 'Unknown')}"
            else:
                return f"❌ Connection failed: {response.json().get('error', {}).get('message', 'Unknown error')}"

        except Exception as e:
            return f"❌ Connection error: {e}"

    # ─── Send Messages ─────────────────────────────────────────

    def send_message(self, to: str, message: str) -> str:
        """Send a text message"""
        if not self.access_token or not self.phone_number_id:
            return "WhatsApp not configured. Run 'setup whatsapp' first."

        # Format phone number (remove + if present)
        to = to.replace("+", "").replace(" ", "").replace("-", "")

        try:
            url = f"{self.api_url}/{self.phone_number_id}/messages"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            payload = {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": to,
                "type": "text",
                "text": {"body": message}
            }

            response = requests.post(url, headers=headers, json=payload, timeout=10)

            if response.status_code == 200:
                msg_id = response.json().get('messages', [{}])[0].get('id', 'unknown')
                return f"✅ Message sent! ID: {msg_id}"
            else:
                error = response.json().get('error', {}).get('message', 'Unknown error')
                return f"❌ Send failed: {error}"

        except Exception as e:
            return f"❌ Error: {e}"

    def send_image(self, to: str, image_path: str, caption: str = "") -> str:
        """Send an image"""
        if not self.access_token or not self.phone_number_id:
            return "WhatsApp not configured."

        to = to.replace("+", "").replace(" ", "").replace("-", "")

        try:
            # First upload media
            media_id = self._upload_media(image_path)
            if not media_id:
                return "Failed to upload image."

            url = f"{self.api_url}/{self.phone_number_id}/messages"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            payload = {
                "messaging_product": "whatsapp",
                "to": to,
                "type": "image",
                "image": {
                    "id": media_id,
                    "caption": caption
                }
            }

            response = requests.post(url, headers=headers, json=payload, timeout=10)

            if response.status_code == 200:
                return f"✅ Image sent to {to}"
            return f"❌ Failed: {response.json()}"

        except Exception as e:
            return f"❌ Error: {e}"

    def send_document(self, to: str, document_path: str, caption: str = "") -> str:
        """Send a document"""
        if not self.access_token or not self.phone_number_id:
            return "WhatsApp not configured."

        to = to.replace("+", "").replace(" ", "").replace("-", "")

        try:
            media_id = self._upload_media(document_path)
            if not media_id:
                return "Failed to upload document."

            url = f"{self.api_url}/{self.phone_number_id}/messages"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            payload = {
                "messaging_product": "whatsapp",
                "to": to,
                "type": "document",
                "document": {
                    "id": media_id,
                    "caption": caption
                }
            }

            response = requests.post(url, headers=headers, json=payload, timeout=10)

            if response.status_code == 200:
                return f"✅ Document sent to {to}"
            return f"❌ Failed: {response.json()}"

        except Exception as e:
            return f"❌ Error: {e}"

    def send_template(self, to: str, template_name: str, 
                      language: str = "en", 
                      parameters: Optional[List[Dict]] = None) -> str:
        """Send a pre-approved template message"""
        if not self.access_token or not self.phone_number_id:
            return "WhatsApp not configured."

        to = to.replace("+", "").replace(" ", "").replace("-", "")

        try:
            url = f"{self.api_url}/{self.phone_number_id}/messages"
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }

            payload = {
                "messaging_product": "whatsapp",
                "to": to,
                "type": "template",
                "template": {
                    "name": template_name,
                    "language": {"code": language}
                }
            }

            if parameters:
                payload["template"]["components"] = [{
                    "type": "body",
                    "parameters": parameters
                }]

            response = requests.post(url, headers=headers, json=payload, timeout=10)

            if response.status_code == 200:
                return f"✅ Template '{template_name}' sent to {to}"
            return f"❌ Failed: {response.json()}"

        except Exception as e:
            return f"❌ Error: {e}"

    def _upload_media(self, file_path: str) -> Optional[str]:
        """Upload media to WhatsApp servers"""
        try:
            url = f"{self.api_url}/{self.phone_number_id}/media"
            headers = {"Authorization": f"Bearer {self.access_token}"}

            with open(file_path, 'rb') as f:
                files = {'file': (Path(file_path).name, f)}
                data = {'messaging_product': 'whatsapp'}

                response = requests.post(url, headers=headers, files=files, data=data, timeout=30)

            if response.status_code == 200:
                return response.json().get('id')
            return None

        except Exception as e:
            print(f"Media upload error: {e}")
            return None

    # ─── Webhook (Receive Messages) ────────────────────────────

    def setup_webhook(self, webhook_url: str, verify_token: str) -> str:
        """Configure webhook for receiving messages"""
        self.config['webhook_url'] = webhook_url
        self.config['verify_token'] = verify_token
        self._save_config()

        return f"Webhook configured: {webhook_url}\nVerify token: {verify_token}"

    def verify_webhook(self, mode: str, token: str, challenge: str) -> Optional[str]:
        """Verify webhook subscription (for Flask/FastAPI route)"""
        if mode == "subscribe" and token == self.config.get('verify_token'):
            return challenge
        return None

    def process_webhook(self, data: Dict) -> List[Dict]:
        """Process incoming webhook data"""
        messages = []

        try:
            entries = data.get('entry', [])
            for entry in entries:
                changes = entry.get('changes', [])
                for change in changes:
                    value = change.get('value', {})

                    if 'messages' in value:
                        for msg in value['messages']:
                            messages.append({
                                'from': msg.get('from'),
                                'id': msg.get('id'),
                                'type': msg.get('type'),
                                'timestamp': msg.get('timestamp'),
                                'text': msg.get('text', {}).get('body', '') if msg.get('type') == 'text' else None,
                                'profile': value.get('contacts', [{}])[0].get('profile', {}).get('name', 'Unknown')
                            })
        except Exception as e:
            print(f"Webhook processing error: {e}")

        return messages

    # ─── Contact Management ────────────────────────────────────

    def get_contacts(self) -> str:
        """Get saved contacts (from config)"""
        contacts = self.config.get('contacts', {})
        if not contacts:
            return "No contacts saved. Add with: save contact <name> <number>"

        output = ["📇 Saved Contacts:"]
        for name, number in contacts.items():
            output.append(f"  {name}: +{number}")

        return "\n".join(output)

    def save_contact(self, name: str, number: str) -> str:
        """Save a contact"""
        if 'contacts' not in self.config:
            self.config['contacts'] = {}

        self.config['contacts'][name.lower()] = number.replace("+", "").replace(" ", "")
        self._save_config()

        return f"✅ Contact saved: {name} -> +{number}"

    def send_to_contact(self, contact_name: str, message: str) -> str:
        """Send message to a saved contact"""
        contacts = self.config.get('contacts', {})
        number = contacts.get(contact_name.lower())

        if not number:
            return f"Contact '{contact_name}' not found. Saved contacts: {list(contacts.keys())}"

        return self.send_message(number, message)

    # ─── Message History ───────────────────────────────────────

    def get_message_history(self, limit: int = 20) -> str:
        """Get recent message history (stored locally)"""
        history = self.config.get('message_history', [])

        if not history:
            return "No message history yet."

        output = [f"📨 Recent Messages (last {min(limit, len(history))}):\n"]

        for msg in history[-limit:]:
            direction = "📤" if msg.get('direction') == 'outgoing' else "📥"
            time_str = msg.get('timestamp', 'Unknown')
            output.append(f"{direction} [{time_str}] To: {msg.get('to', 'Unknown')}")
            output.append(f"   {msg.get('body', 'No content')[:100]}...\n")

        return "\n".join(output)

    def _log_message(self, to: str, body: str, direction: str = 'outgoing'):
        """Log a message to history"""
        if 'message_history' not in self.config:
            self.config['message_history'] = []

        self.config['message_history'].append({
            'to': to,
            'body': body,
            'direction': direction,
            'timestamp': datetime.now().isoformat()
        })

        # Keep only last 100 messages
        self.config['message_history'] = self.config['message_history'][-100:]
        self._save_config()

    # ─── Web Automation Fallback ───────────────────────────────

    def setup_web_automation(self) -> str:
        """Setup WhatsApp Web automation (fallback)"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys

            chrome_options = Options()
            chrome_options.add_argument("--user-data-dir=./whatsapp_session")
            chrome_options.add_argument("--headless")

            self.web_driver = webdriver.Chrome(options=chrome_options)
            self.web_driver.get("https://web.whatsapp.com")

            return "WhatsApp Web opened. Please scan QR code if first time."

        except ImportError:
            return "Install selenium: pip install selenium webdriver-manager"
        except Exception as e:
            return f"Web automation error: {e}"

    def send_web_message(self, to: str, message: str) -> str:
        """Send message via WhatsApp Web"""
        if not self.web_driver:
            return "Web automation not initialized."

        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys
            import time

            # Search for contact
            search_box = self.web_driver.find_element(By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')
            search_box.clear()
            search_box.send_keys(to)
            time.sleep(2)
            search_box.send_keys(Keys.ENTER)

            # Type message
            msg_box = self.web_driver.find_element(By.XPATH, '//div[@contenteditable="true"][@data-tab="1"]')
            msg_box.send_keys(message)
            msg_box.send_keys(Keys.ENTER)

            return f"✅ Message sent via WhatsApp Web to {to}"

        except Exception as e:
            return f"Web send error: {e}"

    # ─── Quick Actions ─────────────────────────────────────────

    def broadcast(self, message: str, contacts: Optional[List[str]] = None) -> str:
        """Send message to multiple contacts"""
        if contacts is None:
            contacts = list(self.config.get('contacts', {}).values())

        results = []
        for contact in contacts:
            result = self.send_message(contact, message)
            results.append(result)
            time.sleep(1)  # Rate limiting

        success = sum(1 for r in results if "✅" in r)
        return f"Broadcast complete: {success}/{len(results)} messages sent successfully."

    def status(self) -> str:
        """Get WhatsApp connection status"""
        if self.access_token and self.phone_number_id:
            return self._test_connection()

        if self.web_driver:
            return "WhatsApp Web automation active."

        return "WhatsApp not configured. Use 'setup whatsapp' or 'setup whatsapp web'."
