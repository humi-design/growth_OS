"""Country model for storing countries related to companies."""

from datetime import datetime
from app import db

class Country(db.Model):
    """Country model for storing countries served/exported/imported by companies."""
    
    __tablename__ = 'countries'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(20), default='served')  # served, exported, imported
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Country {self.name}>'
    
    def to_dict(self):
        """Convert country to dictionary."""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'name': self.name,
            'type': self.type,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
