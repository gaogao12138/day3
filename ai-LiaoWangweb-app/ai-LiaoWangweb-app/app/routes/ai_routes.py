from flask import Blueprint, jsonify, request, render_template
from app import db
from app.models import AIModel, TokenUsage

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

@ai_bp.route('/model-management')
def ai_model_management():
    return render_template('ai_model_management.html')

@ai_bp.route('/models', methods=['GET'])
def get_models():
    models = AIModel.query.all()
    return jsonify([{
        'id': model.id,
        'name': model.name,
        'api_url': model.api_url,
        'model_name': model.model_name,
        'system_prompt': model.system_prompt,
        'is_active': model.is_active,
        'created_at': model.created_at,
        'updated_at': model.updated_at
    } for model in models])

@ai_bp.route('/models', methods=['POST'])
def create_model():
    data = request.json
    new_model = AIModel(
        name=data.get('name'),
        api_url=data.get('api_url'),
        api_key=data.get('api_key'),
        model_name=data.get('model_name'),
        system_prompt=data.get('system_prompt'),
        is_active=data.get('is_active', True)
    )
    db.session.add(new_model)
    db.session.commit()
    return jsonify({'id': new_model.id, 'name': new_model.name}), 201

@ai_bp.route('/models/<int:model_id>', methods=['PUT'])
def update_model(model_id):
    model = AIModel.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    data = request.json
    model.name = data.get('name', model.name)
    model.api_url = data.get('api_url', model.api_url)
    model.api_key = data.get('api_key', model.api_key)
    model.model_name = data.get('model_name', model.model_name)
    model.system_prompt = data.get('system_prompt', model.system_prompt)
    model.is_active = data.get('is_active', model.is_active)
    
    db.session.commit()
    return jsonify({'id': model.id, 'name': model.name})

@ai_bp.route('/models/<int:model_id>', methods=['DELETE'])
def delete_model(model_id):
    model = AIModel.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    db.session.delete(model)
    db.session.commit()
    return jsonify({'message': 'Model deleted successfully'})

@ai_bp.route('/token-usage')
def get_token_usage():
    usage = db.session.query(
        TokenUsage.model_id,
        db.func.sum(TokenUsage.prompt_tokens).label('total_prompt_tokens'),
        db.func.sum(TokenUsage.completion_tokens).label('total_completion_tokens'),
        db.func.sum(TokenUsage.total_tokens).label('total_tokens')
    ).group_by(TokenUsage.model_id).all()
    
    result = []
    for item in usage:
        model = AIModel.query.get(item.model_id)
        result.append({
            'model_id': item.model_id,
            'model_name': model.name if model else 'Unknown',
            'total_prompt_tokens': item.total_prompt_tokens,
            'total_completion_tokens': item.total_completion_tokens,
            'total_tokens': item.total_tokens
        })
    
    return jsonify(result)

@ai_bp.route('/test-model/<int:model_id>', methods=['POST'])
def test_model(model_id):
    model = AIModel.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    data = request.json
    prompt = data.get('prompt', '')
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=model.api_key, base_url=model.api_url)
        
        response = client.chat.completions.create(
            model=model.model_name,
            messages=[
                {"role": "system", "content": model.system_prompt or "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ]
        )
        
        # Record token usage
        token_usage = TokenUsage(
            model_id=model_id,
            prompt_tokens=response.usage.prompt_tokens,
            completion_tokens=response.usage.completion_tokens,
            total_tokens=response.usage.total_tokens
        )
        db.session.add(token_usage)
        db.session.commit()
        
        return jsonify({
            'response': response.choices[0].message.content,
            'token_usage': {
                'prompt_tokens': response.usage.prompt_tokens,
                'completion_tokens': response.usage.completion_tokens,
                'total_tokens': response.usage.total_tokens
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500