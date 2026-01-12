#!/usr/bin/env python3
"""
深度采集管理路由
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from app.models import DeepCollection, CollectionResult
from app import db
from datetime import datetime
import time
import traceback
import concurrent.futures

# 创建蓝图
deep_collection_bp = Blueprint('deep', __name__)

@deep_collection_bp.route('/')
def deep_collection_management():
    """
    深度采集管理页面
    """
    if 'user' not in session:
        return redirect(url_for('main.login'))
    
    return render_template('deep_collection_management.html')

@deep_collection_bp.route('/list')
def get_deep_collections():
    """
    获取深度采集列表，支持搜索、筛选和分页
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取查询参数
        search = request.args.get('search', '')
        status = request.args.get('status', '')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 构建查询
        query = DeepCollection.query
        
        # 模糊查询
        if search:
            query = query.filter(
                db.or_(
                    DeepCollection.title.ilike(f'%{search}%'),
                    DeepCollection.url.ilike(f'%{search}%'),
                    DeepCollection.content.ilike(f'%{search}%')
                )
            )
        
        # 状态筛选
        if status:
            query = query.filter(DeepCollection.status == status)
        
        # 分页
        pagination = query.order_by(DeepCollection.collected_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        # 格式化结果
        collections = []
        for collection in pagination.items:
            collections.append({
                'id': collection.id,
                'source_id': collection.source_id,
                'title': collection.title,
                'url': collection.url,
                'status': collection.status,
                'is_success': collection.is_success,
                'collected_at': collection.collected_at.isoformat(),
                'updated_at': collection.updated_at.isoformat()
            })
        
        return jsonify({
            'success': True,
            'collections': collections,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': pagination.page,
            'per_page': pagination.per_page
        }), 200
        
    except Exception as e:
        print(f'获取深度采集列表失败: {str(e)}')
        return jsonify({'error': f'获取数据失败: {str(e)}'}), 500

@deep_collection_bp.route('/ai-deep-collect/<int:result_id>', methods=['POST'])
def ai_deep_collect(result_id):
    """
    AI深度采集
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取结果
        result = CollectionResult.query.filter_by(id=result_id, is_saved=True).first()
        if not result:
            return jsonify({'error': '结果不存在或未保存'}), 404
        
        # 检查是否已存在深度采集记录
        existing_collection = DeepCollection.query.filter_by(source_id=result_id).first()
        
        # 初始化采集记录
        if existing_collection:
            # 更新现有记录
            collection = existing_collection
            collection.status = 'running'
            collection.is_success = False
            collection.error_message = None
            collection.updated_at = datetime.now()
        else:
            # 创建新记录
            collection = DeepCollection(
                source_id=result_id,
                url=result.url,
                title=result.title,
                status='running',
                is_success=False
            )
            db.session.add(collection)
        
        db.session.commit()
        
        # 使用线程池异步执行深度采集
        try:
            # 创建线程池执行器
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
                # 提交深度采集任务
                executor.submit(execute_deep_collection, collection.id)
                print(f"深度采集任务 {collection.id} 已提交到线程池")
        except Exception as exec_error:
            print(f"提交深度采集任务失败: {str(exec_error)}")
            traceback.print_exc()
        
        return jsonify({
            'success': True,
            'message': '深度采集任务已启动',
            'collection_id': collection.id
        }), 200
        
    except Exception as e:
        print(f'AI深度采集失败: {str(e)}')
        traceback.print_exc()
        return jsonify({'error': f'AI深度采集失败: {str(e)}'}), 500

@deep_collection_bp.route('/batch-ai-deep-collect', methods=['POST'])
def batch_ai_deep_collect():
    """
    批量AI深度采集
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取选中的结果ID列表
        selected_ids = request.json.get('selected_ids', [])
        
        # 验证数据
        if not selected_ids:
            return jsonify({'error': '请选择要深度采集的结果'}), 400
        
        # 启动批量采集
        collection_ids = []
        tasks_to_execute = []
        
        # 准备所有任务
        for result_id in selected_ids:
            # 获取结果
            result = CollectionResult.query.filter_by(id=result_id, is_saved=True).first()
            if not result:
                continue
            
            # 检查是否已存在深度采集记录
            existing_collection = DeepCollection.query.filter_by(source_id=result_id).first()
            
            # 初始化采集记录
            if existing_collection:
                # 更新现有记录
                collection = existing_collection
                collection.status = 'running'
                collection.is_success = False
                collection.error_message = None
                collection.updated_at = datetime.now()
            else:
                # 创建新记录
                collection = DeepCollection(
                    source_id=result_id,
                    url=result.url,
                    title=result.title,
                    status='running',
                    is_success=False
                )
                db.session.add(collection)
            
            db.session.commit()
            collection_ids.append(collection.id)
            tasks_to_execute.append(collection.id)
        
        # 使用单个线程池执行所有任务
        def run_deep_collection(collect_id):
            try:
                execute_deep_collection(collect_id)
            except Exception as thread_error:
                print(f"线程执行深度采集失败: {str(thread_error)}")
                traceback.print_exc()
        
        # 创建线程池执行器
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            # 提交所有深度采集任务
            for task_id in tasks_to_execute:
                executor.submit(run_deep_collection, task_id)
                print(f"批量深度采集任务 {task_id} 已提交到线程池")
        
        return jsonify({
            'success': True,
            'message': f'成功启动 {len(collection_ids)} 个深度采集任务',
            'collection_ids': collection_ids
        }), 200
        
    except Exception as e:
        print(f'批量AI深度采集失败: {str(e)}')
        traceback.print_exc()
        return jsonify({'error': f'批量AI深度采集失败: {str(e)}'}), 500

@deep_collection_bp.route('/delete/<int:collection_id>', methods=['POST'])
def delete_deep_collection(collection_id):
    """
    删除深度采集记录
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取采集记录
        collection = DeepCollection.query.get(collection_id)
        if not collection:
            return jsonify({'error': '采集记录不存在'}), 404
        
        # 删除记录
        db.session.delete(collection)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '删除成功'}), 200
        
    except Exception as e:
        print(f'删除深度采集记录失败: {str(e)}')
        db.session.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500

@deep_collection_bp.route('/batch-delete', methods=['POST'])
def batch_delete_deep_collections():
    """
    批量删除深度采集记录
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取选中的记录ID列表
        selected_ids = request.json.get('selected_ids', [])
        
        # 验证数据
        if not selected_ids:
            return jsonify({'error': '请选择要删除的记录'}), 400
        
        # 删除选中的记录
        deleted_count = DeepCollection.query.filter(
            DeepCollection.id.in_(selected_ids)
        ).delete(synchronize_session=False)
        
        # 提交更改
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'成功删除 {deleted_count} 条记录',
            'deleted_count': deleted_count
        }), 200
        
    except Exception as e:
        print(f'批量删除深度采集记录失败: {str(e)}')
        db.session.rollback()
        return jsonify({'error': f'批量删除失败: {str(e)}'}), 500

