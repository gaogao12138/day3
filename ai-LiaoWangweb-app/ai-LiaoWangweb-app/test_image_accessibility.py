#!/usr/bin/env python3
"""
测试图片URL的可访问性
"""
import requests
from dist.baidusearch import news_cli

def test_image_url_accessibility():
    """测试生成的图片URL是否可访问"""
    print("=== 测试图片URL的可访问性 ===")
    
    # 生成测试数据
    keyword = "人工智能"
    raw_results = news_cli.search_baidu_news(keyword, 1)
    
    if not raw_results:
        print("没有获取到测试数据")
        return
    
    print(f"测试百度新闻爬虫生成的图片URL ({len(raw_results)} 条结果):")
    print("-" * 80)
    
    for i, result in enumerate(raw_results, 1):
        image_url = result.get('封面')
        print(f"\n第{i}条结果:")
        print(f"标题: {result.get('标题')}")
        print(f"图片URL: {image_url}")
        
        if image_url:
            try:
                # 测试URL是否可访问
                response = requests.get(image_url, timeout=5)
                if response.status_code == 200:
                    print(f"状态: ✅ 可访问 (状态码: {response.status_code})")
                    print(f"内容类型: {response.headers.get('Content-Type')}")
                else:
                    print(f"状态: ❌ 不可访问 (状态码: {response.status_code})")
            except Exception as e:
                print(f"状态: ❌ 访问错误: {str(e)}")
        else:
            print("状态: ❌ 图片URL为空")
    
    print("-" * 80)
    print("测试完成")

if __name__ == "__main__":
    test_image_url_accessibility()
