"""Company model for storing business leads."""

from datetime import datetime
from app import db

class Company(db.Model):
    """Company/Business model for storing leads."""
    
    __tablename__ = 'companies'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(500), nullable=False)
    google_maps_url = db.Column(db.String(1000))
    website = db.Column(db.String(1000))
    phone = db.Column(db.String(100))
    address = db.Column(db.String(1000))
    rating = db.Column(db.Numeric(2, 1))
    reviews_count = db.Column(db.Integer, default=0)
    business_category = db.Column(db.String(500))
    country = db.Column(db.String(100))
    state = db.Column(db.String(100))
    city = db.Column(db.String(100))
    description = db.Column(db.Text)
    contact_page = db.Column(db.String(1000))
    linkedin_url = db.Column(db.String(1000))
    facebook_url = db.Column(db.String(1000))
    instagram_url = db.Column(db.String(1000))
    youtube_url = db.Column(db.String(1000))
    whatsapp = db.Column(db.String(100))
    status = db.Column(db.String(50), default='pending')  # pending, crawling, crawled, analyzed, emailed
    crawl_status = db.Column(db.String(50))  # pending, in_progress, completed, failed
    crawl_error = db.Column(db.Text)
    crawled_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    products = db.relationship('Product', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    services = db.relationship('Service', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    contacts = db.relationship('Contact', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    certifications = db.relationship('Certification', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    countries = db.relationship('Country', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    social_links = db.relationship('SocialLink', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    ai_analysis = db.relationship('AIAnalysis', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    emails = db.relationship('Email', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    custom_prompts = db.relationship('CustomPrompt', backref='company', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Company {self.name}>'
    
    def to_dict(self, include_relations=False):
        """Convert company to dictionary."""
        data = {
            'id': self.id,
            'name': self.name,
            'google_maps_url': self.google_maps_url,
            'website': self.website,
            'phone': self.phone,
            'address': self.address,
            'rating': float(self.rating) if self.rating else None,
            'reviews_count': self.reviews_count,
            'business_category': self.business_category,
            'country': self.country,
            'state': self.state,
            'city': self.city,
            'description': self.description,
            'contact_page': self.contact_page,
            'linkedin_url': self.linkedin_url,
            'facebook_url': self.facebook_url,
            'instagram_url': self.instagram_url,
            'youtube_url': self.youtube_url,
            'whatsapp': self.whatsapp,
            'status': self.status,
            'crawl_status': self.crawl_status,
            'crawl_error': self.crawl_error,
            'crawled_at': self.crawled_at.isoformat() if self.crawled_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_relations:
            data['products'] = [p.to_dict() for p in self.products.all()]
            data['services'] = [s.to_dict() for s in self.services.all()]
            data['contacts'] = [c.to_dict() for c in self.contacts.all()]
            data['certifications'] = [c.to_dict() for c in self.certifications.all()]
            data['countries'] = [c.to_dict() for c in self.countries.all()]
            data['social_links'] = [s.to_dict() for s in self.social_links.all()]
            data['ai_analysis'] = [a.to_dict() for a in self.ai_analysis.all()]
            data['emails'] = [e.to_dict() for e in self.emails.all()]
        
        return data
