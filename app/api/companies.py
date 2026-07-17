"""Companies API routes."""

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Company
from app.services import ScraperService
from loguru import logger

companies_bp = Blueprint('companies', __name__)
scraper_service = ScraperService()

@companies_bp.route('', methods=['GET'])
@login_required
def list_companies():
    """List all companies with pagination and filtering."""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')
        country = request.args.get('country')
        category = request.args.get('category')
        search = request.args.get('search')
        
        # Build query
        query = Company.query
        
        if status:
            query = query.filter(Company.status == status)
        if country:
            query = query.filter(Company.country == country)
        if category:
            query = query.filter(Company.business_category == category)
        if search:
            query = query.filter(Company.name.ilike(f'%{search}%'))
        
        # Order by most recent
        query = query.order_by(Company.created_at.desc())
        
        # Paginate
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        companies = [c.to_dict() for c in pagination.items]
        
        return jsonify({
            'success': True,
            'data': companies,
            'pagination': {
                'page': pagination.page,
                'per_page': pagination.per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        })
        
    except Exception as e:
        logger.error(f"Error listing companies: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@companies_bp.route('/<int:company_id>', methods=['GET'])
@login_required
def get_company(company_id):
    """Get a single company with all relations."""
    try:
        company_data = scraper_service.get_company_with_relations(company_id)
        
        if not company_data:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        return jsonify({'success': True, 'data': company_data})
        
    except Exception as e:
        logger.error(f"Error getting company: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@companies_bp.route('/<int:company_id>', methods=['PUT'])
@login_required
def update_company(company_id):
    """Update a company."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        allowed_fields = [
            'name', 'website', 'phone', 'address', 'business_category',
            'country', 'state', 'city', 'description'
        ]
        
        for field in allowed_fields:
            if field in data:
                setattr(company, field, data[field])
        
        db.session.commit()
        
        return jsonify({'success': True, 'data': company.to_dict()})
        
    except Exception as e:
        logger.error(f"Error updating company: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@companies_bp.route('/<int:company_id>', methods=['DELETE'])
@login_required
def delete_company(company_id):
    """Delete a company."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        db.session.delete(company)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Company deleted'})
        
    except Exception as e:
        logger.error(f"Error deleting company: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@companies_bp.route('/<int:company_id>/crawl', methods=['POST'])
@login_required
def crawl_company(company_id):
    """Initiate website crawl for a company."""
    try:
        result = scraper_service.crawl_company(company_id)
        
        if result.get('success'):
            return jsonify({'success': True, 'data': result})
        else:
            return jsonify({'success': False, 'error': result.get('error')}), 400
        
    except Exception as e:
        logger.error(f"Error crawling company: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@companies_bp.route('/stats', methods=['GET'])
@login_required
def get_stats():
    """Get company statistics for dashboard."""
    try:
        total_companies = Company.query.count()
        crawled_companies = Company.query.filter(Company.crawl_status == 'completed').count()
        analyzed_companies = Company.query.filter(Company.status == 'analyzed').count()
        
        from app.models import Contact, Email
        emails_found = db.session.query(Contact.email).distinct().count()
        emails_generated = Email.query.filter_by(email_type='outreach').count()
        emails_sent = Email.query.filter_by(status='sent').count()
        
        return jsonify({
            'success': True,
            'data': {
                'total_leads': total_companies,
                'websites_crawled': crawled_companies,
                'emails_found': emails_found,
                'companies_analyzed': analyzed_companies,
                'emails_generated': emails_generated,
                'emails_sent': emails_sent
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@companies_bp.route('/batch-crawl', methods=['POST'])
@login_required
def batch_crawl():
    """Crawl multiple companies."""
    try:
        data = request.get_json()
        company_ids = data.get('company_ids', [])
        limit = data.get('limit', 10)
        
        if not company_ids:
            # Get pending companies
            pending = Company.query.filter(
                Company.website.isnot(None),
                Company.crawl_status != 'completed'
            ).limit(limit).all()
            company_ids = [c.id for c in pending]
        
        results = []
        for company_id in company_ids:
            result = scraper_service.crawl_company(company_id)
            results.append({
                'company_id': company_id,
                'result': result
            })
        
        return jsonify({
            'success': True,
            'data': results
        })
        
    except Exception as e:
        logger.error(f"Error in batch crawl: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500
