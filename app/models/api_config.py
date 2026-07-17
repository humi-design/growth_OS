"""ApiConfig model for storing API configurations from admin panel."""

from datetime import datetime
from app import db

class ApiConfig(db.Model):
    """ApiConfig model for storing API configurations."""
    
    __tablename__ = 'api_configs'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    api_type = db.Column(db.String(50), nullable=False)  # google_maps, scraper, email, ai, custom
    config_data = db.Column(db.JSON)  # Configuration as JSON
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ApiConfig {self.name}>'
    
    def to_dict(self):
        """Convert API config to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'api_type': self.api_type,
            'config_data': self.config_data,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
