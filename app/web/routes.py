import os
from flask import Blueprint, render_template, request, jsonify, send_file, current_app
from app.database import (
    get_all_bots, get_bot, create_bot, delete_bot,
    get_results, get_logs
)
from app.bots import orchestrator
from app.services.export_service import ExportService

web_bp = Blueprint('web', __name__)
export_service = ExportService()


def _api_configured():
    key = os.environ.get('GOOGLE_MAPS_API_KEY', '')
    return bool(key and key != 'your_google_maps_api_key_here')


@web_bp.route('/')
def index():
    return render_template('index.html')


@web_bp.route('/dashboard')
def dashboard():
    bots = get_all_bots()
    return render_template('dashboard.html', bots=bots, api_configured=_api_configured())


@web_bp.route('/create-bot', methods=['GET', 'POST'])
def create_bot_route():
    if request.method == 'POST':
        data = request.get_json() or request.form
        name = (data.get('name') or '').strip()
        if not name:
            return jsonify({'success': False, 'error': 'Bot name is required'}), 400
        workflow_type = data.get('workflow_type', 'google_maps_scraper')
        config = {
            'query': data.get('query', 'restaurants'),
            'location': data.get('location', 'New York'),
            'max_results': int(data.get('max_results', 20)),
            'filter_no_website': str(data.get('filter_no_website', 'false')).lower() in ('true', 'on', '1'),
        }
        bot_id = create_bot(name, workflow_type, config)
        return jsonify({'success': True, 'bot_id': bot_id})
    return render_template('create_bot.html')


@web_bp.route('/api/bots/<int:bot_id>/run', methods=['POST'])
def run_bot(bot_id):
    try:
        results = orchestrator.run_bot(bot_id)
        return jsonify({'success': True, 'results_count': len(results)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@web_bp.route('/api/bots/<int:bot_id>/results')
def get_results_route(bot_id):
    return jsonify({'results': get_results(bot_id)})


@web_bp.route('/api/bots/<int:bot_id>/export')
def export_results(bot_id):
    fmt = request.args.get('format', 'csv')
    if fmt not in ('csv', 'json', 'excel'):
        return jsonify({'error': 'Invalid format'}), 400
    results = get_results(bot_id)
    if not results:
        return jsonify({'error': 'No results to export'}), 404
    filepath = export_service.export(results, fmt)
    ext = 'xlsx' if fmt == 'excel' else fmt
    return send_file(filepath, as_attachment=True, download_name=f'bot_{bot_id}_results.{ext}')


@web_bp.route('/api/bots/<int:bot_id>/logs')
def get_logs_route(bot_id):
    return jsonify({'logs': get_logs(bot_id)})


@web_bp.route('/api/bots/<int:bot_id>', methods=['DELETE'])
def delete_bot_route(bot_id):
    bot = get_bot(bot_id)
    if not bot:
        return jsonify({'success': False, 'error': 'Not found'}), 404
    delete_bot(bot_id)
    return jsonify({'success': True})
