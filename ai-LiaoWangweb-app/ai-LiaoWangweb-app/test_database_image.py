#!/usr/bin/env python3
"""
验证数据库中是否存储了图片URL
"""
import os
import sys

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from app.models import CollectionResult, CollectionTask

def test_database_image_storage():
    """测试数据库中是否正确存储了图片URL"""
    print("=== 验证数据库中是否存储了图片URL ===")
    
    with app.app_context():
        # 查询所有采集结果
        results = CollectionResult.query.all()
        
        if not results:
            print("数据库中没有采集结果")
            return
        
        print(f"数据库中共有 {len(results)} 条采集结果:")
        print("-" * 80)
        
        # 统计有图片和无图片的结果数量
        with_image = 0
        without_image = 0
        
        for i, result in enumerate(results, 1):
            task = CollectionTask.query.get(result.task_id)
            task_info = f"任务ID: {result.task_id}, 关键字: {task.keyword if task else '未知'}"
            
            print(f"\n第{i}条结果:")
            print(f"标题: {result.title}")
            print(f"{task_info}")
            print(f"图片URL: {result.image}")
            
            if result.image:
                with_image += 1
                print(f"状态: ✅ 有图片 ({len(result.image)} 字符)")
            else:
                without_image += 1
                print(f"状态: ❌ 无图片")
        
        print("-" * 80)
        print(f"统计结果:")
        print(f"总结果数: {len(results)}")
        print(f"有图片的结果: {with_image}")
        print(f"无图片的结果: {without_image}")
        print(f"图片覆盖率: {with_image / len(results) * 100:.1f}%")
        print("-" * 80)
        print("测试完成")

if __name__ == "__main__":
    test_database_image_storage()
