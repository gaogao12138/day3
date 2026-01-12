#!/usr/bin/env python3
"""
Bing搜索爬虫模块
"""

import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote


def search_bing(keyword, page=1, count=None):
    """
    使用Bing搜索爬虫
    
    Args:
        keyword: 搜索关键字
        page: 页码，默认为1
        count: 结果数量，默认为None（全部）
        
    Returns:
        搜索结果列表
    """
    # 构建Bing搜索URL
    encoded_keyword = quote(keyword)
    url = f"https://www.bing.com/search?q={encoded_keyword}&first={(page-1)*10+1}"
    
    # User-Agent池
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Safari/605.1.15',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:108.0) Gecko/20100101 Firefox/108.0'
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
        'Referer': 'https://www.bing.com/'
    }
    
    # 创建会话对象，维护Cookie
    session = requests.Session()
    
    try:
        # 添加随机延迟，模拟真实用户行为
        time.sleep(random.uniform(1, 2))
        
        # 发送请求
        print(f"正在请求Bing搜索: {url}")
        print(f"使用User-Agent: {user_agent[:50]}...")
        
        response = session.get(url, headers=headers, timeout=15, allow_redirects=True)
        response.raise_for_status()  # 检查请求是否成功
        
        # 解析HTML
        html = response.text
        
        # 检查是否被反爬虫拦截
        if "验证码" in html or "验证" in html or "请输入验证码" in html:
            print("⚠️  被Bing反爬虫机制拦截，返回采集失败")
            return []  # 禁止模拟数据，返回空列表
        
        results = parse_bing_result(html)
        
        # 如果没有找到结果，返回空列表
        if not results:
            print("未找到搜索结果，返回空列表")
            return []  # 无结果时返回空列表
        
        # 根据数量过滤
        if count and count > 0:
            results = results[:count]
        
        print(f"Bing搜索 '{keyword}' 第 {page} 页，返回 {len(results)} 条结果")
        return results
        
    except Exception as e:
        print(f"Bing搜索失败: {e}")
        import traceback
        traceback.print_exc()
        
        # 失败时返回空列表
        return []  # 异常时返回空列表


def parse_bing_result(html):
    """
    解析Bing搜索结果
    
    Args:
        html: 搜索结果的HTML内容
        
    Returns:
        解析后的结果列表
    """
    results = []
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # 查找搜索结果
        search_items = soup.find_all('li', class_='b_algo')
        
        print(f"找到 {len(search_items)} 个搜索结果")
        
        for item in search_items:
            # 标题和链接
            h2_tag = item.find('h2')
            if not h2_tag:
                continue
                
            a_tag = h2_tag.find('a')
            if not a_tag:
                continue
                
            title = a_tag.get_text(strip=True)
            url = a_tag.get('href', '')
            
            # 摘要
            abstract = ''
            abstract_tag = item.find('div', class_='b_caption')
            if abstract_tag:
                p_tag = abstract_tag.find('p')
                if p_tag:
                    abstract = p_tag.get_text(strip=True)
            
            # 来源
            source = ''
            cite_tag = item.find('cite')
            if cite_tag:
                source = cite_tag.get_text(strip=True)
            
            # 只添加有标题和链接的结果
            if title and url:
                results.append({
                    '标题': title,
                    '链接': url,
                    '摘要': abstract,
                    '来源': source,
                    '封面': None
                })
                print(f"✓ 解析到结果: {title[:30]}...")
        
    except Exception as e:
        print(f"解析Bing搜索结果失败: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"最终解析结果数量: {len(results)}")
    return results


if __name__ == "__main__":
    # 测试
    results = search_bing("人工智能", 1, 5)
    for i, result in enumerate(results, 1):
        print(f"\n第{i}条:")
        print(f"标题: {result.get('标题')}")
        print(f"链接: {result.get('链接')}")
        print(f"摘要: {result.get('摘要')}")
        print(f"来源: {result.get('来源')}")