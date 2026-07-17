"""Export API routes."""

from flask import Blueprint, request, jsonify, make_response
from flask_login import login_required
from app.models import Company
from app.services import ExportService
from loguru import logger

export_bp = Blueprint('export', __name__)

@export_bp.route('/csv', methods=['POST'])
@login_required
def export_csv():
    """Export companies to CSV."""
    try:
        data = request.get_json() or {}
        
        # Get company IDs or fetch all matching
        company_ids = data.get('company_ids', [])
        
        if company_ids:
            companies = Company.query.filter(Company.id.in_(company_ids)).all()
        else:
            # Apply filters
            query = Company.query
            if data.get('country'):
                query = query.filter(Company.country == data['country'])
            if data.get('category'):
                query = query.filter(Company.business_category == data['category'])
            if data.get('status'):
                query = query.filter(Company.status == data['status'])
            companies = query.all()
        
        company_data = [c.to_dict(include_relations=True) for c in companies]
        
        export_service = ExportService()
        csv_content = export_service.export_companies_to_csv(company_data)
        
        response = make_response(csv_content)
        response.headers['Content-Type'] = 'text/csv'
        response.headers['Content-Disposition'] = f'attachment; filename=companies_export.csv'
        
        return response
        
    except Exception as e:
        logger.error(f"Error exporting CSV: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@export_bp.route('/excel', methods=['POST'])
@login_required
def export_excel():
    """Export companies to Excel."""
    try:
        data = request.get_json() or {}
        
        # Get company IDs or fetch all matching
        company_ids = data.get('company_ids', [])
        
        if company_ids:
            companies = Company.query.filter(Company.id.in_(company_ids)).all()
        else:
            # Apply filters
            query = Company.query
            if data.get('country'):
                query = query.filter(Company.country == data['country'])
            if data.get('category'):
                query = query.filter(Company.business_category == data['category'])
            if data.get('status'):
                query = query.filter(Company.status == data['status'])
            companies = query.all()
        
        company_data = [c.to_dict(include_relations=True) for c in companies]
        
        export_service = ExportService()
        excel_content = export_service.export_companies_to_excel(company_data)
        
        response = make_response(excel_content)
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        response.headers['Content-Disposition'] = 'attachment; filename=companies_export.xlsx'
        
        return response
        
    except Exception as e:
        logger.error(f"Error exporting Excel: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@export_bp.route('/company/<int:company_id>/excel', methods=['GET'])
@login_required
def export_company_detail(company_id):
    """Export single company detail to Excel."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        company_data = company.to_dict(include_relations=True)
        
        export_service = ExportService()
        excel_content = export_service.export_company_detail_to_excel(company_data)
        
        # Sanitize filename
        filename = f"{company.name[:50].replace('/', '_').replace('\\', '_')}_report.xlsx"
        
        response = make_response(excel_content)
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        logger.error(f"Error exporting company detail: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@export_bp.route('/formats', methods=['GET'])
@login_required
def get_export_formats():
    """Get available export formats."""
    return jsonify({
        'success': True,
        'data': {
            'formats': [
                {
                    'id': 'csv',
                    'name': 'CSV',
                    'description': 'Comma-separated values, compatible with Excel and Google Sheets',
                    'extension': '.csv'
                },
                {
                    'id': 'excel',
                    'name': 'Excel',
                    'description': 'Microsoft Excel workbook with multiple sheets',
                    'extension': '.xlsx'
                }
            ]
        }
    })
