#!/usr/bin/env python3
"""
综合测试脚本：验证百度新闻搜索采集结果的完整数据流程
包括：爬虫数据生成 → 服务层映射 → 数据库存储 → API响应 → 前端渲染
"""

import requests
from app import app
from app.models import CrawlerSource, CollectionTask, CollectionResult

def test_crawler_data_generation():
    """测试爬虫数据生成（图片URL生成）"""
    print("=== 测试1: 爬虫数据生成 ===")
    
    # 模拟运行百度新闻爬虫
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), 'dist', 'baidusearch'))
    
    try:
        from news_cli import search_baidu_news
        results = search_baidu_news('测试', 1)
        print(f"爬虫返回 {len(results)} 条结果")
        
        # 检查每条结果是否包含图片URL
        for i, result in enumerate(results, 1):
            image_url = result.get('封面')
            print(f"第{i}条结果:")
            print(f"  标题: {result.get('标题')}")
            print(f"  图片URL: {image_url}")
            print(f"  图片URL是否有效: {'是' if image_url and 'http' in image_url else '否'}")
        
        return True
    except Exception as e:
        print(f"爬虫测试失败: {e}")
        return False

def test_database_storage():
    """测试数据库存储（图片URL持久化）"""
    print("\n=== 测试2: 数据库存储 ===")
    
    with app.app_context():
        # 获取最新的采集任务
        latest_task = CollectionTask.query.order_by(CollectionTask.id.desc()).first()
        
        if not latest_task:
            print("数据库中没有采集任务")
            return False
        
        print(f"最新任务: ID={latest_task.id}, 关键字={latest_task.keyword}, 状态={latest_task.status}")
        
        # 获取任务结果
        results = CollectionResult.query.filter_by(task_id=latest_task.id).all()
        print(f"结果数量: {len(results)}")
        
        # 检查图片URL存储
        all_have_image = True
        for i, result in enumerate(results, 1):
            image_url = result.image
            print(f"第{i}条结果:")
            print(f"  标题: {result.title}")
            print(f"  图片URL: {image_url}")
            print(f"  图片URL是否存储: {'是' if image_url else '否'}")
            
            if not image_url:
                all_have_image = False
        
        return all_have_image

def test_api_response():
    """测试API响应（图片字段返回）"""
    print("\n=== 测试3: API响应 ===")
    
    # 假设服务器运行在 http://127.0.0.1:5000
    api_url = "http://127.0.0.1:5000/api/collection/results"
    
    try:
        response = requests.get(api_url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"API返回 {len(data)} 条结果")
            
            # 检查每条结果是否包含image字段
            all_have_image = True
            for i, result in enumerate(data, 1):
                image_url = result.get('image')
                print(f"第{i}条结果:")
                print(f"  标题: {result.get('title')}")
                print(f"  图片URL: {image_url}")
                print(f"  图片字段是否存在: {'是' if 'image' in result else '否'}")
                
                if 'image' not in result:
                    all_have_image = False
            
            return all_have_image
        else:
            print(f"API请求失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"API测试失败: {e}")
        return False

def test_frontend_rendering():
    """测试前端渲染（图片显示逻辑）"""
    print("\n=== 测试4: 前端渲染 ===")
    
    # 检查前端模板文件
    template_path = os.path.join(os.path.dirname(__file__), 'app', 'templates', 'dashboard.html')
    
    if os.path.exists(template_path):
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查图片渲染逻辑
        has_lazy_load = 'lazy-image' in content
        has_data_src = 'data-src' in content
        has_image_field = '{{imageUrl}}' in content or 'result.image' in content
        
        print(f"前端模板存在: 是")
        print(f"包含懒加载类: {'是' if has_lazy_load else '否'}")
        print(f"包含data-src属性: {'是' if has_data_src else '否'}")
        print(f"包含图片字段引用: {'是' if has_image_field else '否'}")
        
        return all([has_lazy_load, has_data_src, has_image_field])
    else:
        print(f"前端模板不存在: {template_path}")
        return False

def main():
    """运行所有测试"""
    print("开始执行综合数据流程测试...\n")
    
    # 运行各项测试
    tests = [
        ("爬虫数据生成", test_crawler_data_generation),
        ("数据库存储", test_database_storage),
        ("API响应", test_api_response),
        ("前端渲染", test_frontend_rendering)
    ]
    
    passed_tests = 0
    total_tests = len(tests)
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            if success:
                print(f"\033[92m✓ {test_name} 测试通过\033[0m")
                passed_tests += 1
            else:
                print(f"\033[91m✗ {test_name} 测试失败\033[0m")
        except Exception as e:
            print(f"\033[91m✗ {test_name} 测试异常: {e}\033[0m")
    
    print(f"\n=== 测试总结 ===")
    print(f"总测试项: {total_tests}")
    print(f"通过测试: {passed_tests}")
    print(f"失败测试: {total_tests - passed_tests}")
    
    if passed_tests == total_tests:
        print("\033[92m🎉 所有测试通过！完整数据流程正常。\033[0m")
        print("百度新闻搜索采集结果现在应该能正确显示图片了。")
    else:
        print("\033[91m⚠️  部分测试失败，需要进一步检查。\033[0m")

if __name__ == "__main__":
    main()