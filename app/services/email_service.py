"""Email service for sending emails via SMTP."""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional
from loguru import logger

class EmailService:
    """Service for sending emails via SMTP."""
    
    def __init__(
        self,
        host: str = None,
        port: int = 587,
        username: str = None,
        password: str = None,
        use_tls: bool = True,
        from_email: str = None,
        from_name: str = None
    ):
        """Initialize the email service."""
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls
        self.from_email = from_email or username
        self.from_name = from_name or "GrowthOS"
        
    def test_connection(self) -> Dict:
        """
        Test the SMTP connection.
        
        Returns:
            Dictionary with test result
        """
        logger.info("Testing SMTP connection")
        
        if not self.host or not self.username or not self.password:
            return {
                "success": False,
                "message": "SMTP configuration is incomplete"
            }
        
        try:
            context = ssl.create_default_context()
            
            if self.use_tls:
                with smtplib.SMTP(self.host, self.port, timeout=10) as server:
                    server.starttls(context=context)
                    server.login(self.username, self.password)
            else:
                with smtplib.SMTP(self.host, self.port, timeout=10) as server:
                    server.login(self.username, self.password)
            
            return {
                "success": True,
                "message": "SMTP connection successful"
            }
            
        except smtplib.SMTPAuthenticationError:
            return {
                "success": False,
                "message": "Authentication failed. Check your username and password."
            }
        except smtplib.SMTPException as e:
            return {
                "success": False,
                "message": f"SMTP error: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Connection failed: {str(e)}"
            }
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        is_html: bool = False,
        cc: List[str] = None,
        bcc: List[str] = None
    ) -> Dict:
        """
        Send an email via SMTP.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body content
            is_html: Whether body is HTML content
            cc: Optional CC recipients
            bcc: Optional BCC recipients
            
        Returns:
            Dictionary with send result
        """
        logger.info(f"Sending email to: {to_email}")
        
        if not self.host or not self.username or not self.password:
            return {
                "success": False,
                "message": "SMTP configuration is incomplete"
            }
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            if cc:
                msg['Cc'] = ', '.join(cc)
            if bcc:
                msg['Bcc'] = ', '.join(bcc)
            
            # Attach body
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Build recipients list
            recipients = [to_email]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)
            
            # Send email
            context = ssl.create_default_context()
            
            if self.use_tls:
                with smtplib.SMTP(self.host, self.port, timeout=30) as server:
                    server.starttls(context=context)
                    server.login(self.username, self.password)
                    server.sendmail(self.from_email, recipients, msg.as_string())
            else:
                with smtplib.SMTP(self.host, self.port, timeout=30) as server:
                    server.login(self.username, self.password)
                    server.sendmail(self.from_email, recipients, msg.as_string())
            
            logger.info(f"Email sent successfully to: {to_email}")
            
            return {
                "success": True,
                "message": f"Email sent to {to_email}",
                "to": to_email,
                "subject": subject
            }
            
        except smtplib.SMTPAuthenticationError:
            return {
                "success": False,
                "message": "Authentication failed. Check your SMTP credentials."
            }
        except smtplib.SMTPRecipientsRefused as e:
            return {
                "success": False,
                "message": f"Recipient refused: {str(e)}"
            }
        except smtplib.SMTPException as e:
            return {
                "success": False,
                "message": f"SMTP error: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to send email: {str(e)}"
            }
    
    def send_company_outreach_email(
        self,
        to_email: str,
        email_data: Dict,
        company_name: str = None
    ) -> Dict:
        """
        Send a company outreach email.
        
        Args:
            to_email: Recipient email address
            email_data: Email content dictionary with subject and body
            company_name: Optional company name for context
            
        Returns:
            Dictionary with send result
        """
        subject = email_data.get('subject', 'Business Inquiry')
        body = email_data.get('body', '')
        
        # Wrap body in simple HTML template
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <p style="white-space: pre-wrap;">{body}</p>
        <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
        <p style="font-size: 12px; color: #666;">
            {self.from_name}<br>
            This email was sent via GrowthOS
        </p>
    </div>
</body>
</html>
"""
        
        return self.send_email(to_email, subject, html_body, is_html=True)
    
    def send_bulk_emails(self, recipients: List[Dict]) -> Dict:
        """
        Send multiple emails.
        
        Args:
            recipients: List of dicts with 'to', 'subject', 'body', 'is_html' keys
            
        Returns:
            Dictionary with overall results
        """
        logger.info(f"Sending bulk emails to {len(recipients)} recipients")
        
        results = {
            "total": len(recipients),
            "successful": 0,
            "failed": 0,
            "details": []
        }
        
        for recipient in recipients:
            result = self.send_email(
                to_email=recipient.get('to'),
                subject=recipient.get('subject', 'No Subject'),
                body=recipient.get('body', ''),
                is_html=recipient.get('is_html', False)
            )
            
            if result['success']:
                results['successful'] += 1
            else:
                results['failed'] += 1
            
            results['details'].append({
                'to': recipient.get('to'),
                'result': result
            })
        
        return results
