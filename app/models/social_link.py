"""SocialLink model for storing company social media links."""

from datetime import datetime
from app import db

class SocialLink(db.Model):
    """SocialLink model for storing company social media links."""
    
    __tablename__ = 'social_links'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    platform = db.Column(db.String(50), nullable=False)  # linkedin, facebook, instagram, youtube, twitter, etc.
    url = db.Column(db.String(1000), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SocialLink {self.platform}>'
    
    def to_dict(self):
        """Convert social link to dictionary."""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'platform': self.platform,
            'url': self.url,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
