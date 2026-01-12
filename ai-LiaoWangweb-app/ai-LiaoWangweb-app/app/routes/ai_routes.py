from flask import Blueprint, jsonify, request, render_template, Response
import json
import time
from app import db
from app.models import AIModel, TokenUsage

ai_bp = Blueprint('ai', __name__)

def get_ai_service():
    try:
        from app.services.ai_service import AIService
        return AIService()
    except Exception as e:
        print(f"Error loading AI service: {str(e)}")
        return None

@ai_bp.route('/generate', methods=['POST'])
def generate_response():
    data = request.json
    prompt = data.get('prompt', '')
    model_id = data.get('model_id')
    
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    try:
        ai_service = get_ai_service()
        response = ai_service.generate_response(prompt, model_id)
        return jsonify({'response': response, 'success': True})
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500

@ai_bp.route('/status')
def get_ai_status():
    try:
        ai_service = get_ai_service()
        if not ai_service:
            return jsonify({'status': 'offline', 'error': 'AI service not available'}), 200
        status = ai_service.get_status()
        return jsonify(status)
    except Exception as e:
        print(f"Error in get_ai_status: {str(e)}")
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/model-management')
def ai_model_management():
    try:
        return render_template('ai_model_management.html')
    except Exception as e:
        print(f"Error in ai_model_management: {str(e)}")
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/models', methods=['GET'])
def get_models():
    models = AIModel.query.all()
    return jsonify({
        'success': True,
        'models': [
            {
                'id': model.id,
                'name': model.name,
                'api_url': model.api_url,
                'model_name': model.model_name,
                'system_prompt': model.system_prompt,
                'is_active': model.is_active,
                'created_at': model.created_at,
                'updated_at': model.updated_at
            } for model in models
        ]
    })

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
    """测试AI模型连接"""
    model = AIModel.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    data = request.json
    prompt = data.get('prompt', '')
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    try:
        ai_service = get_ai_service()
        response = ai_service.test_model_connection(model_id)
        
        if response.get('status') == 'success':
            # 记录令牌使用
            # 注意：这里简化处理，实际应该从测试响应中获取令牌使用情况
            return jsonify({
                'response': response.get('response', '测试成功'),
                'message': response.get('message'),
                'status': response.get('status')
            })
        else:
            return jsonify({
                'error': response.get('message'),
                'status': response.get('status')
            }), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/chat', methods=['POST'])
def chat():
    data = request.json
    model_id = data.get('model_id')
    message = data.get('message', '')
    
    if not model_id:
        return jsonify({'error': 'Model ID is required'}), 400
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    
    model = AIModel.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=model.api_key, base_url=model.api_url)
        
        response = client.chat.completions.create(
            model=model.model_name,
            messages=[
                {"role": "system", "content": model.system_prompt or "You are a helpful assistant."},
                {"role": "user", "content": message}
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
            'total_tokens': response.usage.total_tokens
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/analysis-report')
def ai_analysis_report():
    """
    AI分析报告页面
    """
    return render_template('ai_analysis_report.html')

@ai_bp.route('/analysis', methods=['POST'])
def ai_analysis():
    """
    AI分析请求处理
    """
    data = request.json
    message = data.get('message', '')
    model_id = data.get('model_id')
    
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    if not model_id:
        return jsonify({'error': 'Model ID is required'}), 400
    
    model = AIModel.query.get(model_id)
    if not model:
        return jsonify({'error': 'Model not found'}), 404
    
    try:
        # 构建系统提示，包含数据库表结构信息
        system_prompt = f"""
        你是一个AI数据分析助手，负责分析数据库中的采集数据。
        
        数据库表结构：
        1. collection_result表：
           - id: 主键
           - task_id: 任务ID
           - title: 标题
           - url: URL
           - content: 内容
           - publish_time: 发布时间
           - collected_at: 采集时间
           - source: 来源
           - is_saved: 是否保存
           - image: 图片URL
        
        2. deep_collection表：
           - id: 主键
           - source_id: 来源ID（关联collection_result.id）
           - url: URL
           - title: 标题
           - content: 内容
           - status: 状态
           - error_message: 错误信息
           - is_success: 是否成功
           - collected_at: 采集时间
           - updated_at: 更新时间
        
        你的任务：
        1. 分析用户的自然语言请求
        2. 提供详细的数据洞察和分析
        3. 如果用户需要图表，提供相应的图表数据格式
        4. 以友好的语言向用户解释分析结果
        """
        
        from openai import OpenAI
        client = OpenAI(api_key=model.api_key, base_url=model.api_url)
        
        # 流式响应
        response = client.chat.completions.create(
            model=model.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            stream=True
        )
        
        # Record token usage
        total_prompt_tokens = 0
        total_completion_tokens = 0
        
        def generate():
            nonlocal total_prompt_tokens, total_completion_tokens
            full_response = ""
            for chunk in response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    # 发送SSE事件
                    yield f"data: {json.dumps({'type': 'text', 'content': content})}\n\n"
                    time.sleep(0.01)  # 控制发送速度
            
            # 发送完成事件
            if hasattr(response, 'usage'):
                total_prompt_tokens = response.usage.prompt_tokens
                total_completion_tokens = response.usage.completion_tokens
            
            yield f"data: {json.dumps({'type': 'done', 'content': full_response, 'query_result': query_result})}\n\n"
        
        # 记录令牌使用
        token_usage = TokenUsage(
            model_id=model_id,
            prompt_tokens=total_prompt_tokens,
            completion_tokens=total_completion_tokens,
            total_tokens=total_prompt_tokens + total_completion_tokens
        )
        db.session.add(token_usage)
        db.session.commit()
        
        return Response(generate(), mimetype='text/event-stream')
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500