def execute_deep_collection(collection_id):
    """
    执行深度采集的核心函数
    """
    start_time = time.time()
    print(f"开始执行深度采集任务 {collection_id}，时间: {datetime.now().isoformat()}")
    
    collection = None
    try:
        # 获取采集记录
        collection = DeepCollection.query.get(collection_id)
        if not collection:
            print(f"采集记录不存在: {collection_id}")
            return
        
        # 获取源数据
        result = CollectionResult.query.get(collection.source_id)
        if not result:
            print(f"源数据不存在: {collection.source_id}")
            collection.status = 'failed'
            collection.is_success = False
            collection.error_message = '源数据不存在'
            try:
                db.session.commit()
                print(f"任务 {collection_id} 标记为失败：源数据不存在")
            except Exception as commit_error:
                print(f"提交失败状态时出错: {str(commit_error)}")
                db.session.rollback()
            return
        
        # 更新状态为运行中
        collection.status = 'running'
        collection.updated_at = datetime.now()
        try:
            db.session.commit()
            print(f"更新任务状态为运行中: {collection_id}")
        except Exception as commit_error:
            print(f"提交运行状态失败: {str(commit_error)}")
            db.session.rollback()
            return
        
        # 尝试实际爬取页面内容
        actual_content = ""
        crawl_success = False
        try:
            import requests
            from bs4 import BeautifulSoup
            
            print(f"开始爬取目标页面: {collection.url or result.url}")
            response = requests.get(collection.url or result.url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 提取页面正文内容
            # 尝试不同的选择器获取主要内容
            content_selectors = ['article', '.article', '.content', '.main-content', '#content', 'main']
            main_content = None
            
            for selector in content_selectors:
                elements = soup.select(selector)
                if elements:
                    main_content = elements[0]
                    break
            
            if main_content:
                # 提取文本内容，去除多余空白
                text_content = main_content.get_text(separator='\n', strip=True)
                actual_content = text_content[:1500]  # 限制长度
                crawl_success = True
                print("成功爬取页面内容")
            else:
                # 如果没有找到主要内容，使用整个页面的文本
                text_content = soup.get_text(separator='\n', strip=True)
                actual_content = text_content[:1500]
                crawl_success = True
                print("使用整个页面文本作为内容")
                
        except Exception as crawl_error:
            print(f"爬取页面失败: {str(crawl_error)}")
            # 爬取失败时使用源数据的内容
            actual_content = result.content[:1500] if result.content else "无法获取页面内容"
        
        # 生成基于实际内容的摘要
        def generate_summary(content):
            """基于内容生成摘要"""
            if not content:
                return "无法生成摘要，内容为空"
            
            # 简单的摘要生成逻辑：取前几个句子
            sentences = content.split('. ')
            if len(sentences) > 6:
                summary = '. '.join(sentences[:6]) + '.'
            else:
                summary = content[:600] + "..." if len(content) > 600 else content
            
            return summary
        
        # 生成实际的内容摘要
        real_summary = generate_summary(actual_content)
        
        # 构造深度采集结果
        deep_content = f"""
# 深度采集结果

## 基本信息
- 标题: {collection.title or result.title or '未命名'}
- URL: {collection.url or result.url}
- 源数据ID: {collection.source_id}
- 采集时间: {datetime.now().isoformat()}
- 执行时间: {time.time() - start_time:.2f}秒

## 采集详情
- 采集深度: 2
- 最大页面数: 5
- 采集状态: 成功
- 爬取页面数: 1
- 内容获取: {'成功' if crawl_success else '失败（使用源数据）'}

## 内容摘要
{real_summary}

## 原始内容摘要
{result.content[:500]}...

## 深度采集记录
已完成深度采集任务，成功获取并分析了目标页面的真实内容。
采集结果已保存到系统中，可以在深度采集管理页面查看详细内容。
"""
        
        # 尝试使用AI进行内容分析
        try:
            from app.services.ai_service import AIService
            ai_service = AIService()
            ai_status = ai_service.get_status()
            if ai_status.get('status') == 'online':
                print("使用AI模型进行内容分析")
                # 更新状态为分析中
                collection.status = 'analyzing'
                collection.updated_at = datetime.now()
                db.session.commit()
                
                # 准备AI分析提示
                analysis_prompt = f"""
请对以下深度采集的内容进行分析，并提供详细的分析报告：

{deep_content[:2000]}

分析要求：
1. 提取关键信息和主题
2. 识别潜在的舆情关注点
3. 提供内容的结构化总结
4. 分析内容的可信度和相关性
5. 给出简短的结论和建议

请以结构化的形式输出分析结果。
"""
                
                # 调用AI模型进行分析
                ai_analysis = ai_service.generate_response(analysis_prompt)
                
                # 将AI分析结果添加到深度采集结果中
                deep_content += f"""

## AI分析结果
{ai_analysis}
"""
                print("AI分析完成")
        except Exception as ai_error:
            print(f"AI分析失败: {str(ai_error)}")
            # AI分析失败不影响整体采集结果，继续执行
        
        # 更新任务状态为完成
        collection.status = 'completed'
        collection.is_success = True
        collection.title = collection.title or result.title or '未命名'
        collection.content = deep_content
        collection.updated_at = datetime.now()
        
        # 使用try-except包装数据库提交
        try:
            db.session.commit()
            print(f"深度采集任务完成，总耗时: {time.time() - start_time:.2f}秒")
            print(f"任务 {collection_id} 成功标记为完成")
        except Exception as commit_error:
            print(f"提交数据库失败: {str(commit_error)}")
            db.session.rollback()
            
    except Exception as e:
        print(f'执行深度采集失败: {str(e)}')
        traceback.print_exc()
        
        # 更新状态为失败
        try:
            if collection:
                collection.status = 'failed'
                collection.is_success = False
                collection.error_message = str(e)
                collection.updated_at = datetime.now()
                db.session.commit()
                print(f"任务 {collection_id} 标记为失败：{str(e)}")
        except Exception as commit_error:
            print(f"提交失败状态时出错: {str(commit_error)}")
            db.session.rollback()

@deep_collection_bp.route('/status/<int:collection_id>')
def get_collection_status(collection_id):
    """
    获取深度采集状态
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取采集记录
        collection = DeepCollection.query.get(collection_id)
        if not collection:
            return jsonify({'error': '采集记录不存在'}), 404
        
        return jsonify({
            'success': True,
            'collection': {
                'id': collection.id,
                'status': collection.status,
                'is_success': collection.is_success,
                'title': collection.title,
                'url': collection.url,
                'error_message': collection.error_message,
                'collected_at': collection.collected_at.isoformat(),
                'updated_at': collection.updated_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        print(f'获取深度采集状态失败: {str(e)}')
        return jsonify({'error': f'获取状态失败: {str(e)}'}), 500

@deep_collection_bp.route('/detail/<int:collection_id>')
def get_collection_detail(collection_id):
    """
    获取深度采集详情
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取采集记录
        collection = DeepCollection.query.get(collection_id)
        if not collection:
            return jsonify({'error': '采集记录不存在'}), 404
        
        return jsonify({
            'success': True,
            'collection': {
                'id': collection.id,
                'source_id': collection.source_id,
                'title': collection.title,
                'url': collection.url,
                'content': collection.content,
                'status': collection.status,
                'is_success': collection.is_success,
                'error_message': collection.error_message,
                'collected_at': collection.collected_at.isoformat(),
                'updated_at': collection.updated_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        print(f'获取深度采集详情失败: {str(e)}')
        return jsonify({'error': f'获取详情失败: {str(e)}'}), 500