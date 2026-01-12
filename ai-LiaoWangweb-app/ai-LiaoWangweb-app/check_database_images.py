#!/usr/bin/env python3
"""
检查数据库中是否存储了图片URL
"""

from app import app, db
from app.models import CollectionTask, CollectionResult

def check_database_images():
    """检查数据库中的图片URL"""
    with app.app_context():
        try:
            # 获取所有采集任务
            tasks = CollectionTask.query.all()
            print(f"数据库中共有 {len(tasks)} 个采集任务")
            
            for task in tasks:
                print(f"\n任务 ID: {task.id}, 关键字: {task.keyword}, 状态: {task.status}")
                print(f"创建时间: {task.created_at}, 完成时间: {task.completed_at}")
                print(f"结果数量: {task.result_count}")
                
                # 获取任务的所有结果
                results = CollectionResult.query.filter_by(task_id=task.id).all()
                print(f"实际结果数量: {len(results)}")
                
                for i, result in enumerate(results, 1):
                    print(f"\n第{i}条结果:")
                    print(f"标题: {result.title}")
                    print(f"图片URL: {result.image}")
                    print(f"是否有图片URL: {'是' if result.image else '否'}")
            
            # 统计有图片的结果数量
            all_results = CollectionResult.query.all()
            results_with_images = [r for r in all_results if r.image]
            print(f"\n\n统计:")
            print(f"总结果数: {len(all_results)}")
            print(f"有图片的结果数: {len(results_with_images)}")
            print(f"图片覆盖率: {len(results_with_images)/len(all_results)*100:.2f}%" if all_results else "无结果")
            
        except Exception as e:
            print(f"查询失败: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    print("检查数据库中的图片URL...")
    check_database_images()