#!/usr/bin/env python3
"""
采集管理路由
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from app.models import CollectionTask, CollectionResult, CrawlerSource, DeepCollection
from app import db
from app.services import crawler_service
import json
from datetime import datetime

# 创建蓝图
collection_bp = Blueprint('collection', __name__)

@collection_bp.route('/')
def collection_management():
    """
    采集管理页面
    """
    if 'user' not in session:
        return redirect(url_for('main.login'))
    
    # 获取所有爬虫源
    crawler_sources = CrawlerSource.query.filter_by(is_active=True).all()
    
    # 获取所有采集任务
    collection_tasks = CollectionTask.query.order_by(CollectionTask.created_at.desc()).all()
    
    return render_template('dashboard.html', 
                           crawler_sources=crawler_sources,
                           collection_tasks=collection_tasks)

@collection_bp.route('/create', methods=['POST'])
def create_collection_task():
    """
    创建采集任务
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取表单数据
        crawler_source_ids = request.form.getlist('crawler_source')
        keyword = request.form.get('keyword')
        
        # 验证数据
        if not crawler_source_ids or not keyword:
            return jsonify({'error': '爬虫源和关键字不能为空'}), 400
        
        # 检查爬虫源是否存在
        crawler_sources = []
        for source_id in crawler_source_ids:
            crawler_source = CrawlerSource.query.get(source_id)
            if not crawler_source:
                return jsonify({'error': '爬虫源不存在'}), 400
            crawler_sources.append(crawler_source)
        
        # 创建新采集任务
        new_task = CollectionTask(
            keyword=keyword,
            crawler_source_id=crawler_source_ids[0],  # 保存第一个爬虫源ID作为主源
            status='running'
        )
        
        db.session.add(new_task)
        db.session.commit()
        
        # 执行爬虫
        try:
            # 对每个爬虫源执行采集
            result_count = 0
            for crawler_source in crawler_sources:
                # 使用爬虫服务执行采集
                results = crawler_service.run_crawler(
                    crawler_source.module_path,  # 使用选中的爬虫源
                    keyword=keyword,
                    page=1,
                    count=10
                )
                
                # 保存采集结果
                for result in results:
                    if '标题' in result and '链接' in result:
                        # 解析发布时间
                        publish_time = datetime.now()
                        if '时间' in result and result['时间']:
                            try:
                                # 尝试解析时间字符串
                                publish_time = datetime.strptime(result['时间'], '%Y-%m-%d')
                            except ValueError:
                                # 如果解析失败，使用当前时间
                                publish_time = datetime.now()
                        
                        new_result = CollectionResult(
                            task_id=new_task.id,
                            title=result['标题'],
                            url=result['链接'],
                            content=result.get('摘要', ''),
                            publish_time=publish_time,
                            source=result.get('来源', crawler_source.name),  # 使用结果中的来源，否则使用爬虫源名称
                            image=result.get('封面')  # 添加图片URL
                        )
                        db.session.add(new_result)
                        result_count += 1
            
            # 更新任务状态
            new_task.status = 'completed'
            new_task.result_count = result_count
            new_task.completed_at = datetime.now()
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': '采集任务创建成功',
                'task_id': new_task.id,
                'result_count': result_count
            }), 200
            
        except Exception as e:
            # 更新任务状态为失败
            new_task.status = 'failed'
            db.session.commit()
            return jsonify({'error': f'采集失败: {str(e)}'}), 500
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'创建任务失败: {str(e)}'}), 500

@collection_bp.route('/result/<int:task_id>')
def get_collection_result(task_id):
    """
    获取采集结果
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取任务
        task = CollectionTask.query.get(task_id)
        if not task:
            return jsonify({'error': '任务不存在'}), 404
        
        # 获取结果
        results = CollectionResult.query.filter_by(task_id=task_id).all()
        
        # 格式化结果
        formatted_results = []
        for result in results:
            formatted_results.append({
                'id': result.id,
                'title': result.title,
                'url': result.url,
                'content': result.content,
                'publish_time': result.publish_time.isoformat() if result.publish_time else None,
                'collected_at': result.collected_at.isoformat(),
                'source': result.source,
                'image': result.image
            })
        
        return jsonify({
            'success': True,
            'task': {
                'id': task.id,
                'keyword': task.keyword,
                'crawler_source': task.crawler_source.name,
                'status': task.status,
                'result_count': task.result_count,
                'created_at': task.created_at.isoformat(),
                'completed_at': task.completed_at.isoformat() if task.completed_at else None
            },
            'results': formatted_results
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取结果失败: {str(e)}'}), 500

@collection_bp.route('/delete/<int:task_id>', methods=['POST'])
def delete_collection_task(task_id):
    """
    删除采集任务
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取任务
        task = CollectionTask.query.get(task_id)
        if not task:
            return jsonify({'error': '任务不存在'}), 404
        
        # 删除相关结果
        CollectionResult.query.filter_by(task_id=task_id).delete()
        
        # 删除任务
        db.session.delete(task)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '任务删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除任务失败: {str(e)}'}), 500


