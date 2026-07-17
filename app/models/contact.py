"""Contact model for storing company contacts/emails."""

from datetime import datetime
from app import db

class Contact(db.Model):
    """Contact model for storing company email addresses."""
    
    __tablename__ = 'contacts'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    email_source = db.Column(db.String(50), default='website')  # website, ai_inferred, manual
    is_primary = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Contact {self.email}>'
    
    def to_dict(self):
        """Convert contact to dictionary."""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'email': self.email,
            'email_source': self.email_source,
            'is_primary': self.is_primary,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
