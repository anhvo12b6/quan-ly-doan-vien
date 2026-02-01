"""
Flask Application Factory
Khởi tạo và cấu hình ứng dụng Flask
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from config import config

# Khởi tạo extensions
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
bcrypt = Bcrypt()


def create_app(config_name='default'):
    """
    Application Factory Pattern
    Tạo và cấu hình Flask application
    
    Args:
        config_name: Tên config (development, production, testing)
    
    Returns:
        Flask app instance
    """
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Override database path với đường dẫn tuyệt đối
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(project_root, 'doan_vien.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    
    print(f"📁 Database path: {db_path}")
    print(f"📁 Database exists: {os.path.exists(db_path)}")
    
    # Initialize extensions với app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    # Cấu hình Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Vui lòng đăng nhập để truy cập trang này.'
    login_manager.login_message_category = 'info'
    
    # Import models (để Flask-Migrate nhận diện)
    from app import models
    
    # Create database tables if they don't exist
    with app.app_context():
        try:
            db.create_all()
            print("✅ Database tables created/verified")
        except Exception as e:
            print(f"❌ Error creating database: {e}")
    
    # Register blueprints
    from app.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    from app.chi_doan import bp as chi_doan_bp
    app.register_blueprint(chi_doan_bp, url_prefix='/chi-doan')
    
    from app.doan_vien import bp as doan_vien_bp
    app.register_blueprint(doan_vien_bp, url_prefix='/doan-vien')
    
    from app.hoat_dong import bp as hoat_dong_bp
    app.register_blueprint(hoat_dong_bp, url_prefix='/hoat-dong')
    
    from app.danh_gia import bp as danh_gia_bp
    app.register_blueprint(danh_gia_bp, url_prefix='/danh-gia')
    
    from app.bao_cao import bp as bao_cao_bp
    app.register_blueprint(bao_cao_bp, url_prefix='/bao-cao')
    
    from app.chatbot import bp as chatbot_bp
    app.register_blueprint(chatbot_bp, url_prefix='/chatbot')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        from flask import render_template
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    return app
