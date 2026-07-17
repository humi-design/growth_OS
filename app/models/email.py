"""Email model for storing generated and sent emails."""

from datetime import datetime
from app import db

class Email(db.Model):
    """Email model for storing generated and sent emails."""
    
    __tablename__ = 'emails'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    email_type = db.Column(db.String(50), nullable=False)  # outreach, followup_1, followup_2, followup_3
    subject = db.Column(db.String(500))
    body = db.Column(db.Text)
    status = db.Column(db.String(20), default='draft')  # draft, sent, failed
    sent_at = db.Column(db.DateTime)
    sent_via = db.Column(db.String(50))  # smtp, api
    error_message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Email {self.email_type} - {self.status}>'
    
    def to_dict(self):
        """Convert email to dictionary."""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'email_type': self.email_type,
            'subject': self.subject,
            'body': self.body,
            'status': self.status,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'sent_via': self.sent_via,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
