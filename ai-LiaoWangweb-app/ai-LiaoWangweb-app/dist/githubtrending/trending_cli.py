#!/usr/bin/env python3
"""
GitHub趋势爬虫模块
"""

import requests
from bs4 import BeautifulSoup
import time
import random


def get_github_trending(language=None, page=1, count=None):
    """
    获取GitHub趋势项目
    
    Args:
        language: 编程语言，默认为None（所有语言）
        page: 页码，默认为1
        count: 结果数量，默认为None（全部）
        
    Returns:
        趋势项目列表
    """
    # 构建GitHub趋势URL
    if language:
        url = f"https://github.com/trending/{language}"
    else:
        url = "https://github.com/trending"
    
    # User-Agent池
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.3 Safari/605.1.15',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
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
        'Referer': 'https://github.com/'
    }
    
    # 创建会话对象，维护Cookie
    session = requests.Session()
    
    try:
        # 添加随机延迟，模拟真实用户行为
        time.sleep(random.uniform(1, 2))
        
        # 发送请求
        print(f"正在请求GitHub趋势: {url}")
        print(f"使用User-Agent: {user_agent[:50]}...")
        
        response = session.get(url, headers=headers, timeout=15, allow_redirects=True)
        response.raise_for_status()  # 检查请求是否成功
        
        # 解析HTML
        html = response.text
        
        results = parse_github_trending(html)
        
        # 如果没有找到结果，返回空列表
        if not results:
            print("未找到GitHub趋势项目，返回空列表")
            return []  # 无结果时返回空列表
        
        # 根据数量过滤
        if count and count > 0:
            results = results[:count]
        
        print(f"GitHub趋势 {'(' + language + ')' if language else ''} 返回 {len(results)} 个项目")
        return results
        
    except Exception as e:
        print(f"获取GitHub趋势失败: {e}")
        import traceback
        traceback.print_exc()
        
        # 失败时返回空列表
        return []  # 异常时返回空列表


def parse_github_trending(html):
    """
    解析GitHub趋势页面
    
    Args:
        html: 页面HTML内容
        
    Returns:
        解析后的趋势项目列表
    """
    results = []
    
    try:
        soup = BeautifulSoup(html, 'html.parser')
        
        # 查找趋势项目
        trend_items = soup.find_all('article', class_='Box-row')
        
        print(f"找到 {len(trend_items)} 个GitHub趋势项目")
        
        for item in trend_items:
            # 标题和链接
            h2_tag = item.find('h2')
            if not h2_tag:
                continue
                
            a_tag = h2_tag.find('a')
            if not a_tag:
                continue
                
            title = a_tag.get_text(strip=True).replace('\n', '').replace('  ', ' ')
            url = a_tag.get('href', '')
            if url:
                url = f"https://github.com{url}"
            
            # 描述
            description = ''
            p_tag = item.find('p', class_='col-9')
            if p_tag:
                description = p_tag.get_text(strip=True)
            
            # 编程语言
            language = ''
            lang_tag = item.find('span', itemprop='programmingLanguage')
            if lang_tag:
                language = lang_tag.get_text(strip=True)
            
            # 星标数
            stars = ''
            star_tag = item.find('a', href=lambda href: href and '/stargazers' in href)
            if star_tag:
                stars = star_tag.get_text(strip=True)
            
            # 只添加有标题和链接的结果
            if title and url:
                results.append({
                    '标题': title,
                    '链接': url,
                    '摘要': description,
                    '来源': f"GitHub Trending{', ' + language if language else ''}",
                    '封面': None,
                    'stars': stars
                })
                print(f"✓ 解析到项目: {title[:30]}...")
        
    except Exception as e:
        print(f"解析GitHub趋势失败: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"最终解析结果数量: {len(results)}")
    return results


if __name__ == "__main__":
    # 测试
    results = get_github_trending("python", 1, 5)
    for i, result in enumerate(results, 1):
        print(f"\n第{i}条:")
        print(f"标题: {result.get('标题')}")
        print(f"链接: {result.get('链接')}")
        print(f"摘要: {result.get('摘要')}")
        print(f"来源: {result.get('来源')}")
        print(f"星标数: {result.get('stars')}")