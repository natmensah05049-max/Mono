"""
MONO Email Integration
Send, read, and manage emails via SMTP/IMAP.
Supports Gmail, Outlook, Yahoo, and custom servers.
"""

import os
import json
import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime


class EmailManager:
    """
    Email client for MONO.

    Features:
    - Send emails (text/HTML/attachments)
    - Read inbox (with filters)
    - Search emails
    - Manage drafts
    - Email templates
    """

    # Common email providers
    PROVIDERS = {
        'gmail': {'smtp': 'smtp.gmail.com', 'imap': 'imap.gmail.com', 'smtp_port': 587, 'imap_port': 993},
        'outlook': {'smtp': 'smtp.office365.com', 'imap': 'outlook.office365.com', 'smtp_port': 587, 'imap_port': 993},
        'yahoo': {'smtp': 'smtp.mail.yahoo.com', 'imap': 'imap.mail.yahoo.com', 'smtp_port': 587, 'imap_port': 993},
        'icloud': {'smtp': 'smtp.mail.me.com', 'imap': 'imap.mail.me.com', 'smtp_port': 587, 'imap_port': 993}
    }

    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "email_config.json"

        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.smtp_conn = None
        self.imap_conn = None

        # Auto-connect if credentials exist
        if self.config.get('auto_connect'):
            self.connect()

    def _load_config(self) -> Dict:
        """Load email configuration"""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return json.load(f)
        return {}

    def _save_config(self):
        """Save configuration"""
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    def setup_account(self, email_address: str, password: str, 
                      provider: str = "gmail", custom_smtp: Optional[str] = None,
                      custom_imap: Optional[str] = None) -> str:
        """
        Setup email account.

        For Gmail: Use App Password (not your regular password)
        Get it at: https://myaccount.google.com/apppasswords
        """
        self.config['email'] = email_address
        self.config['password'] = password
        self.config['provider'] = provider

        if provider in self.PROVIDERS:
            settings = self.PROVIDERS[provider]
            self.config['smtp_server'] = settings['smtp']
            self.config['imap_server'] = settings['imap']
            self.config['smtp_port'] = settings['smtp_port']
            self.config['imap_port'] = settings['imap_port']
        else:
            self.config['smtp_server'] = custom_smtp
            self.config['imap_server'] = custom_imap

        self.config['auto_connect'] = True
        self._save_config()

        # Test connection
        result = self.connect()
        return result

    def connect(self) -> str:
        """Connect to email servers"""
        if not self.config.get('email'):
            return "Email not configured. Run 'setup email' first."

        try:
            # SMTP connection
            self.smtp_conn = smtplib.SMTP(
                self.config['smtp_server'], 
                self.config['smtp_port']
            )
            self.smtp_conn.starttls()
            self.smtp_conn.login(self.config['email'], self.config['password'])

            # IMAP connection
            self.imap_conn = imaplib.IMAP4_SSL(self.config['imap_server'])
            self.imap_conn.login(self.config['email'], self.config['password'])

            return f"✅ Connected to {self.config['provider']} as {self.config['email']}"

        except Exception as e:
            return f"❌ Connection failed: {e}"

    def disconnect(self):
        """Close connections"""
        if self.smtp_conn:
            self.smtp_conn.quit()
            self.smtp_conn = None
        if self.imap_conn:
            self.imap_conn.logout()
            self.imap_conn = None

    # ─── Send Email ────────────────────────────────────────────

    def send_email(self, to: str, subject: str, body: str, 
                   html_body: Optional[str] = None,
                   attachments: Optional[List[str]] = None,
                   cc: Optional[List[str]] = None,
                   bcc: Optional[List[str]] = None) -> str:
        """
        Send an email.

        Args:
            to: Recipient email
            subject: Email subject
            body: Plain text body
            html_body: HTML version (optional)
            attachments: List of file paths
            cc: CC recipients
            bcc: BCC recipients
        """
        if not self.smtp_conn:
            result = self.connect()
            if not self.smtp_conn:
                return result

        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = self.config['email']
            msg['To'] = to
            msg['Subject'] = subject

            if cc:
                msg['Cc'] = ', '.join(cc)
            if bcc:
                msg['Bcc'] = ', '.join(bcc)

            # Attach text body
            msg.attach(MIMEText(body, 'plain'))

            # Attach HTML body if provided
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))

            # Attach files
            if attachments:
                for filepath in attachments:
                    self._attach_file(msg, filepath)

            # Send
            recipients = [to]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)

            self.smtp_conn.sendmail(self.config['email'], recipients, msg.as_string())

            return f"✅ Email sent to {to}: {subject}"

        except Exception as e:
            return f"❌ Send failed: {e}"

    def _attach_file(self, msg: MIMEMultipart, filepath: str):
        """Attach a file to email"""
        path = Path(filepath)
        if not path.exists():
            return

        with open(path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())

        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename={path.name}'
        )
        msg.attach(part)

    def quick_email(self, to: str, message: str) -> str:
        """Send a quick email with auto-generated subject"""
        subject = f"Message from MONO - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        return self.send_email(to, subject, message)

    # ─── Read Email ────────────────────────────────────────────

    def read_inbox(self, folder: str = "INBOX", limit: int = 10,
                   unread_only: bool = False) -> str:
        """Read emails from inbox"""
        if not self.imap_conn:
            result = self.connect()
            if not self.imap_conn:
                return result

        try:
            self.imap_conn.select(folder)

            # Search criteria
            if unread_only:
                _, message_ids = self.imap_conn.search(None, 'UNSEEN')
            else:
                _, message_ids = self.imap_conn.search(None, 'ALL')

            email_ids = message_ids[0].split()

            if not email_ids:
                return "📭 No emails found."

            # Get most recent
            recent_ids = email_ids[-limit:]

            output = [f"📧 Inbox ({len(email_ids)} total, showing last {len(recent_ids)}):\n"]

            for eid in reversed(recent_ids):
                _, msg_data = self.imap_conn.fetch(eid, '(RFC822)')
                msg = email.message_from_bytes(msg_data[0][1])

                subject = self._decode_header(msg['Subject'])
                from_addr = self._decode_header(msg['From'])
                date = msg['Date']

                # Check if unread
                flags = self.imap_conn.fetch(eid, '(FLAGS)')[1][0].decode()
                unread = '\Seen' not in flags

                icon = "🔴" if unread else "⚪"
                output.append(f"{icon} [{date[:20] if date else 'Unknown'}] {from_addr}")
                output.append(f"   📌 {subject}\n")

            return "\n".join(output)

        except Exception as e:
            return f"❌ Read error: {e}"

    def read_email(self, email_index: int) -> str:
        """Read full content of a specific email"""
        if not self.imap_conn:
            return "Not connected."

        try:
            self.imap_conn.select("INBOX")
            _, message_ids = self.imap_conn.search(None, 'ALL')
            email_ids = message_ids[0].split()

            if email_index < 1 or email_index > len(email_ids):
                return f"Invalid email index. Range: 1-{len(email_ids)}"

            eid = email_ids[-email_index]
            _, msg_data = self.imap_conn.fetch(eid, '(RFC822)')
            msg = email.message_from_bytes(msg_data[0][1])

            subject = self._decode_header(msg['Subject'])
            from_addr = self._decode_header(msg['From'])
            to_addr = self._decode_header(msg['To'])
            date = msg['Date']

            # Extract body
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        break
            else:
                body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')

            output = [
                f"📧 Email #{email_index}",
                f"{'='*60}",
                f"From: {from_addr}",
                f"To: {to_addr}",
                f"Date: {date}",
                f"Subject: {subject}",
                f"{'='*60}",
                f"{body[:2000]}{'...' if len(body) > 2000 else ''}"
            ]

            # Mark as read
            self.imap_conn.store(eid, '+FLAGS', '\Seen')

            return "\n".join(output)

        except Exception as e:
            return f"❌ Read error: {e}"

    def search_emails(self, query: str, folder: str = "INBOX") -> str:
        """Search emails by subject, from, or body"""
        if not self.imap_conn:
            return "Not connected."

        try:
            self.imap_conn.select(folder)

            # Search by subject
            _, message_ids = self.imap_conn.search(None, f'SUBJECT "{query}"')

            # Also search from
            _, from_ids = self.imap_conn.search(None, f'FROM "{query}"')

            # Combine
            all_ids = set(message_ids[0].split()) | set(from_ids[0].split())

            if not all_ids:
                return f"No emails found matching '{query}'"

            output = [f"🔍 Search results for '{query}':\n"]

            for eid in list(all_ids)[:10]:
                _, msg_data = self.imap_conn.fetch(eid, '(RFC822)')
                msg = email.message_from_bytes(msg_data[0][1])

                subject = self._decode_header(msg['Subject'])
                from_addr = self._decode_header(msg['From'])
                date = msg['Date']

                output.append(f"📧 [{date[:20] if date else 'Unknown'}] {from_addr}")
                output.append(f"   📌 {subject}\n")

            return "\n".join(output)

        except Exception as e:
            return f"❌ Search error: {e}"

    def _decode_header(self, header_value) -> str:
        """Decode email header"""
        if not header_value:
            return ""

        decoded = email.header.decode_header(header_value)
        result = ""
        for part, charset in decoded:
            if isinstance(part, bytes):
                result += part.decode(charset or 'utf-8', errors='ignore')
            else:
                result += part
        return result

    # ─── Email Templates ───────────────────────────────────────

    def save_template(self, name: str, subject: str, body: str) -> str:
        """Save an email template"""
        if 'templates' not in self.config:
            self.config['templates'] = {}

        self.config['templates'][name] = {
            'subject': subject,
            'body': body
        }
        self._save_config()
        return f"Template '{name}' saved."

    def send_template(self, template_name: str, to: str, 
                      variables: Optional[Dict[str, str]] = None) -> str:
        """Send an email using a template"""
        template = self.config.get('templates', {}).get(template_name)
        if not template:
            return f"Template '{template_name}' not found."

        subject = template['subject']
        body = template['body']

        # Replace variables
        if variables:
            for key, value in variables.items():
                subject = subject.replace(f"{{{key}}}", value)
                body = body.replace(f"{{{key}}}", value)

        return self.send_email(to, subject, body)

    def list_templates(self) -> str:
        """List saved templates"""
        templates = self.config.get('templates', {})
        if not templates:
            return "No templates saved."

        output = ["📋 Email Templates:"]
        for name, template in templates.items():
            output.append(f"  {name}: {template['subject']}")

        return "\n".join(output)

    # ─── Email Stats ───────────────────────────────────────────

    def get_stats(self) -> str:
        """Get email statistics"""
        if not self.imap_conn:
            return "Not connected."

        try:
            self.imap_conn.select("INBOX")
            _, all_ids = self.imap_conn.search(None, 'ALL')
            _, unread_ids = self.imap_conn.search(None, 'UNSEEN')

            total = len(all_ids[0].split())
            unread = len(unread_ids[0].split())

            return f"📊 Email Stats:\n  Total: {total}\n  Unread: {unread}\n  Read: {total - unread}"

        except Exception as e:
            return f"❌ Stats error: {e}"
