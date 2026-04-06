import base64
from datetime import UTC, datetime
from io import BytesIO
from uuid import uuid4

from flask import Blueprint, jsonify, render_template, request, send_file

from psytests_app.services.chart_service import build_chart_image
from psytests_app.services.validation_service import ValidationError, parse_chart_request

chart_bp = Blueprint('chart', __name__)
_chart_store: dict[str, tuple[bytes, str]] = {}
_MAX_STORED_CHARTS = 20


def _remember_chart(chart_bytes: bytes) -> tuple[str, str]:
    chart_id = uuid4().hex
    file_stamp = datetime.now(UTC).strftime('%Y%m%d-%H%M%S')
    filename = f'psytests-chart-{file_stamp}.png'
    _chart_store[chart_id] = (chart_bytes, filename)

    # Simple eviction strategy to avoid unbounded memory usage.
    while len(_chart_store) > _MAX_STORED_CHARTS:
        oldest_key = next(iter(_chart_store))
        _chart_store.pop(oldest_key, None)

    return chart_id, filename


@chart_bp.get('/')
def index() -> str:
    return render_template('index.html')


@chart_bp.post('/api/chart')
def create_chart():
    try:
        payload = parse_chart_request(request.get_json(silent=True))
    except ValidationError as exc:
        return jsonify({'error': str(exc)}), 400

    chart_bytes = build_chart_image(payload)
    chart_id, filename = _remember_chart(chart_bytes)
    chart_base64 = base64.b64encode(chart_bytes).decode('ascii')

    return jsonify(
        {
            'imageDataUrl': f'data:image/png;base64,{chart_base64}',
            'downloadUrl': f'/download/{chart_id}',
            'filename': filename,
        }
    )


@chart_bp.get('/download/<chart_id>')
def download_chart(chart_id: str):
    chart_data = _chart_store.get(chart_id)
    if chart_data is None:
        return jsonify({'error': 'Chart not found or expired.'}), 404

    chart_bytes, filename = chart_data
    return send_file(
        BytesIO(chart_bytes),
        mimetype='image/png',
        as_attachment=True,
        download_name=filename,
    )