"""CustomPrompt model for storing custom AI prompts and responses."""

from datetime import datetime
from app import db

class CustomPrompt(db.Model):
    """CustomPrompt model for storing custom AI prompts and responses."""
    
    __tablename__ = 'custom_prompts'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    prompt = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<CustomPrompt {self.id}>'
    
    def to_dict(self):
        """Convert custom prompt to dictionary."""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'prompt': self.prompt,
            'response': self.response,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
