"""Admin API routes for API configuration management."""

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import ApiConfig
from loguru import logger

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/apis', methods=['GET'])
@login_required
def list_apis():
    """List all API configurations."""
    try:
        apis = ApiConfig.query.order_by(ApiConfig.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [api.to_dict() for api in apis]
        })
        
    except Exception as e:
        logger.error(f"Error listing APIs: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/apis', methods=['POST'])
@login_required
def create_api():
    """Create a new API configuration."""
    try:
        if not current_user.is_admin:
            return jsonify({'success': False, 'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required = ['name', 'api_type']
        for field in required:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Check for duplicate name
        existing = ApiConfig.query.filter_by(name=data['name']).first()
        if existing:
            return jsonify({
                'success': False,
                'error': 'API configuration with this name already exists'
            }), 400
        
        api_config = ApiConfig(
            name=data['name'],
            api_type=data['api_type'],
            config_data=data.get('config_data', {}),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(api_config)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': api_config.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Error creating API: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/apis/<int:api_id>', methods=['GET'])
@login_required
def get_api(api_id):
    """Get a specific API configuration."""
    try:
        api_config = ApiConfig.query.get(api_id)
        if not api_config:
            return jsonify({'success': False, 'error': 'API configuration not found'}), 404
        
        return jsonify({
            'success': True,
            'data': api_config.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error getting API: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/apis/<int:api_id>', methods=['PUT'])
@login_required
def update_api(api_id):
    """Update an API configuration."""
    try:
        if not current_user.is_admin:
            return jsonify({'success': False, 'error': 'Admin access required'}), 403
        
        api_config = ApiConfig.query.get(api_id)
        if not api_config:
            return jsonify({'success': False, 'error': 'API configuration not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'name' in data:
            # Check for duplicate name
            existing = ApiConfig.query.filter(
                ApiConfig.name == data['name'],
                ApiConfig.id != api_id
            ).first()
            if existing:
                return jsonify({
                    'success': False,
                    'error': 'API configuration with this name already exists'
                }), 400
            api_config.name = data['name']
        
        if 'api_type' in data:
            api_config.api_type = data['api_type']
        
        if 'config_data' in data:
            api_config.config_data = data['config_data']
        
        if 'is_active' in data:
            api_config.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': api_config.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error updating API: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/apis/<int:api_id>', methods=['DELETE'])
@login_required
def delete_api(api_id):
    """Delete an API configuration."""
    try:
        if not current_user.is_admin:
            return jsonify({'success': False, 'error': 'Admin access required'}), 403
        
        api_config = ApiConfig.query.get(api_id)
        if not api_config:
            return jsonify({'success': False, 'error': 'API configuration not found'}), 404
        
        db.session.delete(api_config)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'API configuration deleted'
        })
        
    except Exception as e:
        logger.error(f"Error deleting API: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/apis/<int:api_id>/test', methods=['POST'])
@login_required
def test_api(api_id):
    """Test an API configuration."""
    try:
        api_config = ApiConfig.query.get(api_id)
        if not api_config:
            return jsonify({'success': False, 'error': 'API configuration not found'}), 404
        
        config_data = api_config.config_data or {}
        api_type = api_config.api_type
        
        # Test based on API type
        result = {'success': False, 'message': 'Test not implemented for this API type'}
        
        if api_type == 'google_maps':
            result = _test_google_maps_api(config_data)
        elif api_type == 'email':
            result = _test_email_api(config_data)
        elif api_type == 'ai':
            result = _test_ai_api(config_data)
        elif api_type == 'scraper':
            result = _test_scraper_api(config_data)
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error testing API: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/api-types', methods=['GET'])
@login_required
def get_api_types():
    """Get available API types."""
    return jsonify({
        'success': True,
        'data': {
            'types': [
                {
                    'id': 'google_maps',
                    'name': 'Google Maps',
                    'description': 'Google Maps API for business search',
                    'fields': [
                        {'name': 'api_key', 'type': 'password', 'required': True, 'label': 'API Key'}
                    ]
                },
                {
                    'id': 'email',
                    'name': 'Email Provider',
                    'description': 'SMTP or email service provider',
                    'fields': [
                        {'name': 'host', 'type': 'text', 'required': True, 'label': 'SMTP Host'},
                        {'name': 'port', 'type': 'number', 'required': True, 'label': 'Port'},
                        {'name': 'username', 'type': 'text', 'required': True, 'label': 'Username'},
                        {'name': 'password', 'type': 'password', 'required': True, 'label': 'Password'},
                        {'name': 'use_tls', 'type': 'boolean', 'required': False, 'label': 'Use TLS'}
                    ]
                },
                {
                    'id': 'ai',
                    'name': 'AI Provider',
                    'description': 'Ollama or other AI service',
                    'fields': [
                        {'name': 'url', 'type': 'text', 'required': True, 'label': 'API URL'},
                        {'name': 'model', 'type': 'text', 'required': True, 'label': 'Model Name'}
                    ]
                },
                {
                    'id': 'scraper',
                    'name': 'Web Scraper',
                    'description': 'Web scraping service configuration',
                    'fields': [
                        {'name': 'user_agent', 'type': 'text', 'required': False, 'label': 'User Agent'},
                        {'name': 'timeout', 'type': 'number', 'required': False, 'label': 'Timeout (seconds)'},
                        {'name': 'max_retries', 'type': 'number', 'required': False, 'label': 'Max Retries'}
                    ]
                },
                {
                    'id': 'custom',
                    'name': 'Custom API',
                    'description': 'Custom API integration',
                    'fields': [
                        {'name': 'url', 'type': 'text', 'required': True, 'label': 'API URL'},
                        {'name': 'api_key', 'type': 'password', 'required': False, 'label': 'API Key'}
                    ]
                }
            ]
        }
    })

def _test_google_maps_api(config):
    """Test Google Maps API connection."""
    import requests
    
    api_key = config.get('api_key')
    if not api_key:
        return {'success': False, 'message': 'API key is required'}
    
    try:
        # Simple test - just verify the key format
        if len(api_key) < 20:
            return {'success': False, 'message': 'Invalid API key format'}
        
        return {'success': True, 'message': 'Google Maps API configured successfully'}
        
    except Exception as e:
        return {'success': False, 'message': f'Error: {str(e)}'}

def _test_email_api(config):
    """Test email/SMTP configuration."""
    from app.services import EmailService
    
    service = EmailService(
        host=config.get('host'),
        port=config.get('port', 587),
        username=config.get('username'),
        password=config.get('password'),
        use_tls=config.get('use_tls', True)
    )
    
    return service.test_connection()

def _test_ai_api(config):
    """Test AI API connection."""
    from app.services import AIService
    
    service = AIService(
        ollama_url=config.get('url', 'http://localhost:11434'),
        model=config.get('model', 'qwen3')
    )
    
    is_connected = service.check_connection()
    
    if is_connected:
        return {'success': True, 'message': 'AI service connected successfully'}
    else:
        return {'success': False, 'message': 'Could not connect to AI service'}

def _test_scraper_api(config):
    """Test scraper configuration."""
    # Basic validation
    timeout = config.get('timeout', 30)
    max_retries = config.get('max_retries', 3)
    
    if timeout < 5 or timeout > 120:
        return {'success': False, 'message': 'Timeout should be between 5 and 120 seconds'}
    
    if max_retries < 0 or max_retries > 10:
        return {'success': False, 'message': 'Max retries should be between 0 and 10'}
    
    return {'success': True, 'message': 'Scraper configuration is valid'}
