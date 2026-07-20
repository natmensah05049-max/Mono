"""
MONO WhatsApp Integration
Send/receive messages, manage contacts, auto-reply.
Uses WhatsApp Web via Selenium or WhatsApp Business API.
"""

import os
import json
import time
import threading
from pathlib import Path
from typing import Optional, Dict, List
from datetime import datetime


class WhatsAppManager:
    """
    WhatsApp controller for MONO.

    Features:
    - Send messages to contacts
    - Read recent messages
    - Auto-reply with AI
    - Schedule messages
    - Contact management
    - Group management
    - Media sharing
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "whatsapp_config.json"

        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.driver = None
        self.logged_in = False
        self.message_queue = []
        self.auto_reply_enabled = False
        self.auto_reply_contacts = []

        # Try to auto-connect if previously authenticated
        if self.config.get('auto_connect'):
            self.connect()

    def _load_config(self) -> Dict:
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {'contacts': {}, 'templates': {}, 'scheduled': []}

    def _save_config(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    # ─── Connection ────────────────────────────────────────────

    def connect(self) -> str:
        """Connect to WhatsApp Web"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC

            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")

            # Use existing profile if available
            profile_dir = Path(__file__).parent.parent.parent / "config" / "whatsapp_profile"
            if profile_dir.exists():
                chrome_options.add_argument(f"--user-data-dir={profile_dir}")

            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.get("https://web.whatsapp.com")

            # Wait for QR scan or auto-login
            try:
                WebDriverWait(self.driver, 60).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='chat-list-search']"))
                )
                self.logged_in = True

                # Save profile for next time
                self.config['auto_connect'] = True
                self._save_config()

                return "✅ WhatsApp Web connected!"

            except Exception:
                return "⏳ Please scan the QR code on screen to authenticate."

        except ImportError:
            return "Install selenium: pip install selenium webdriver-manager"
        except Exception as e:
            return f"❌ Connection error: {e}"

    def disconnect(self):
        """Close WhatsApp Web"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            self.logged_in = False

    # ─── Send Messages ─────────────────────────────────────────

    def send_message(self, contact: str, message: str) -> str:
        """Send a text message"""
        if not self.logged_in or not self.driver:
            result = self.connect()
            if not self.logged_in:
                return result

        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC

            # Search for contact
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='chat-list-search']"))
            )
            search_box.click()
            search_box.send_keys(contact)
            time.sleep(1)

            # Click first result
            chat = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='cell-frame-container']")
            chat.click()
            time.sleep(0.5)

            # Type message
            input_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
            input_box.send_keys(message)
            time.sleep(0.3)

            # Send
            input_box.send_keys(Keys.ENTER)

            return f"✅ Message sent to {contact}"

        except Exception as e:
            return f"❌ Send failed: {e}"

    def send_media(self, contact: str, file_path: str, caption: str = "") -> str:
        """Send image/video/document"""
        if not self.logged_in:
            return "WhatsApp not connected."

        try:
            from selenium.webdriver.common.by import By

            # Navigate to contact
            self._open_chat(contact)

            # Click attachment button
            attach_btn = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='clip']")
            attach_btn.click()
            time.sleep(0.5)

            # Select file type based on extension
            path = Path(file_path)
            if path.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                input_selector = "input[accept='image/*,video/mp4,video/3gpp,video/quicktime']"
            else:
                input_selector = "input[accept='*']"

            file_input = self.driver.find_element(By.CSS_SELECTOR, input_selector)
            file_input.send_keys(str(Path(file_path).absolute()))
            time.sleep(1)

            # Add caption if provided
            if caption:
                caption_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='media-caption-input-container']")
                caption_box.send_keys(caption)

            # Send
            send_btn = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='send']")
            send_btn.click()

            return f"✅ Media sent to {contact}"

        except Exception as e:
            return f"❌ Media send failed: {e}"

    def _open_chat(self, contact: str):
        """Open a chat with a contact"""
        from selenium.webdriver.common.by import By
        from selenium.webdriver.common.keys import Keys

        search_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='chat-list-search']")
        search_box.click()
        search_box.clear()
        search_box.send_keys(contact)
        time.sleep(1)

        chat = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='cell-frame-container']")
        chat.click()
        time.sleep(0.5)

    # ─── Read Messages ─────────────────────────────────────────

    def read_messages(self, contact: str, limit: int = 10) -> str:
        """Read recent messages from a contact"""
        if not self.logged_in:
            return "WhatsApp not connected."

        try:
            self._open_chat(contact)

            from selenium.webdriver.common.by import By

            # Get message bubbles
            messages = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='msg-container']")

            output = [f"📱 Recent messages with {contact}:\n"]

            for msg in messages[-limit:]:
                try:
                    # Determine if incoming or outgoing
                    is_outgoing = "message-out" in msg.get_attribute("class")
                    sender = "You" if is_outgoing else contact

                    # Get text
                    text_elem = msg.find_element(By.CSS_SELECTOR, "[data-testid='msg-text']")
                    text = text_elem.text

                    # Get time
                    time_elem = msg.find_element(By.CSS_SELECTOR, "[data-testid='msg-meta']")
                    msg_time = time_elem.text if time_elem else ""

                    icon = "📤" if is_outgoing else "📥"
                    output.append(f"{icon} [{msg_time}] {sender}: {text}")

                except Exception:
                    continue

            return "\n".join(output)

        except Exception as e:
            return f"❌ Read error: {e}"

    def get_unread_chats(self) -> str:
        """Get list of chats with unread messages"""
        if not self.logged_in:
            return "WhatsApp not connected."

        try:
            from selenium.webdriver.common.by import By

            chats = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='cell-frame-container']")

            unread = []
            for chat in chats:
                try:
                    # Check for unread badge
                    badge = chat.find_element(By.CSS_SELECTOR, "[data-testid='icon-unread-count']")
                    count = badge.text

                    name_elem = chat.find_element(By.CSS_SELECTOR, "[data-testid='cell-frame-title']")
                    name = name_elem.text

                    unread.append(f"  {name}: {count} unread")
                except:
                    continue

            if unread:
                return "📱 Unread chats:\n" + "\n".join(unread)
            return "📱 No unread messages."

        except Exception as e:
            return f"❌ Error: {e}"

    # ─── Auto-Reply ────────────────────────────────────────────

    def enable_auto_reply(self, contacts: Optional[List[str]] = None, 
                          ai_mode: bool = True) -> str:
        """Enable automatic replies"""
        self.auto_reply_enabled = True
        self.auto_reply_contacts = contacts or []
        self.auto_reply_ai = ai_mode

        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self._monitor_messages, daemon=True)
        self.monitor_thread.start()

        return f"✅ Auto-reply enabled for {len(contacts) if contacts else 'all'} contacts."

    def disable_auto_reply(self) -> str:
        """Disable automatic replies"""
        self.auto_reply_enabled = False
        return "⛔ Auto-reply disabled."

    def _monitor_messages(self):
        """Background thread to monitor and auto-reply"""
        while self.auto_reply_enabled:
            try:
                if not self.logged_in:
                    time.sleep(5)
                    continue

                # Check for new messages
                # This is a simplified version - real implementation would use
                # WebSocket or polling with proper state management
                time.sleep(3)

            except Exception:
                time.sleep(5)

    def _generate_reply(self, message: str, sender: str) -> str:
        """Generate an auto-reply"""
        if self.auto_reply_ai:
            # Use connected AI model
            try:
                from core.ai_models.openai_client import OpenAIClient
                client = OpenAIClient()
                prompt = f"Someone sent me this WhatsApp message: '{message}'. Generate a brief, friendly reply."
                return client.chat(prompt, max_tokens=100)
            except:
                pass

        # Default replies
        default_replies = [
            "Hey! I'm currently busy. I'll get back to you soon.",
            "Thanks for your message! I'm using MONO auto-reply right now.",
            "Hi! I received your message and will reply when I'm available."
        ]
        import random
        return random.choice(default_replies)

    # ─── Contact Management ────────────────────────────────────

    def add_contact(self, name: str, phone: str) -> str:
        """Save a contact"""
        if 'contacts' not in self.config:
            self.config['contacts'] = {}

        self.config['contacts'][name] = phone
        self._save_config()
        return f"✅ Contact saved: {name} ({phone})"

    def list_contacts(self) -> str:
        """List saved contacts"""
        contacts = self.config.get('contacts', {})
        if not contacts:
            return "No contacts saved."

        output = ["📇 Saved Contacts:"]
        for name, phone in contacts.items():
            output.append(f"  {name}: {phone}")
        return "\n".join(output)

    def send_to_contact(self, contact_name: str, message: str) -> str:
        """Send message using saved contact name"""
        contacts = self.config.get('contacts', {})
        if contact_name not in contacts:
            # Try as direct number
            return self.send_message(contact_name, message)

        phone = contacts[contact_name]
        return self.send_message(phone, message)

    # ─── Message Templates ─────────────────────────────────────

    def save_template(self, name: str, message: str) -> str:
        """Save a message template"""
        if 'templates' not in self.config:
            self.config['templates'] = {}

        self.config['templates'][name] = message
        self._save_config()
        return f"✅ Template saved: '{name}'"

    def send_template(self, template_name: str, contact: str, 
                      variables: Optional[Dict[str, str]] = None) -> str:
        """Send using a template"""
        template = self.config.get('templates', {}).get(template_name)
        if not template:
            return f"Template '{template_name}' not found."

        message = template
        if variables:
            for key, value in variables.items():
                message = message.replace(f"{{{key}}}", value)

        return self.send_message(contact, message)

    # ─── Scheduled Messages ────────────────────────────────────

    def schedule_message(self, contact: str, message: str, 
                         send_time: str) -> str:
        """Schedule a message for later"""
        scheduled = self.config.get('scheduled', [])
        scheduled.append({
            'contact': contact,
            'message': message,
            'time': send_time,
            'sent': False
        })
        self.config['scheduled'] = scheduled
        self._save_config()

        return f"⏰ Message scheduled for {send_time}"

    def _check_scheduled(self):
        """Check and send scheduled messages"""
        now = datetime.now().isoformat()
        scheduled = self.config.get('scheduled', [])

        for item in scheduled:
            if not item['sent'] and item['time'] <= now:
                self.send_message(item['contact'], item['message'])
                item['sent'] = True

        self._save_config()

    # ─── Group Management ──────────────────────────────────────

    def send_group_message(self, group_name: str, message: str) -> str:
        """Send message to a group"""
        return self.send_message(group_name, message)

    def create_group(self, group_name: str, participants: List[str]) -> str:
        """Create a new group (requires UI automation)"""
        return "Group creation requires manual interaction. Please use WhatsApp Web."

    # ─── Status/Stories ────────────────────────────────────────

    def post_status(self, text: str) -> str:
        """Post a text status/story"""
        if not self.logged_in:
            return "WhatsApp not connected."

        try:
            from selenium.webdriver.common.by import By

            # Click status icon
            status_btn = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='status-tab']")
            status_btn.click()
            time.sleep(1)

            # Click pencil icon for text status
            pencil = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='status-icon']")
            pencil.click()

            # Type and send
            input_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='status-text-input']")
            input_box.send_keys(text)

            send = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='send']")
            send.click()

            return "✅ Status posted!"

        except Exception as e:
            return f"❌ Status post failed: {e}"
