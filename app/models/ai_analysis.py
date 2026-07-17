"""AIAnalysis model for storing AI-generated analyses."""

from datetime import datetime
from app import db

class AIAnalysis(db.Model):
    """AIAnalysis model for storing AI-generated analyses."""
    
    __tablename__ = 'ai_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    analysis_type = db.Column(db.String(50), nullable=False)  # company, product, intelligence, sales, competitor
    analysis_data = db.Column(db.JSON)  # Analysis results as JSON
    summary = db.Column(db.Text)  # Human-readable summary
    confidence_score = db.Column(db.Numeric(3, 2))  # AI confidence (0-1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AIAnalysis {self.analysis_type}>'
    
    def to_dict(self):
        """Convert AI analysis to dictionary."""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'analysis_type': self.analysis_type,
            'analysis_data': self.analysis_data,
            'summary': self.summary,
            'confidence_score': float(self.confidence_score) if self.confidence_score else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
