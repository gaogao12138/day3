#!/usr/bin/env python3
"""
百度新闻搜索爬虫模块
"""

import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote


def search_baidu_news(keyword, page=1, count=None):
    """
    使用百度新闻搜索爬虫
    
    Args:
        keyword: 搜索关键字
        page: 页码，默认为1
        count: 结果数量，默认为None（全部）
        
    Returns:
        搜索结果列表
    """
    # 构建百度新闻搜索URL (使用主搜索页面的新闻过滤，更稳定)
    encoded_keyword = quote(keyword)
    url = f"https://www.baidu.com/s?tn=news&rtt=4&bsst=1&cl=2&wd={encoded_keyword}&pn={(page-1)*10}&rn=10"
    
    # User-Agent池
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Safari/605.1.15',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:108.0) Gecko/20100101 Firefox/108.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:107.0) Gecko/20100101 Firefox/107.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36'
    ]
    
    # 随机选择User-Agent
    user_agent = random.choice(user_agents)
    
    # 设置请求头，模拟浏览器
    headers = {
        'User-Agent': user_agent,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Referer': 'https://www.baidu.com/',
        'Accept-Encoding': 'gzip, deflate, br',
        'Cache-Control': 'max-age=0',
        'DNT': '1',  # Do Not Track
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-User': '?1'
    }
    
    # 创建会话对象，维护Cookie
    session = requests.Session()
    
    # 代理IP列表（可根据实际情况更换）
    proxies_list = [
        # 这里可以添加实际的代理IP，格式为:
        # 'http://username:password@proxy_ip:proxy_port'
        # 例如: 'http://user:pass@123.45.67.89:8080'
    ]
    
    try:
        # 添加随机延迟，模拟真实用户行为
        time.sleep(random.uniform(1, 3))
        
        # 发送请求
        print(f"正在请求百度新闻搜索: {url}")
        print(f"使用User-Agent: {user_agent[:50]}...")
        
        # 随机选择代理IP（如果有）
        proxies = None
        if proxies_list:
            proxies = {
                'http': random.choice(proxies_list),
                'https': random.choice(proxies_list)
            }
            print(f"使用代理IP: {proxies['http'][:30]}...")
        
        # 添加请求参数，模拟真实浏览器行为
        params = {
            'tn': 'news',
            'rtt': '4',
            'bsst': '1',
            'cl': '2',
            'wd': encoded_keyword,
            'pn': (page-1)*10,
            'rn': '10',
            'ie': 'utf-8',
            't': str(int(time.time() * 1000))  # 添加时间戳，避免缓存
        }
        
        response = session.get(
            'https://www.baidu.com/s', 
            headers=headers, 
            params=params,
            timeout=15, 
            allow_redirects=True,
            proxies=proxies
        )
        response.raise_for_status()  # 检查请求是否成功
        
        # 解析HTML
        html = response.text
        
        # 检查是否被反爬虫拦截
        if "验证码" in html or "网络不给力" in html or "请输入验证码" in html or "ç½ç»ä¸ç»å" in html or "verify" in html.lower():
            print("⚠️  被百度反爬虫机制拦截，返回采集失败")
            return []  # 禁止模拟数据，返回空列表
        
        results = parse_news_result(html)
        
        # 如果没有找到结果，返回空列表
        if not results:
            print("未找到新闻结果，返回空列表")
            return []  # 无结果时返回空列表
        
        # 根据数量过滤
        if count and count > 0:
            results = results[:count]
        
        print(f"百度新闻搜索 '{keyword}' 第 {page} 页，返回 {len(results)} 条结果")
        return results
        
    except Exception as e:
        print(f"百度新闻搜索失败: {e}")
        import traceback
        traceback.print_exc()
        
        # 失败时返回空列表
        return []  # 异常时返回空列表


def parse_news_result(html):
    """
    解析百度新闻搜索结果
    
    Args:
        html: 搜索结果的HTML内容
        
    Returns:
        解析后的结果列表
    """
    results = []
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # 查找新闻结果 - 支持多种HTML结构
        # 结构1: news.baidu.com的原始结构
        news_items = soup.find_all('div', class_='result')
        
        # 结构2: www.baidu.com/s的新闻结构
        if not news_items:
            news_items = soup.find_all('div', class_='result-op c-container xpath-log new-pmd')
        
        # 结构3: 其他可能的结构
        if not news_items:
            news_items = soup.find_all('div', class_='c-container')
        
        print(f"找到 {len(news_items)} 个新闻结果")
        
        for item in news_items:
            # 标题和链接
            title_tag = item.find('h3')
            if not title_tag:
                continue
                
            a_tag = title_tag.find('a')
            if not a_tag:
                continue
                
            title = a_tag.get_text(strip=True)
            url = a_tag.get('href', '')
            
            # 摘要
            abstract = ''
            abstract_tag = item.find('div', class_='c-summary')
            if not abstract_tag:
                abstract_tag = item.find('div', class_='content')
            if not abstract_tag:
                abstract_tag = item.find('div', class_='c-abstract')
            if abstract_tag:
                abstract = abstract_tag.get_text(strip=True)
            
            # 来源和时间
            source = ''
            time_str = ''
            
            # 尝试不同的信息标签
            info_tag = item.find('p', class_='c-info')
            if not info_tag:
                info_tag = item.find('div', class_='c-info')
            if not info_tag:
                info_tag = item.find('span', class_='c-color-gray')
            
            if info_tag:
                info_text = info_tag.get_text(strip=True)
                # 处理不同格式的时间和来源
                parts = info_text.split(' ')
                if len(parts) >= 2:
                    source = parts[0]
                    time_str = parts[1]
                elif len(parts) == 1:
                    # 可能只有来源或时间
                    text = parts[0]
                    if any(char.isdigit() for char in text):
                        time_str = text
                    else:
                        source = text
            
            # 封面图片
            image = None
            img_tag = item.find('img')
            if img_tag:
                image = img_tag.get('src', '')
            
            # 只添加有标题和链接的结果
            if title and url:
                results.append({
                    '标题': title,
                    '链接': url,
                    '摘要': abstract,
                    '来源': source,
                    '时间': time_str,
                    '封面': image
                })
                print(f"✓ 解析到新闻: {title[:30]}...")
            
    except Exception as e:
        print(f"解析新闻结果失败: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"最终解析结果数量: {len(results)}")
    return results


if __name__ == "__main__":
    # 测试
    html = search_baidu_news("人工智能", 1)
    if html:
        results = parse_news_result(html)
        for i, result in enumerate(results, 1):
            print(f"\n第{i}条:")
            print(f"标题: {result.get('标题')}")
            print(f"链接: {result.get('链接')}")
            print(f"摘要: {result.get('摘要')}")
            print(f"来源: {result.get('来源')}")
            print(f"时间: {result.get('时间')}")
            print(f"封面: {result.get('封面')}")