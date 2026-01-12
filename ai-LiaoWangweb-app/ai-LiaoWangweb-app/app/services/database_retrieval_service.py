"""
数据库检索服务
用于解析用户的自然语言查询并执行数据库查询
"""

import re
from app import db
from app.models import CollectionResult, DeepCollection


class DatabaseRetrievalService:
    """数据库检索服务类"""
    
    def __init__(self):
        """初始化服务"""
        pass
    
    def parse_query(self, query):
        """
        解析用户查询
        :param query: 用户的自然语言查询
        :return: 解析结果，包含查询类型、条件等
        """
        query = query.lower().strip()
        
        # 检测查询类型
        query_type = self._detect_query_type(query)
        
        # 提取时间范围
        time_range = self._extract_time_range(query)
        
        # 提取来源
        source = self._extract_source(query)
        
        # 提取关键词
        keywords = self._extract_keywords(query)
        
        # 提取状态
        status = self._extract_status(query)
        
        return {
            'query_type': query_type,
            'time_range': time_range,
            'source': source,
            'keywords': keywords,
            'status': status,
            'original_query': query
        }
    
    def execute_query(self, parsed_query):
        """
        执行数据库查询
        :param parsed_query: 解析后的查询
        :return: 查询结果
        """
        query_type = parsed_query.get('query_type')
        
        if query_type == 'collection_result':
            return self._query_collection_result(parsed_query)
        elif query_type == 'deep_collection':
            return self._query_deep_collection(parsed_query)
        elif query_type == 'stats':
            return self._query_stats(parsed_query)
        else:
            # 默认查询所有数据
            return self._query_all(parsed_query)
    
    def _detect_query_type(self, query):
        """检测查询类型"""
        if any(keyword in query for keyword in ['采集结果', 'collection_result', 'collection']):
            return 'collection_result'
        elif any(keyword in query for keyword in ['深度采集', 'deep_collection', 'deep']):
            return 'deep_collection'
        elif any(keyword in query for keyword in ['统计', '分析', '报表', '图表', 'stats', 'analysis']):
            return 'stats'
        else:
            return 'all'
    
    def _extract_time_range(self, query):
        """提取时间范围"""
        # 简单的时间范围提取
        if '最近一周' in query or '近一周' in query:
            return {'type': 'week'}
        elif '最近一月' in query or '近一月' in query:
            return {'type': 'month'}
        elif '最近三月' in query or '近三月' in query:
            return {'type': 'quarter'}
        elif '最近一年' in query or '近一年' in query:
            return {'type': 'year'}
        else:
            return {'type': 'all'}
    
    def _extract_source(self, query):
        """提取来源"""
        sources = ['百度', 'bing', 'github', '新闻', '搜索']
        for source in sources:
            if source in query:
                return source
        return None
    
    def _extract_keywords(self, query):
        """提取关键词"""
        # 简单的关键词提取
        keywords = []
        # 移除常见的查询词
        stop_words = ['查询', '分析', '统计', '显示', '获取', '有哪些', '有什么', '什么', '哪些']
        for word in query.split():
            if word not in stop_words and len(word) > 1:
                keywords.append(word)
        return keywords
    
    def _extract_status(self, query):
        """提取状态"""
        status_keywords = {
            '成功': 'completed',
            '失败': 'failed',
            '运行中': 'running',
            '待处理': 'pending'
        }
        for key, value in status_keywords.items():
            if key in query:
                return value
        return None
    
    def _query_collection_result(self, parsed_query):
        """查询collection_result表"""
        query = CollectionResult.query
        
        # 添加时间范围过滤
        time_range = parsed_query.get('time_range', {}).get('type')
        if time_range:
            from datetime import datetime, timedelta
            now = datetime.now()
            if time_range == 'week':
                start_time = now - timedelta(days=7)
            elif time_range == 'month':
                start_time = now - timedelta(days=30)
            elif time_range == 'quarter':
                start_time = now - timedelta(days=90)
            elif time_range == 'year':
                start_time = now - timedelta(days=365)
            else:
                start_time = None
            
            if start_time:
                query = query.filter(CollectionResult.collected_at >= start_time)
        
        # 添加来源过滤
        source = parsed_query.get('source')
        if source:
            query = query.filter(CollectionResult.source.ilike(f'%{source}%'))
        
        # 添加关键词过滤
        keywords = parsed_query.get('keywords', [])
        for keyword in keywords:
            query = query.filter(
                db.or_(
                    CollectionResult.title.ilike(f'%{keyword}%'),
                    CollectionResult.content.ilike(f'%{keyword}%'),
                    CollectionResult.url.ilike(f'%{keyword}%')
                )
            )
        
        # 限制结果数量
        results = query.limit(100).all()
        
        # 格式化结果
        formatted_results = []
        for result in results:
            formatted_results.append({
                'id': result.id,
                'title': result.title,
                'url': result.url,
                'source': result.source,
                'collected_at': result.collected_at.isoformat() if result.collected_at else None,
                'publish_time': result.publish_time.isoformat() if result.publish_time else None,
                'is_saved': result.is_saved
            })
        
        return {
            'table': 'collection_result',
            'count': len(formatted_results),
            'results': formatted_results
        }
    
    def _query_deep_collection(self, parsed_query):
        """查询deep_collection表"""
        query = DeepCollection.query
        
        # 添加时间范围过滤
        time_range = parsed_query.get('time_range', {}).get('type')
        if time_range:
            from datetime import datetime, timedelta
            now = datetime.now()
            if time_range == 'week':
                start_time = now - timedelta(days=7)
            elif time_range == 'month':
                start_time = now - timedelta(days=30)
            elif time_range == 'quarter':
                start_time = now - timedelta(days=90)
            elif time_range == 'year':
                start_time = now - timedelta(days=365)
            else:
                start_time = None
            
            if start_time:
                query = query.filter(DeepCollection.collected_at >= start_time)
        
        # 添加状态过滤
        status = parsed_query.get('status')
        if status:
            query = query.filter(DeepCollection.status == status)
        
        # 添加关键词过滤
        keywords = parsed_query.get('keywords', [])
        for keyword in keywords:
            query = query.filter(
                db.or_(
                    DeepCollection.title.ilike(f'%{keyword}%'),
                    DeepCollection.content.ilike(f'%{keyword}%'),
                    DeepCollection.url.ilike(f'%{keyword}%')
                )
            )
        
        # 限制结果数量
        results = query.limit(100).all()
        
        # 格式化结果
        formatted_results = []
        for result in results:
            formatted_results.append({
                'id': result.id,
                'title': result.title,
                'url': result.url,
                'status': result.status,
                'is_success': result.is_success,
                'collected_at': result.collected_at.isoformat() if result.collected_at else None,
                'updated_at': result.updated_at.isoformat() if result.updated_at else None
            })
        
        return {
            'table': 'deep_collection',
            'count': len(formatted_results),
            'results': formatted_results
        }
    
    def _query_stats(self, parsed_query):
        """查询统计数据"""
        # 基础统计
        total_collection = CollectionResult.query.count()
        total_deep_collection = DeepCollection.query.count()
        
        # 状态统计
        status_stats = db.session.query(
            DeepCollection.status,
            db.func.count(DeepCollection.id)
        ).group_by(DeepCollection.status).all()
        
        status_distribution = {}
        for status, count in status_stats:
            status_distribution[status] = count
        
        # 来源统计
        source_stats = db.session.query(
            CollectionResult.source,
            db.func.count(CollectionResult.id)
        ).group_by(CollectionResult.source).all()
        
        source_distribution = {}
        for source, count in source_stats:
            source_distribution[source or '未知'] = count
        
        return {
            'type': 'stats',
            'total_collection': total_collection,
            'total_deep_collection': total_deep_collection,
            'status_distribution': status_distribution,
            'source_distribution': source_distribution
        }
    
    def _query_all(self, parsed_query):
        """查询所有数据"""
        # 查询collection_result
        collection_results = self._query_collection_result(parsed_query)
        
        # 查询deep_collection
        deep_results = self._query_deep_collection(parsed_query)
        
        # 查询统计数据
        stats = self._query_stats(parsed_query)
        
        return {
            'type': 'all',
            'collection_result': collection_results,
            'deep_collection': deep_results,
            'stats': stats
        }
    
    def generate_sql(self, parsed_query):
        """
        生成SQL查询语句
        :param parsed_query: 解析后的查询
        :return: SQL查询语句
        """
        query_type = parsed_query.get('query_type')
        
        if query_type == 'collection_result':
            return self._generate_collection_result_sql(parsed_query)
        elif query_type == 'deep_collection':
            return self._generate_deep_collection_sql(parsed_query)
        elif query_type == 'stats':
            return self._generate_stats_sql(parsed_query)
        else:
            return '-- 默认查询所有数据\nSELECT * FROM collection_result LIMIT 100;'
    
    def _generate_collection_result_sql(self, parsed_query):
        """生成collection_result表的SQL查询"""
        sql = 'SELECT * FROM collection_result'
        conditions = []
        
        # 添加时间范围条件
        time_range = parsed_query.get('time_range', {}).get('type')
        if time_range:
            from datetime import datetime, timedelta
            now = datetime.now()
            if time_range == 'week':
                start_time = now - timedelta(days=7)
            elif time_range == 'month':
                start_time = now - timedelta(days=30)
            elif time_range == 'quarter':
                start_time = now - timedelta(days=90)
            elif time_range == 'year':
                start_time = now - timedelta(days=365)
            else:
                start_time = None
            
            if start_time:
                conditions.append(f"collected_at >= '{start_time.isoformat()}'")
        
        # 添加来源条件
        source = parsed_query.get('source')
        if source:
            conditions.append(f"source LIKE '%{source}%'")
        
        # 添加关键词条件
        keywords = parsed_query.get('keywords', [])
        for keyword in keywords:
            conditions.append(f"(title LIKE '%{keyword}%' OR content LIKE '%{keyword}%' OR url LIKE '%{keyword}%')")
        
        if conditions:
            sql += ' WHERE ' + ' AND '.join(conditions)
        
        sql += ' LIMIT 100;'
        
        return sql
    
    def _generate_deep_collection_sql(self, parsed_query):
        """生成deep_collection表的SQL查询"""
        sql = 'SELECT * FROM deep_collection'
        conditions = []
        
        # 添加时间范围条件
        time_range = parsed_query.get('time_range', {}).get('type')
        if time_range:
            from datetime import datetime, timedelta
            now = datetime.now()
            if time_range == 'week':
                start_time = now - timedelta(days=7)
            elif time_range == 'month':
                start_time = now - timedelta(days=30)
            elif time_range == 'quarter':
                start_time = now - timedelta(days=90)
            elif time_range == 'year':
                start_time = now - timedelta(days=365)
            else:
                start_time = None
            
            if start_time:
                conditions.append(f"collected_at >= '{start_time.isoformat()}'")
        
        # 添加状态条件
        status = parsed_query.get('status')
        if status:
            conditions.append(f"status = '{status}'")
        
        # 添加关键词条件
        keywords = parsed_query.get('keywords', [])
        for keyword in keywords:
            conditions.append(f"(title LIKE '%{keyword}%' OR content LIKE '%{keyword}%' OR url LIKE '%{keyword}%')")
        
        if conditions:
            sql += ' WHERE ' + ' AND '.join(conditions)
        
        sql += ' LIMIT 100;'
        
        return sql
    
    def _generate_stats_sql(self, parsed_query):
        """生成统计数据的SQL查询"""
        sql_parts = []
        
        # 总数量统计
        sql_parts.append('-- 总采集数量\nSELECT COUNT(*) AS total FROM collection_result;')
        
        # 深度采集数量统计
        sql_parts.append('\n-- 总深度采集数量\nSELECT COUNT(*) AS total FROM deep_collection;')
        
        # 状态分布统计
        sql_parts.append('\n-- 深度采集状态分布\nSELECT status, COUNT(*) AS count FROM deep_collection GROUP BY status;')
        
        # 来源分布统计
        sql_parts.append('\n-- 采集来源分布\nSELECT source, COUNT(*) AS count FROM collection_result GROUP BY source;')
        
        return '\n'.join(sql_parts)