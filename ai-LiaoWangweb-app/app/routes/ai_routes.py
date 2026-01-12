from flask import Blueprint, jsonify, request

ai_bp = Blueprint('ai', __name__)

def get_ai_service():
    from app.services.ai_service import AIService
    return AIService()

@ai_bp.route('/generate', methods=['POST'])
def generate_response():
    data = request.json
    prompt = data.get('prompt', '')
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    try:
        ai_service = get_ai_service()
        response = ai_service.generate_response(prompt)
        return jsonify({'response': response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/status')
def get_ai_status():
    try:
        ai_service = get_ai_service()
        status = ai_service.get_status()
        return jsonify(status)
    except Exception as e:
        return jsonify({'error': str(e)}), 500