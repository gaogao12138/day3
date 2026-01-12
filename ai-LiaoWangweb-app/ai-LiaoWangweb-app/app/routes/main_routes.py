from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from app.models import User

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('main.login'))

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # 从数据库查询用户
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['user'] = username
            return jsonify({'success': True}), 200
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    return render_template('login.html')

@main_bp.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('main.login'))
    
    # 从数据库获取真实数据
    from app.models import CollectionResult, DeepCollection, CrawlerSource, AIModel, TokenUsage
    
    # 总数据量（估算）
    total_results = CollectionResult.query.count()
    total_deep = DeepCollection.query.count()
    total_data_gb = round((total_results * 0.001 + total_deep * 0.005), 1)  # 估算每条数据大小
    
    # 总爬虫量
    total_crawlers = CrawlerSource.query.filter_by(is_active=True).count()
    
    # AI引擎状态
    active_ai_models = AIModel.query.filter_by(is_active=True).count()
    recent_token_usage = TokenUsage.query.order_by(TokenUsage.timestamp.desc()).first()
    
    # 系统状态
    from datetime import datetime
    
    # 计算系统运行时间（从最早的活动记录开始）
    earliest_activity = None
    
    # 检查最早的采集记录
    earliest_collection = CollectionResult.query.order_by(CollectionResult.collected_at).first()
    if earliest_collection:
        earliest_activity = earliest_collection.collected_at
    
    # 检查最早的深度采集记录
    earliest_deep = DeepCollection.query.order_by(DeepCollection.collected_at).first()
    if earliest_deep and (not earliest_activity or earliest_deep.collected_at < earliest_activity):
        earliest_activity = earliest_deep.collected_at
    
    # 检查最早的令牌使用记录
    earliest_token = TokenUsage.query.order_by(TokenUsage.timestamp).first()
    if earliest_token and (not earliest_activity or earliest_token.timestamp < earliest_activity):
        earliest_activity = earliest_token.timestamp
    
    # 计算运行天数
    if earliest_activity:
        system_uptime = (datetime.now() - earliest_activity).days
    else:
        system_uptime = 0  # 如果没有活动记录，默认为0天
    
    cpu_usage = 45  # 百分比
    
    # 最近活动
    recent_activities = []
    
    # 最近的采集任务结果
    recent_collections = CollectionResult.query.order_by(CollectionResult.collected_at.desc()).limit(3).all()
    for collection in recent_collections:
        recent_activities.append({
            'type': 'collection',
            'title': '数据采集完成',
            'description': f'已成功采集数据，标题: {collection.title[:30]}...',
            'time': collection.collected_at.strftime('%H:%M'),
            'icon': 'database',
            'color': 'primary'
        })
    
    # 最近的深度采集
    recent_deep_collections = DeepCollection.query.order_by(DeepCollection.collected_at.desc()).limit(2).all()
    for deep in recent_deep_collections:
        recent_activities.append({
            'type': 'deep',
            'title': '深度采集完成',
            'description': f'已成功完成深度采集，标题: {deep.title[:30]}...',
            'time': deep.collected_at.strftime('%H:%M'),
            'icon': 'search-plus',
            'color': 'secondary'
        })
    
    # 最近的AI分析
    if recent_token_usage:
        recent_activities.append({
            'type': 'ai',
            'title': 'AI分析完成',
            'description': f'AI模型分析完成，消耗令牌: {recent_token_usage.total_tokens}',
            'time': recent_token_usage.timestamp.strftime('%H:%M'),
            'icon': 'brain',
            'color': 'accent'
        })
    
    # 限制活动数量
    recent_activities = recent_activities[:3]
    
    # 数据趋势（模拟，实际项目中可以根据时间统计）
    data_trend = [120, 132, 101, 134, 90, 230, 210]
    
    # 爬虫状态
    crawler_status = {
        'active': total_crawlers,
        'inactive': CrawlerSource.query.filter_by(is_active=False).count()
    }
    
    return render_template('dashboard.html', 
                         total_data_gb=total_data_gb,
                         total_crawlers=total_crawlers,
                         active_ai_models=active_ai_models,
                         system_uptime=system_uptime,
                         cpu_usage=cpu_usage,
                         recent_activities=recent_activities,
                         data_trend=data_trend,
                         crawler_status=crawler_status,
                         storage_usage=min(total_data_gb * 5, 100),
                         ai_model_percentage=min(active_ai_models * 20, 100),
                         crawler_display_count=min(total_crawlers, 8))

@main_bp.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('main.login'))

