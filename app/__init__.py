from flask import Flask
from dotenv import load_dotenv
import os

load_dotenv()

def create_app():
    app = Flask(__name__, template_folder='web/templates', static_folder='web/static')
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['DATABASE'] = os.environ.get('DATABASE_PATH',
        os.path.join(os.path.dirname(os.path.dirname(__file__)), 'bot_platform.db'))
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs'), exist_ok=True)

    from app.web.routes import web_bp
    app.register_blueprint(web_bp)

    from app.database import init_db
    with app.app_context():
        init_db()

    return app
