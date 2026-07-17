"""Emails API routes."""

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required
from datetime import datetime
from app import db
from app.models import Company, Contact, Email
from app.services import AIService, EmailService
from loguru import logger

emails_bp = Blueprint('emails', __name__)

def get_ai_service():
    """Get AI service instance."""
    return AIService(
        ollama_url=current_app.config.get('OLLAMA_URL', 'http://localhost:11434'),
        model=current_app.config.get('OLLAMA_MODEL', 'qwen3')
    )

def get_email_service():
    """Get email service instance."""
    return EmailService(
        host=current_app.config.get('SMTP_HOST'),
        port=current_app.config.get('SMTP_PORT', 587),
        username=current_app.config.get('SMTP_USER'),
        password=current_app.config.get('SMTP_PASSWORD'),
        use_tls=current_app.config.get('SMTP_USE_TLS', True),
        from_email=current_app.config.get('SMTP_FROM_EMAIL'),
        from_name=current_app.config.get('SMTP_FROM_NAME', 'GrowthOS')
    )

@emails_bp.route('/generate/<int:company_id>', methods=['POST'])
@login_required
def generate_email(company_id):
    """Generate outreach email for a company."""
    try:
        company = Company.query.get(company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        data = request.get_json() or {}
        observation = data.get('observation')
        
        ai_service = get_ai_service()
        company_data = company.to_dict(include_relations=True)
        
        # Generate main email
        email_content = ai_service.generate_personalized_email(company_data, observation)
        
        if 'error' in email_content:
            return jsonify({'success': False, 'error': email_content['error']}), 500
        
        # Generate follow-ups
        followups = ai_service.generate_followup_emails(company_data)
        
        # Save to database
        outreach_email = Email(
            company_id=company_id,
            email_type='outreach',
            subject=email_content.get('subject', ''),
            body=email_content.get('body', ''),
            status='draft'
        )
        db.session.add(outreach_email)
        
        # Save follow-ups
        if 'followup_1' in followups:
            followup1 = Email(
                company_id=company_id,
                email_type='followup_1',
                subject=followups['followup_1'].get('subject', ''),
                body=followups['followup_1'].get('body', ''),
                status='draft'
            )
            db.session.add(followup1)
        
        if 'followup_2' in followups:
            followup2 = Email(
                company_id=company_id,
                email_type='followup_2',
                subject=followups['followup_2'].get('subject', ''),
                body=followups['followup_2'].get('body', ''),
                status='draft'
            )
            db.session.add(followup2)
        
        if 'followup_3' in followups:
            followup3 = Email(
                company_id=company_id,
                email_type='followup_3',
                subject=followups['followup_3'].get('subject', ''),
                body=followups['followup_3'].get('body', ''),
                status='draft'
            )
            db.session.add(followup3)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': {
                'outreach': email_content,
                'followups': followups,
                'email_ids': {
                    'outreach': outreach_email.id,
                    'followup_1': followup1.id if 'followup_1' in followups else None,
                    'followup_2': followup2.id if 'followup_2' in followups else None,
                    'followup_3': followup3.id if 'followup_3' in followups else None
                }
            }
        })
        
    except Exception as e:
        logger.error(f"Error generating email: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@emails_bp.route('/send/<int:email_id>', methods=['POST'])
@login_required
def send_email(email_id):
    """Send an email via SMTP."""
    try:
        email_record = Email.query.get(email_id)
        if not email_record:
            return jsonify({'success': False, 'error': 'Email not found'}), 404
        
        # Get recipient email
        company = Company.query.get(email_record.company_id)
        if not company:
            return jsonify({'success': False, 'error': 'Company not found'}), 404
        
        # Get primary contact or first contact
        contact = Contact.query.filter_by(company_id=company.id, is_primary=True).first()
        if not contact:
            contact = Contact.query.filter_by(company_id=company.id).first()
        
        if not contact:
            return jsonify({'success': False, 'error': 'No email address found for this company'}), 400
        
        # Send email
        email_service = get_email_service()
        result = email_service.send_company_outreach_email(
            to_email=contact.email,
            email_data={
                'subject': email_record.subject,
                'body': email_record.body
            },
            company_name=company.name
        )
        
        if result['success']:
            email_record.status = 'sent'
            email_record.sent_at = datetime.utcnow()
            email_record.sent_via = 'smtp'
            company.status = 'emailed'
            db.session.commit()
            
            return jsonify({
                'success': True,
                'data': {
                    'sent_to': contact.email,
                    'sent_at': email_record.sent_at.isoformat()
                }
            })
        else:
            email_record.status = 'failed'
            email_record.error_message = result['message']
            db.session.commit()
            
            return jsonify({
                'success': False,
                'error': result['message']
            }), 500
            
    except Exception as e:
        logger.error(f"Error sending email: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@emails_bp.route('/<int:company_id>', methods=['GET'])
@login_required
def get_company_emails(company_id):
    """Get all emails for a company."""
    try:
        emails = Email.query.filter_by(company_id=company_id)\
            .order_by(Email.created_at.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [e.to_dict() for e in emails]
        })
        
    except Exception as e:
        logger.error(f"Error getting emails: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@emails_bp.route('/<int:email_id>', methods=['PUT'])
@login_required
def update_email(email_id):
    """Update an email (edit subject or body)."""
    try:
        email_record = Email.query.get(email_id)
        if not email_record:
            return jsonify({'success': False, 'error': 'Email not found'}), 404
        
        data = request.get_json()
        
        if 'subject' in data:
            email_record.subject = data['subject']
        if 'body' in data:
            email_record.body = data['body']
        
        # Reset status to draft if editing
        if email_record.status in ['sent', 'failed']:
            email_record.status = 'draft'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': email_record.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error updating email: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@emails_bp.route('/<int:email_id>/regenerate', methods=['POST'])
@login_required
def regenerate_email(email_id):
    """Regenerate an email with modifications."""
    try:
        email_record = Email.query.get(email_id)
        if not email_record:
            return jsonify({'success': False, 'error': 'Email not found'}), 404
        
        data = request.get_json() or {}
        style = data.get('style', 'default')  # default, shorter, more_professional
        
        company = Company.query.get(email_record.company_id)
        ai_service = get_ai_service()
        company_data = company.to_dict(include_relations=True)
        
        # Regenerate with style modification
        prompt_modifier = ""
        if style == 'shorter':
            prompt_modifier = "Make the email much shorter, around 50-60 words."
        elif style == 'more_professional':
            prompt_modifier = "Make the tone more formal and professional."
        
        prompt = f"Regenerate the following email with these modifications: {prompt_modifier}\n\nOriginal: {email_record.body}"
        
        response = ai_service.custom_prompt(company_data, prompt)
        
        # Update the email
        email_record.body = response
        email_record.status = 'draft'
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': email_record.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Error regenerating email: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@emails_bp.route('/send-batch', methods=['POST'])
@login_required
def send_batch_emails():
    """Send multiple emails at once."""
    try:
        data = request.get_json()
        email_ids = data.get('email_ids', [])
        
        results = {
            'total': len(email_ids),
            'successful': 0,
            'failed': 0,
            'details': []
        }
        
        email_service = get_email_service()
        
        for email_id in email_ids:
            email_record = Email.query.get(email_id)
            if not email_record or email_record.status == 'sent':
                continue
            
            company = Company.query.get(email_record.company_id)
            contact = Contact.query.filter_by(company_id=company.id, is_primary=True).first()
            if not contact:
                contact = Contact.query.filter_by(company_id=company.id).first()
            
            if not contact:
                results['failed'] += 1
                results['details'].append({
                    'email_id': email_id,
                    'error': 'No recipient'
                })
                continue
            
            result = email_service.send_company_outreach_email(
                to_email=contact.email,
                email_data={
                    'subject': email_record.subject,
                    'body': email_record.body
                },
                company_name=company.name
            )
            
            if result['success']:
                email_record.status = 'sent'
                email_record.sent_at = datetime.utcnow()
                email_record.sent_via = 'smtp'
                results['successful'] += 1
            else:
                email_record.status = 'failed'
                email_record.error_message = result['message']
                results['failed'] += 1
            
            results['details'].append({
                'email_id': email_id,
                'to': contact.email,
                'result': result
            })
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': results
        })
        
    except Exception as e:
        logger.error(f"Error sending batch emails: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
