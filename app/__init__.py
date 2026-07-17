"""GrowthOS - AI-Powered B2B Lead Generation Platform"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv
import os
import yaml
from loguru import logger

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

def load_config():
    """Load application configuration from YAML."""
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.yaml')
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    return {}

def create_app(config_override=None):
    """Application factory pattern."""
    load_dotenv()
    
    app = Flask(__name__)
    
    # Load configuration
    app_config = load_config()
    
    # Flask configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['FLASK_ENV'] = os.getenv('FLASK_ENV', 'development')
    app.config['DEBUG'] = app.config['FLASK_ENV'] == 'development'
    
    # Database configuration
    db_host = os.getenv('DB_HOST', '')
    db_port = os.getenv('DB_PORT', '3306')
    db_name = os.getenv('DB_NAME', 'growth_os')
    db_user = os.getenv('DB_USER', 'root')
    db_password = os.getenv('DB_PASSWORD', '')
    
    # Use SQLite if MySQL is not configured
    if db_host:
        app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'
    else:
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///growth_os.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    # Only use pool options for MySQL
    if db_host:
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'pool_size': app_config.get('database', {}).get('pool_size', 10),
            'pool_recycle': app_config.get('database', {}).get('pool_recycle', 3600),
            'echo': app_config.get('database', {}).get('echo', False)
        }
    
    # Ollama configuration
    app.config['OLLAMA_URL'] = os.getenv('OLLAMA_URL', 'http://localhost:11434')
    app.config['OLLAMA_MODEL'] = os.getenv('OLLAMA_MODEL', 'qwen3')
    
    # SMTP configuration
    app.config['SMTP_HOST'] = os.getenv('SMTP_HOST', '')
    app.config['SMTP_PORT'] = int(os.getenv('SMTP_PORT', '587'))
    app.config['SMTP_USER'] = os.getenv('SMTP_USER', '')
    app.config['SMTP_PASSWORD'] = os.getenv('SMTP_PASSWORD', '')
    app.config['SMTP_USE_TLS'] = os.getenv('SMTP_USE_TLS', 'true').lower() == 'true'
    app.config['SMTP_FROM_EMAIL'] = os.getenv('SMTP_FROM_EMAIL', '')
    app.config['SMTP_FROM_NAME'] = os.getenv('SMTP_FROM_NAME', 'GrowthOS')
    
    # Crawler configuration
    app.config['CRAWL_TIMEOUT'] = int(os.getenv('CRAWL_TIMEOUT', '30'))
    app.config['CRAWL_MAX_RETRIES'] = int(os.getenv('CRAWL_MAX_RETRIES', '3'))
    app.config['CRAWL_MAX_DEPTH'] = int(os.getenv('CRAWL_MAX_DEPTH', '2'))
    app.config['CRAWL_USER_AGENT'] = os.getenv('CRAWL_USER_AGENT', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    # Google Maps API key
    app.config['GOOGLE_MAPS_API_KEY'] = os.getenv('GOOGLE_MAPS_API_KEY', '')
    
    # Store full config
    app.config['APP_CONFIG'] = app_config
    
    # Apply config overrides
    if config_override:
        app.config.update(config_override)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    # Setup logging
    setup_logging(app)
    
    # Register blueprints
    from app.api.companies import companies_bp
    from app.api.leads import leads_bp
    from app.api.ai import ai_bp
    from app.api.emails import emails_bp
    from app.api.export import export_bp
    from app.api.admin import admin_bp
    from app.api.settings import settings_bp
    from app.api.auth import auth_bp
    
    app.register_blueprint(companies_bp, url_prefix='/api/companies')
    app.register_blueprint(leads_bp, url_prefix='/api/leads')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')
    app.register_blueprint(emails_bp, url_prefix='/api/emails')
    app.register_blueprint(export_bp, url_prefix='/api/export')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(settings_bp, url_prefix='/api/settings')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    
    # Register main routes
    register_main_routes(app)
    
    # Register error handlers
    from app.errors.handlers import register_error_handlers
    register_error_handlers(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        # Create default admin user if not exists
        create_default_user()
    
    logger.info("GrowthOS application initialized successfully")
    
    return app

def setup_logging(app):
    """Configure Loguru logging."""
    # Remove default handler
    logger.remove()
    
    # Add console handler
    logger.add(
        sink=lambda msg: print(msg),
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level="DEBUG" if app.config['DEBUG'] else "INFO"
    )
    
    # Add file handler for production
    if not app.config['DEBUG']:
        logger.add(
            sink="logs/app.log",
            rotation="10 MB",
            retention="30 days",
            level="INFO"
        )

def register_main_routes(app):
    """Register main application routes."""
    from flask import render_template, redirect, url_for
    from flask_login import login_required
    
    @app.route('/')
    @login_required
    def index():
        return redirect(url_for('dashboard'))
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        return render_template('dashboard.html')
    
    @app.route('/leads/search')
    @login_required
    def leads_search():
        return render_template('leads/search.html')
    
    @app.route('/companies')
    @login_required
    def companies_list():
        return render_template('companies/list.html')
    
    @app.route('/companies/<int:company_id>')
    @login_required
    def company_detail(company_id):
        return render_template('companies/detail.html', company_id=company_id)
    
    @app.route('/ai/analysis/<int:company_id>')
    @login_required
    def ai_analysis(company_id):
        return render_template('ai/analysis.html', company_id=company_id)
    
    @app.route('/ai/email-generator/<int:company_id>')
    @login_required
    def email_generator(company_id):
        return render_template('ai/email_generator.html', company_id=company_id)
    
    @app.route('/ai/intelligence/<int:company_id>')
    @login_required
    def intelligence(company_id):
        return render_template('ai/intelligence.html', company_id=company_id)
    
    @app.route('/ai/custom-prompt/<int:company_id>')
    @login_required
    def custom_prompt(company_id):
        return render_template('ai/custom_prompt.html', company_id=company_id)
    
    @app.route('/export')
    @login_required
    def export_index():
        return render_template('export/index.html')
    
    @app.route('/settings')
    @login_required
    def settings_index():
        return render_template('settings/index.html')
    
    @app.route('/settings/api-config')
    @login_required
    def api_config():
        return render_template('settings/api_config.html')

def create_default_user():
    """Create a default admin user if none exists."""
    from app.models.user import User
    from werkzeug.security import generate_password_hash
    
    if User.query.count() == 0:
        admin = User(
            username='admin',
            email='admin@growthos.com',
            password_hash=generate_password_hash('admin123'),
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        logger.info("Default admin user created (username: admin, password: admin123)")

# User loader for Flask-Login
from app.models.user import User

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