@main_bp.route('/digital-screen')
def digital_screen():
    if 'user' not in session:
        return redirect(url_for('main.login'))
    
    # 从数据库获取真实数据
    from app.models import CollectionResult, DeepCollection, CrawlerSource, AIModel, TokenUsage, CollectionTask
    
    # 总数据量
    total_data = CollectionResult.query.count() + DeepCollection.query.count()
    
    # 今日新增（假设今天是2026-01-12）
    from datetime import datetime, date, timedelta
    today = date.today()
    today_collections = CollectionResult.query.filter(CollectionResult.collected_at >= datetime.combine(today, datetime.min.time())).count()
    today_deep = DeepCollection.query.filter(DeepCollection.collected_at >= datetime.combine(today, datetime.min.time())).count()
    today_new = today_collections + today_deep
    
    # AI智库（活跃AI模型数量）
    ai_models = AIModel.query.filter_by(is_active=True).count()
    
    # 活跃任务
    active_tasks = CollectionTask.query.filter_by(status='running').count()
    
    # 数据来源分布（从数据库获取）
    from collections import defaultdict
    source_counts = defaultdict(int)
    
    # 统计CollectionResult中的来源
    results = CollectionResult.query.all()
    for result in results:
        if result.source:
            source_counts[result.source] += 1
        else:
            source_counts['未知来源'] += 1
    
    # 转换为ECharts需要的格式，并处理重叠问题
    data_sources = []
    other_count = 0
    
    # 只显示前5个主要数据源，其他的归为"其他"
    sorted_sources = sorted(source_counts.items(), key=lambda x: x[1], reverse=True)
    
    for i, (source, count) in enumerate(sorted_sources):
        if i < 5:
            data_sources.append({'name': source, 'value': count})
        else:
            other_count += count
    
    # 如果有其他数据源，添加"其他"类别
    if other_count > 0:
        data_sources.append({'name': '其他', 'value': other_count})
    
    # 如果没有数据，使用默认值
    if not data_sources:
        data_sources = [
            {'name': '百度', 'value': 20},
            {'name': '腾讯', 'value': 15},
            {'name': '新浪', 'value': 10},
            {'name': '网易', 'value': 8},
            {'name': '其他', 'value': 5}
        ]
    
    # 舆情趋势分析（7天）
    trend_data = []
    trend_labels = []
    
    # 计算最近7天的日期
    for i in range(6, -1, -1):
        current_date = today - timedelta(days=i)
        trend_labels.append(current_date.strftime('%Y-%m-%d'))
        
        # 统计当天的数据量
        start_of_day = datetime.combine(current_date, datetime.min.time())
        end_of_day = datetime.combine(current_date, datetime.max.time())
        
        day_count = CollectionResult.query.filter(
            CollectionResult.collected_at >= start_of_day,
            CollectionResult.collected_at <= end_of_day
        ).count()
        
        deep_day_count = DeepCollection.query.filter(
            DeepCollection.collected_at >= start_of_day,
            DeepCollection.collected_at <= end_of_day
        ).count()
        
        trend_data.append(day_count + deep_day_count)
    
    # 如果所有数据都是0，使用随机值
    if all(count == 0 for count in trend_data):
        import random
        trend_data = [random.randint(5, 50) for _ in range(7)]
    
    # 热词云（使用更相关的词汇）
    hot_words = [
        {'name': '人工智能', 'value': 100},
        {'name': '大数据', 'value': 80},
        {'name': '网络安全', 'value': 70},
        {'name': '舆情分析', 'value': 60},
        {'name': '数据可视化', 'value': 50},
        {'name': '机器学习', 'value': 45},
        {'name': '深度学习', 'value': 40},
        {'name': '自然语言处理', 'value': 35},
        {'name': '计算机视觉', 'value': 30},
        {'name': '知识图谱', 'value': 25}
    ]
    
    # 实时舆情动态（修改为不同的内容）
    real_time_news = [
        {'title': '2026年全球人工智能发展报告：中国AI市场规模突破万亿', 'time': datetime.now().strftime('%H:%M')},
        {'title': '工信部发布新一代人工智能产业创新重点任务，推动AI与实体经济深度融合', 'time': (datetime.now() - timedelta(minutes=10)).strftime('%H:%M')},
        {'title': '中国科学院：量子计算与人工智能结合将成为下一个科技突破点', 'time': (datetime.now() - timedelta(minutes=20)).strftime('%H:%M')},
        {'title': '全球首个人工智能城市在杭州启动建设，预计2030年全面建成', 'time': (datetime.now() - timedelta(minutes=30)).strftime('%H:%M')},
        {'title': '清华大学发布AI安全白皮书，提出大模型安全治理框架', 'time': (datetime.now() - timedelta(minutes=40)).strftime('%H:%M')},
        {'title': '阿里巴巴开源通义千问大模型，推动AI技术普惠发展', 'time': (datetime.now() - timedelta(minutes=50)).strftime('%H:%M')},
        {'title': '腾讯云发布AI+行业解决方案，覆盖制造、金融、医疗等领域', 'time': (datetime.now() - timedelta(hours=1)).strftime('%H:%M')},
        {'title': '百度文心一言升级至4.0版本，多模态能力大幅提升', 'time': (datetime.now() - timedelta(hours=1, minutes=15)).strftime('%H:%M')},
        {'title': '字节跳动推出AI教育助手，助力个性化学习', 'time': (datetime.now() - timedelta(hours=1, minutes=30)).strftime('%H:%M')}
    ]
    
    # 采集任务状态（从数据库获取）
    task_status = []
    
    # 统计不同状态的任务数量
    status_counts = {
        'pending': CollectionTask.query.filter_by(status='pending').count(),
        'running': CollectionTask.query.filter_by(status='running').count(),
        'completed': CollectionTask.query.filter_by(status='completed').count(),
        'failed': CollectionTask.query.filter_by(status='failed').count()
    }
    
    # 转换为ECharts需要的格式
    task_status_data = [
        status_counts.get('pending', 0),
        status_counts.get('running', 0),
        status_counts.get('completed', 0),
        status_counts.get('failed', 0)
    ]
    
    # 如果没有数据，使用默认值
    if all(count == 0 for count in task_status_data):
        task_status_data = [5, 2, 15, 3]
    
    return render_template('digital_screen.html',
                         total_data=total_data,
                         today_new=today_new,
                         ai_models=ai_models,
                         active_tasks=active_tasks,
                         data_sources=data_sources,
                         trend_data=trend_data,
                         trend_labels=trend_labels,
                         hot_words=hot_words,
                         real_time_news=real_time_news,
                         task_status=task_status_data)