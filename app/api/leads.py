"""Leads API routes."""

from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.services import ScraperService
from loguru import logger

leads_bp = Blueprint('leads', __name__)
scraper_service = ScraperService()

@leads_bp.route('/search', methods=['POST'])
@login_required
def search_leads():
    """
    Search for leads from Google Maps.
    
    Request body:
    {
        "business_category": "string",
        "country": "string",
        "city": "string",
        "num_leads": 20,
        "keyword": "string" (optional),
        "state": "string" (optional)
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['business_category', 'country', 'city']
        for field in required:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Search and import leads
        result = scraper_service.search_and_import_leads(
            business_category=data['business_category'],
            country=data['country'],
            city=data['city'],
            num_leads=data.get('num_leads', 20),
            keyword=data.get('keyword'),
            state=data.get('state')
        )
        
        if result.get('success'):
            return jsonify({
                'success': True,
                'data': {
                    'total_found': result.get('total_found', 0),
                    'imported': result.get('imported', 0),
                    'companies': result.get('companies', [])
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Unknown error')
            }), 500
            
    except Exception as e:
        logger.error(f"Error searching leads: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@leads_bp.route('/results', methods=['GET'])
@login_required
def get_results():
    """Get search results from database."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')
        country = request.args.get('country')
        category = request.args.get('category')
        
        from app.models import Company
        from app import db
        
        query = Company.query
        
        if status:
            query = query.filter(Company.status == status)
        if country:
            query = query.filter(Company.country == country)
        if category:
            query = query.filter(Company.business_category == category)
        
        query = query.order_by(Company.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        results = [c.to_dict() for c in pagination.items]
        
        return jsonify({
            'success': True,
            'data': results,
            'pagination': {
                'page': pagination.page,
                'per_page': pagination.per_page,
                'total': pagination.total,
                'pages': pagination.pages
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting results: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@leads_bp.route('/export-search', methods=['POST'])
@login_required
def export_search_results():
    """Export search results to file."""
    try:
        data = request.get_json()
        format_type = data.get('format', 'csv')  # csv or excel
        
        from app.models import Company
        from app.services import ExportService
        from flask import make_response
        
        query = Company.query
        
        # Apply filters
        if data.get('country'):
            query = query.filter(Company.country == data['country'])
        if data.get('category'):
            query = query.filter(Company.business_category == data['category'])
        if data.get('status'):
            query = query.filter(Company.status == data['status'])
        
        companies = [c.to_dict(include_relations=True) for c in query.all()]
        
        export_service = ExportService()
        
        if format_type == 'csv':
            content = export_service.export_companies_to_csv(companies)
            response = make_response(content)
            response.headers['Content-Type'] = 'text/csv'
            response.headers['Content-Disposition'] = 'attachment; filename=leads_export.csv'
            return response
        else:
            content = export_service.export_companies_to_excel(companies)
            response = make_response(content)
            response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            response.headers['Content-Disposition'] = 'attachment; filename=leads_export.xlsx'
            return response
            
    except Exception as e:
        logger.error(f"Error exporting search results: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500
