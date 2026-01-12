#!/usr/bin/env python3
"""
爬虫管理路由
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session
from app.models import CrawlerSource
from app import db
from app.services import crawler_service

# 创建蓝图
crawler_bp = Blueprint('crawler', __name__)

@crawler_bp.route('/crawler')
def crawler_management():
    """
    爬虫管理页面
    """
    if 'user' not in session:
        return redirect(url_for('main.login'))
    
    # 获取所有爬虫源
    crawler_sources = CrawlerSource.query.all()
    
    # 获取可用的爬虫模块
    available_crawlers = crawler_service.get_available_crawlers()
    
    return render_template('dashboard.html', 
                           crawler_sources=crawler_sources, 
                           available_crawlers=available_crawlers)

@crawler_bp.route('/crawler/add', methods=['POST'])
def add_crawler_source():
    """
    添加爬虫源
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取表单数据
        name = request.form.get('name')
        description = request.form.get('description')
        module_path = request.form.get('module_path')
        config = request.form.get('config')
        is_active = request.form.get('is_active') == 'on'
        
        # 验证数据
        if not name or not module_path:
            return jsonify({'error': '名称和模块路径不能为空'}), 400
        
        # 检查是否已存在
        existing = CrawlerSource.query.filter_by(name=name).first()
        if existing:
            return jsonify({'error': '爬虫源名称已存在'}), 400
        
        # 创建新爬虫源
        new_source = CrawlerSource(
            name=name,
            description=description,
            module_path=module_path,
            config=config,
            is_active=is_active
        )
        
        db.session.add(new_source)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '爬虫源添加成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'添加失败: {str(e)}'}), 500

@crawler_bp.route('/crawler/edit/<int:id>', methods=['POST'])
def edit_crawler_source(id):
    """
    编辑爬虫源
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取爬虫源
        source = CrawlerSource.query.get(id)
        if not source:
            return jsonify({'error': '爬虫源不存在'}), 404
        
        # 更新数据
        source.name = request.form.get('name', source.name)
        source.description = request.form.get('description', source.description)
        source.module_path = request.form.get('module_path', source.module_path)
        source.config = request.form.get('config', source.config)
        source.is_active = request.form.get('is_active') == 'on'
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': '爬虫源更新成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新失败: {str(e)}'}), 500

@crawler_bp.route('/crawler/delete/<int:id>', methods=['POST'])
def delete_crawler_source(id):
    """
    删除爬虫源
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取爬虫源
        source = CrawlerSource.query.get(id)
        if not source:
            return jsonify({'error': '爬虫源不存在'}), 404
        
        # 删除
        db.session.delete(source)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '爬虫源删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500

@crawler_bp.route('/crawler/test', methods=['POST'])
def test_crawler():
    """
    测试爬虫
    """
    if 'user' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        # 获取测试数据
        crawler_type = request.form.get('crawler_type')
        keyword = request.form.get('keyword', 'Python')
        page = int(request.form.get('page', 1))
        count = int(request.form.get('count', 3))
        
        # 执行测试
        results = crawler_service.run_crawler(
            crawler_type,
            keyword=keyword,
            page=page,
            count=count
        )
        
        # 检查是否采集失败
        if not results:
            return jsonify({'success': False, 'error': '采集失败，请稍后重试', 'results': []}), 200
        
        return jsonify({'success': True, 'results': results}), 200
    except Exception as e:
        return jsonify({'error': f'测试失败: {str(e)}'}), 500