@collection_bp.route('/save-selected', methods=['POST'])
def save_selected_results():
    """
    保存选中的采集结果
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取选中的结果ID列表
        selected_ids = request.json.get('selected_ids', [])
        
        # 验证数据
        if not selected_ids:
            return jsonify({'error': '请选择要保存的结果'}), 400
        
        # 统计新增和更新的数量
        added_count = 0
        updated_count = 0
        
        # 处理每个选中的结果
        for result_id in selected_ids:
            # 获取原始结果
            result = CollectionResult.query.get(result_id)
            if result:
                # 检查数据库中是否已存在相同URL的记录
                existing_result = CollectionResult.query.filter_by(url=result.url, is_saved=True).first()
                
                if existing_result:
                    # 更新现有记录
                    existing_result.title = result.title
                    existing_result.content = result.content
                    existing_result.publish_time = result.publish_time
                    existing_result.source = result.source
                    existing_result.image = result.image
                    updated_count += 1
                else:
                    # 标记原始结果为已保存
                    result.is_saved = True
                    added_count += 1
        
        # 提交更改
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'成功保存 {added_count + updated_count} 条结果，其中新增 {added_count} 条，更新 {updated_count} 条',
            'saved_count': added_count + updated_count,
            'added_count': added_count,
            'updated_count': updated_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'保存失败: {str(e)}'}), 500

@collection_bp.route('/data-management')
def data_management():
    """
    数据管理页面
    """
    if 'user' not in session:
        return redirect(url_for('main.login'))
    
    return render_template('data_management.html')

@collection_bp.route('/data-management/list', methods=['GET'])
def get_saved_results():
    """
    获取已保存的结果，支持模糊查询和分页
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取查询参数
        search = request.args.get('search', '')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 构建查询
        query = CollectionResult.query.filter_by(is_saved=True)
        
        # 模糊查询
        if search:
            query = query.filter(
                db.or_(
                    CollectionResult.title.ilike(f'%{search}%'),
                    CollectionResult.content.ilike(f'%{search}%'),
                    CollectionResult.source.ilike(f'%{search}%')
                )
            )
        
        # 分页
        pagination = query.order_by(CollectionResult.collected_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        # 格式化结果
        results = []
        for result in pagination.items:
            # 检查是否有深度采集记录
            deep_collection = DeepCollection.query.filter_by(source_id=result.id).first()
            has_deep_collection = deep_collection is not None
            deep_collection_success = deep_collection.is_success if deep_collection else False
            deep_collection_id = deep_collection.id if deep_collection else None
            
            results.append({
                'id': result.id,
                'title': result.title,
                'url': result.url,
                'content': result.content,
                'publish_time': result.publish_time.isoformat() if result.publish_time else None,
                'collected_at': result.collected_at.isoformat(),
                'source': result.source,
                'image': result.image,
                'has_deep_collection': has_deep_collection,
                'deep_collection_success': deep_collection_success,
                'deep_collection_id': deep_collection_id
            })
        
        return jsonify({
            'success': True,
            'results': results,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': pagination.page,
            'per_page': pagination.per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'获取数据失败: {str(e)}'}), 500

@collection_bp.route('/data-management/delete/<int:result_id>', methods=['POST'])
def delete_saved_result(result_id):
    """
    删除已保存的结果
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取结果
        result = CollectionResult.query.filter_by(id=result_id, is_saved=True).first()
        if not result:
            return jsonify({'error': '结果不存在或未保存'}), 404
        
        # 删除结果
        db.session.delete(result)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500

@collection_bp.route('/data-management/batch-delete', methods=['POST'])
def batch_delete_saved_results():
    """
    批量删除已保存的结果
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取选中的结果ID列表
        selected_ids = request.json.get('selected_ids', [])
        
        # 验证数据
        if not selected_ids:
            return jsonify({'error': '请选择要删除的结果'}), 400
        
        # 删除选中的结果
        deleted_count = CollectionResult.query.filter(
            CollectionResult.id.in_(selected_ids),
            CollectionResult.is_saved == True
        ).delete(synchronize_session=False)
        
        # 提交更改
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'成功删除 {deleted_count} 条结果',
            'deleted_count': deleted_count
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'批量删除失败: {str(e)}'}), 500

@collection_bp.route('/data-management/ai-deep-collect/<int:result_id>', methods=['POST'])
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
        
        # 执行深度采集
        try:
            # 导入深度采集执行函数
            from app.routes.deep_collection_routes import execute_deep_collection
            execute_deep_collection(collection.id)
        except Exception as exec_error:
            print(f"执行深度采集失败: {str(exec_error)}")
            import traceback
            traceback.print_exc()
        
        return jsonify({
            'success': True,
            'message': '深度采集任务已启动',
            'collection_id': collection.id
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'AI深度采集失败: {str(e)}'}), 500

@collection_bp.route('/data-management/batch-ai-deep-collect', methods=['POST'])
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
            
            # 异步执行深度采集
            def run_deep_collection(collect_id):
                try:
                    from app.routes.deep_collection_routes import execute_deep_collection
                    execute_deep_collection(collect_id)
                except Exception as thread_error:
                    print(f"线程执行深度采集失败: {str(thread_error)}")
                    import traceback
                    traceback.print_exc()
            
            import threading
            thread = threading.Thread(target=run_deep_collection, args=(collection.id,))
            thread.daemon = True  # 设置为守护线程
            thread.start()
        
        return jsonify({
            'success': True,
            'message': f'成功启动 {len(collection_ids)} 个深度采集任务',
            'collection_ids': collection_ids,
            'selected_count': len(selected_ids)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'批量AI深度采集失败: {str(e)}'}), 500