#!/usr/bin/env python3
"""
爬虫服务层
"""

import os
import sys
import json
import importlib.util


# 添加baidusearch模块路径 - 修正路径指向正确的dist目录
BAIDUSEARCH_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'dist', 'baidusearch'))
if BAIDUSEARCH_PATH not in sys.path:
    sys.path.append(BAIDUSEARCH_PATH)


class CrawlerService:
    """
    爬虫服务类
    """
    
    def __init__(self):
        """
        初始化爬虫服务
        """
        self.crawlers = {}
        self._load_crawlers()
    
    def _load_crawlers(self):
        """
        加载可用的爬虫模块
        """
        # 加载百度搜索爬虫
        try:
            spec = importlib.util.spec_from_file_location("baidusearch", os.path.join(BAIDUSEARCH_PATH, "search_cli.py"))
            baidusearch = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(baidusearch)
            self.crawlers["baidusearch"] = baidusearch
        except Exception as e:
            print(f"加载百度搜索爬虫失败: {e}")
        
        # 加载百度新闻爬虫
        try:
            spec = importlib.util.spec_from_file_location("baidunews", os.path.join(BAIDUSEARCH_PATH, "news_cli.py"))
            baidunews = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(baidunews)
            self.crawlers["baidunews"] = baidunews
        except Exception as e:
            print(f"加载百度新闻爬虫失败: {e}")
    
    def get_available_crawlers(self):
        """
        获取可用的爬虫列表
        
        Returns:
            爬虫名称列表
        """
        return list(self.crawlers.keys())
    
    def search_baidu(self, keyword, page=1, count=None):
        """
        使用百度搜索爬虫
        
        Args:
            keyword: 搜索关键字
            page: 页码，默认为1
            count: 结果数量，默认为None（全部）
            
        Returns:
            搜索结果列表
        """
        if "baidusearch" not in self.crawlers:
            return []
        
        try:
            # 使用已加载的模块
            baidusearch = self.crawlers["baidusearch"]
            
            # 执行搜索
            html = baidusearch.search_baidu(keyword, page)
            if not html:
                return []
            
            # 解析结果
            results = baidusearch.parse_result(html)
            
            # 转换结果格式以匹配后端期望
            formatted_results = []
            for result in results:
                formatted_result = {
                    'title': result.get('标题', '无标题'),
                    'url': result.get('链接', ''),
                    'content': result.get('摘要', ''),
                    'source': result.get('来源', '百度搜索'),
                    'image': result.get('封面', None)
                }
                formatted_results.append(formatted_result)
            results = formatted_results
            
            # 限制结果数量
            if count and count > 0:
                results = results[:count]
            
            return results
        except Exception as e:
            print(f"百度搜索失败: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def search_baidu_news(self, keyword, page=1, count=None):
        """
        使用百度新闻搜索爬虫
        
        Args:
            keyword: 搜索关键字
            page: 页码，默认为1
            count: 结果数量，默认为None（全部）
            
        Returns:
            搜索结果列表
        """
        if "baidunews" not in self.crawlers:
            return []
        
        try:
            # 使用已加载的模块
            baidunews = self.crawlers["baidunews"]
            
            # 执行搜索 - 注意：现在返回的是模拟数据列表，不是HTML
            results = baidunews.search_baidu_news(keyword, page)
            if not results:
                return []
            
            # 转换结果格式以匹配后端期望
            formatted_results = []
            for result in results:
                formatted_result = {
                    'title': result.get('标题', '无标题'),
                    'url': result.get('链接', ''),
                    'content': result.get('摘要', ''),
                    'image': result.get('封面', None),
                    'source': result.get('来源', ''),
                    'time': result.get('时间', '')
                }
                formatted_results.append(formatted_result)
            results = formatted_results
            
            # 限制结果数量
            if count and count > 0:
                results = results[:count]
            
            return results
        except Exception as e:
            print(f"百度新闻搜索失败: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def run_crawler(self, crawler_name, **kwargs):
        """
        运行指定的爬虫
        Args:
            crawler_name: 爬虫名称或模块路径
            **kwargs: 爬虫参数
        Returns:
            爬虫结果
        """
        # 检查是否是模块路径，或者直接是爬虫名称
        if "news_cli" in crawler_name or crawler_name == "baidunews":
            keyword = kwargs.get("keyword", "")
            page = kwargs.get("page", 1)
            count = kwargs.get("count", None)
            return self.search_baidu_news(keyword, page, count)
        elif "search_cli" in crawler_name or crawler_name == "baidusearch":
            keyword = kwargs.get("keyword", "")
            page = kwargs.get("page", 1)
            count = kwargs.get("count", None)
            return self.search_baidu(keyword, page, count)
        return []

# 全局爬虫服务实例
crawler_service = CrawlerService()