#!/usr/bin/env python3
"""
爬虫服务层
"""

import os
import sys
import json
import importlib.util
from datetime import datetime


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
        
        # 加载Bing搜索爬虫
        try:
            BINGSEARCH_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'dist', 'bingsearch'))
            spec = importlib.util.spec_from_file_location("bingsearch", os.path.join(BINGSEARCH_PATH, "search_cli.py"))
            bingsearch = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(bingsearch)
            self.crawlers["bingsearch"] = bingsearch
        except Exception as e:
            print(f"加载Bing搜索爬虫失败: {e}")
        
        # 加载GitHub趋势爬虫
        try:
            GITHUBTRENDING_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'dist', 'githubtrending'))
            spec = importlib.util.spec_from_file_location("githubtrending", os.path.join(GITHUBTRENDING_PATH, "trending_cli.py"))
            githubtrending = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(githubtrending)
            self.crawlers["githubtrending"] = githubtrending
        except Exception as e:
            print(f"加载GitHub趋势爬虫失败: {e}")
    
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
            
            # 转换结果格式以匹配前端期望（使用中文字段名）
            formatted_results = []
            for result in results:
                formatted_result = {
                    '标题': result.get('标题', '无标题'),
                    '链接': result.get('链接', ''),
                    '摘要': result.get('摘要', ''),
                    '来源': result.get('来源', '百度搜索'),
                    '封面': result.get('封面', None)
                }
                formatted_results.append(formatted_result)
            results = formatted_results
            
            # 如果没有找到结果，返回空列表
            if not results:
                print("未找到搜索结果，返回空列表")
                return []
            
            # 限制结果数量
            if count and count > 0:
                results = results[:count]
            
            return results
        except Exception as e:
            print(f"百度搜索失败: {e}")
            import traceback
            traceback.print_exc()
            # 失败时返回空列表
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
            
            # 执行搜索 - 现在返回真实数据或空列表
            results = baidunews.search_baidu_news(keyword, page)
            if not results:
                print("未找到新闻结果或采集失败")
                return []
            
            # 限制结果数量
            if count and count > 0:
                results = results[:count]
            
            return results
        except Exception as e:
            print(f"百度新闻搜索失败: {e}")
            import traceback
            traceback.print_exc()
            # 失败时返回空列表
            return []
    

    
    def search_bing(self, keyword, page=1, count=None):
        """
        使用Bing搜索爬虫
        
        Args:
            keyword: 搜索关键字
            page: 页码，默认为1
            count: 结果数量，默认为None（全部）
            
        Returns:
            搜索结果列表
        """
        if "bingsearch" not in self.crawlers:
            return []
        
        try:
            # 使用已加载的模块
            bingsearch = self.crawlers["bingsearch"]
            
            # 执行搜索
            results = bingsearch.search_bing(keyword, page, count)
            
            # 如果没有找到结果，返回空列表
            if not results:
                print("未找到Bing搜索结果，返回空列表")
                return []
            
            return results
        except Exception as e:
            print(f"Bing搜索失败: {e}")
            import traceback
            traceback.print_exc()
            # 失败时返回空列表
            return []
    
    def get_github_trending(self, language=None, page=1, count=None):
        """
        获取GitHub趋势项目
        
        Args:
            language: 编程语言，默认为None（所有语言）
            page: 页码，默认为1
            count: 结果数量，默认为None（全部）
            
        Returns:
            趋势项目列表
        """
        if "githubtrending" not in self.crawlers:
            return []
        
        try:
            # 使用已加载的模块
            githubtrending = self.crawlers["githubtrending"]
            
            # 执行搜索
            results = githubtrending.get_github_trending(language, page, count)
            
            # 如果没有找到结果，返回空列表
            if not results:
                print("未找到GitHub趋势项目，返回空列表")
                return []
            
            return results
        except Exception as e:
            print(f"获取GitHub趋势失败: {e}")
            import traceback
            traceback.print_exc()
            # 失败时返回空列表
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
        elif "bingsearch" in crawler_name or crawler_name == "bingsearch":
            keyword = kwargs.get("keyword", "")
            page = kwargs.get("page", 1)
            count = kwargs.get("count", None)
            return self.search_bing(keyword, page, count)
        elif "githubtrending" in crawler_name or crawler_name == "githubtrending":
            language = kwargs.get("language", None)
            page = kwargs.get("page", 1)
            count = kwargs.get("count", None)
            return self.get_github_trending(language, page, count)
        return []

# 全局爬虫服务实例
crawler_service = CrawlerService()