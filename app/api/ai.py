"""AI API routes."""

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required
from app import db
from app.models import Company, AIAnalysis, CustomPrompt
from app.services import AIService
from loguru import logger

ai_bp = Blueprint('ai', __name__)

def get_ai_service():
    """Get AI service instance with current config."""
    return AIService(
        ollama_url=current_app.config.get('OLLAMA_URL', 'http://localhost:11434'),
        model=current_app.config.get('OLLAMA_MODEL', 'qwen3')
    )

@ai_bp.route('/analyze/<int:company_id>', methods=['POST'])
@login_required
def analyze_company(company_id):
    """Run full AI analysis on a company."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        ai_service = get_ai_service()
        
        # Get company data with relations
        company_data = company.to_dict(include_relations=True)
        
        # Run all analyses
        results = {}
        
        # 1. Company Analysis
        logger.info(f"Running company analysis for {company.name}")
        company_analysis = ai_service.analyze_company(company_data)
        if 'error' not in company_analysis:
            results['company_analysis'] = company_analysis
            _save_analysis(company_id, 'company', company_analysis)
        
        # 2. Product Analysis
        if company_data.get('products'):
            logger.info(f"Running product analysis for {company.name}")
            product_analysis = ai_service.analyze_products(company_data)
            if 'error' not in product_analysis:
                results['product_analysis'] = product_analysis
                _save_analysis(company_id, 'product', product_analysis)
        
        # 3. Export Intelligence
        logger.info(f"Generating export intelligence for {company.name}")
        intelligence = ai_service.generate_export_intelligence(company_data)
        if 'error' not in intelligence:
            results['intelligence'] = intelligence
            _save_analysis(company_id, 'intelligence', intelligence)
        
        # 4. Sales Opportunities
        logger.info(f"Generating sales opportunities for {company.name}")
        opportunities = ai_service.generate_sales_opportunities(company_data)
        if 'error' not in opportunities:
            results['opportunities'] = opportunities
            _save_analysis(company_id, 'sales', opportunities)
        
        # Update company status
        company.status = 'analyzed'
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': results
        })
        
    except Exception as e:
        logger.error(f"Error analyzing company: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/company-analysis/<int:company_id>', methods=['POST'])
@login_required
def company_analysis(company_id):
    """Run company analysis only."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        ai_service = get_ai_service()
        company_data = company.to_dict(include_relations=True)
        
        result = ai_service.analyze_company(company_data)
        
        if 'error' not in result:
            _save_analysis(company_id, 'company', result)
            db.session.commit()
        
        return jsonify({'success': True, 'data': result})
        
    except Exception as e:
        logger.error(f"Error in company analysis: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/product-analysis/<int:company_id>', methods=['POST'])
@login_required
def product_analysis(company_id):
    """Run product analysis only."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        ai_service = get_ai_service()
        company_data = company.to_dict(include_relations=True)
        
        result = ai_service.analyze_products(company_data)
        
        if 'error' not in result:
            _save_analysis(company_id, 'product', result)
            db.session.commit()
        
        return jsonify({'success': True, 'data': result})
        
    except Exception as e:
        logger.error(f"Error in product analysis: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/intelligence/<int:company_id>', methods=['POST'])
@login_required
def export_intelligence(company_id):
    """Generate export/import intelligence."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        ai_service = get_ai_service()
        company_data = company.to_dict(include_relations=True)
        
        result = ai_service.generate_export_intelligence(company_data)
        
        if 'error' not in result:
            _save_analysis(company_id, 'intelligence', result)
            db.session.commit()
        
        return jsonify({'success': True, 'data': result})
        
    except Exception as e:
        logger.error(f"Error generating intelligence: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/sales-opportunities/<int:company_id>', methods=['POST'])
@login_required
def sales_opportunities(company_id):
    """Generate AI sales opportunities."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        ai_service = get_ai_service()
        company_data = company.to_dict(include_relations=True)
        
        result = ai_service.generate_sales_opportunities(company_data)
        
        if 'error' not in result:
            _save_analysis(company_id, 'sales', result)
            db.session.commit()
        
        return jsonify({'success': True, 'data': result})
        
    except Exception as e:
        logger.error(f"Error generating sales opportunities: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/competitor-analysis/<int:company_id>', methods=['POST'])
@login_required
def competitor_analysis(company_id):
    """Generate competitor analysis."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        ai_service = get_ai_service()
        company_data = company.to_dict(include_relations=True)
        
        result = ai_service.generate_competitor_analysis(company_data)
        
        if 'error' not in result:
            _save_analysis(company_id, 'competitor', result)
            db.session.commit()
        
        return jsonify({'success': True, 'data': result})
        
    except Exception as e:
        logger.error(f"Error generating competitor analysis: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/custom-prompt/<int:company_id>', methods=['POST'])
@login_required
def custom_prompt(company_id):
    """Process custom AI prompt."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        data = request.get_json()
        prompt_text = data.get('prompt')
        
        if not prompt_text:
            return jsonify({'success': False, 'error': 'Prompt is required'}), 400
        
        ai_service = get_ai_service()
        company_data = company.to_dict(include_relations=True)
        
        response = ai_service.custom_prompt(company_data, prompt_text)
        
        # Save to history
        custom_prompt = CustomPrompt(
            company_id=company_id,
            prompt=prompt_text,
            response=response
        )
        db.session.add(custom_prompt)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'prompt': prompt_text,
                'response': response,
                'id': custom_prompt.id
            }
        })
        
    except Exception as e:
        logger.error(f"Error processing custom prompt: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/custom-prompt/<int:company_id>/history', methods=['GET'])
@login_required
def custom_prompt_history(company_id):
    """Get custom prompt history for a company."""
    try:
        prompts = CustomPrompt.query.filter_by(company_id=company_id)\
            .order_by(CustomPrompt.created_at.desc()).limit(50).all()
        
        return jsonify({
            'success': True,
            'data': [p.to_dict() for p in prompts]
        })
        
    except Exception as e:
        logger.error(f"Error getting prompt history: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/connection-test', methods=['GET'])
@login_required
def test_connection():
    """Test AI service connection."""
    try:
        ai_service = get_ai_service()
        is_connected = ai_service.check_connection()
        
        return jsonify({
            'success': True,
            'data': {
                'connected': is_connected,
                'model': current_app.config.get('OLLAMA_MODEL', 'qwen3'),
                'url': current_app.config.get('OLLAMA_URL', 'http://localhost:11434')
            }
        })
        
    except Exception as e:
        logger.error(f"Error testing AI connection: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@ai_bp.route('/analysis/<int:company_id>', methods=['GET'])
@login_required
def get_analysis(company_id):
    """Get existing analysis for a company."""
    try:
        analyses = AIAnalysis.query.filter_by(company_id=company_id).all()
        
        return jsonify({
            'success': True,
            'data': [a.to_dict() for a in analyses]
        })
        
    except Exception as e:
        logger.error(f"Error getting analysis: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

def _save_analysis(company_id, analysis_type, analysis_data):
    """Save AI analysis to database."""
    # Create summary text from analysis
    summary = _create_summary(analysis_type, analysis_data)
    
    analysis = AIAnalysis(
        company_id=company_id,
        analysis_type=analysis_type,
        analysis_data=analysis_data,
        summary=summary
    )
    db.session.add(analysis)

def _create_summary(analysis_type, data):
    """Create a text summary from analysis data."""
    if analysis_type == 'company':
        return f"Industry: {data.get('industry', 'N/A')}. Type: {data.get('company_type', 'N/A')}. Model: {data.get('business_model', 'N/A')}"
    elif analysis_type == 'product':
        products = data.get('products', [])
        return f"Analyzed {len(products)} products"
    elif analysis_type == 'intelligence':
        exports = data.get('products_exported', [])
        return f"Export markets: {', '.join(exports[:5]) if exports else 'Not specified'}"
    elif analysis_type == 'sales':
        opportunities = data.get('opportunities', [])
        top = [o.get('opportunity') for o in opportunities[:3] if isinstance(o, dict)]
        return f"Top opportunities: {', '.join(top) if top else 'None identified'}"
    elif analysis_type == 'competitor':
        competitors = data.get('likely_competitors', [])
        return f"Identified competitors: {', '.join(competitors[:3]) if competitors else 'None identified'}"
    return str(data)[:500]
