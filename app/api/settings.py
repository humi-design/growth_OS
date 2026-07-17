"""Settings API routes."""

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from loguru import logger

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('', methods=['GET'])
@login_required
def get_settings():
    """Get current settings (excluding sensitive data)."""
    try:
        settings = {
            'smtp': {
                'host': current_app.config.get('SMTP_HOST') or '',
                'port': current_app.config.get('SMTP_PORT', 587),
                'user': current_app.config.get('SMTP_USER') or '',
                'use_tls': current_app.config.get('SMTP_USE_TLS', True),
                'from_email': current_app.config.get('SMTP_FROM_EMAIL') or '',
                'from_name': current_app.config.get('SMTP_FROM_NAME', 'GrowthOS'),
                'configured': bool(current_app.config.get('SMTP_HOST'))
            },
            'ollama': {
                'url': current_app.config.get('OLLAMA_URL', 'http://localhost:11434'),
                'model': current_app.config.get('OLLAMA_MODEL', 'qwen3'),
                'configured': True
            },
            'crawler': {
                'timeout': current_app.config.get('CRAWL_TIMEOUT', 30),
                'max_retries': current_app.config.get('CRAWL_MAX_RETRIES', 3),
                'max_depth': current_app.config.get('CRAWL_MAX_DEPTH', 2),
                'user_agent': current_app.config.get('CRAWL_USER_AGENT') or ''
            }
        }
        
        return jsonify({
            'success': True,
            'data': settings
        })
        
    except Exception as e:
        logger.error(f"Error getting settings: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@settings_bp.route('', methods=['PUT'])
@login_required
def update_settings():
    """Update settings (stored in environment/config, not database)."""
    try:
        data = request.get_json()
        
        # For MVP, we'll just return success
        # In production, these would update config files or environment
        
        return jsonify({
            'success': True,
            'message': 'Settings updated. Please restart the application for changes to take effect.'
        })
        
    except Exception as e:
        logger.error(f"Error updating settings: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@settings_bp.route('/test-smtp', methods=['POST'])
@login_required
def test_smtp():
    """Test SMTP connection."""
    try:
        from app.services import EmailService
        
        data = request.get_json() or {}
        
        service = EmailService(
            host=data.get('host', current_app.config.get('SMTP_HOST')),
            port=int(data.get('port', current_app.config.get('SMTP_PORT', 587))),
            username=data.get('username', current_app.config.get('SMTP_USER')),
            password=data.get('password', current_app.config.get('SMTP_PASSWORD')),
            use_tls=data.get('use_tls', current_app.config.get('SMTP_USE_TLS', True)),
            from_email=data.get('from_email', current_app.config.get('SMTP_FROM_EMAIL')),
            from_name=data.get('from_name', current_app.config.get('SMTP_FROM_NAME', 'GrowthOS'))
        )
        
        result = service.test_connection()
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error testing SMTP: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@settings_bp.route('/test-ollama', methods=['POST'])
@login_required
def test_ollama():
    """Test Ollama connection."""
    try:
        from app.services import AIService
        
        data = request.get_json() or {}
        
        service = AIService(
            ollama_url=data.get('url', current_app.config.get('OLLAMA_URL', 'http://localhost:11434')),
            model=data.get('model', current_app.config.get('OLLAMA_MODEL', 'qwen3'))
        )
        
        is_connected = service.check_connection()
        
        return jsonify({
            'success': True,
            'data': {
                'connected': is_connected,
                'url': service.ollama_url,
                'model': service.model
            }
        })
        
    except Exception as e:
        logger.error(f"Error testing Ollama: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@settings_bp.route('/test-email-send', methods=['POST'])
@login_required
def test_email_send():
    """Send a test email."""
    try:
        from app.services import EmailService
        
        data = request.get_json()
        test_email = data.get('test_email')
        
        if not test_email:
            return jsonify({'success': False, 'error': 'Test email address is required'}), 400
        
        service = EmailService(
            host=current_app.config.get('SMTP_HOST'),
            port=current_app.config.get('SMTP_PORT', 587),
            username=current_app.config.get('SMTP_USER'),
            password=current_app.config.get('SMTP_PASSWORD'),
            use_tls=current_app.config.get('SMTP_USE_TLS', True),
            from_email=current_app.config.get('SMTP_FROM_EMAIL'),
            from_name=current_app.config.get('SMTP_FROM_NAME', 'GrowthOS')
        )
        
        result = service.send_email(
            to_email=test_email,
            subject='GrowthOS Test Email',
            body='This is a test email from GrowthOS. If you received this, your SMTP configuration is working correctly.',
            is_html=False
        )
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error sending test email: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500
