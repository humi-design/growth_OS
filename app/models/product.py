"""Product model for storing company products."""

from datetime import datetime
from app import db

class Product(db.Model):
    """Product model for storing company products."""
    
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(500))
    category = db.Column(db.String(255))
    material = db.Column(db.String(255))
    industry = db.Column(db.String(255))
    applications = db.Column(db.Text)
    manufacturing_process = db.Column(db.String(500))
    din_standard = db.Column(db.String(100))
    iso_standard = db.Column(db.String(100))
    astm_standard = db.Column(db.String(100))
    hs_code = db.Column(db.String(50))
    description = db.Column(db.Text)
    export_readiness = db.Column(db.Boolean, default=False)
    oem_available = db.Column(db.Boolean, default=False)
    moq = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Product {self.name}>'
    
    def to_dict(self):
        """Convert product to dictionary."""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'name': self.name,
            'category': self.category,
            'material': self.material,
            'industry': self.industry,
            'applications': self.applications,
            'manufacturing_process': self.manufacturing_process,
            'din_standard': self.din_standard,
            'iso_standard': self.iso_standard,
            'astm_standard': self.astm_standard,
            'hs_code': self.hs_code,
            'description': self.description,
            'export_readiness': self.export_readiness,
            'oem_available': self.oem_available,
            'moq': self.moq,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
