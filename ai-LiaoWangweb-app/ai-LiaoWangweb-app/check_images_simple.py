from app import app
from app.models import CollectionTask, CollectionResult

with app.app_context():
    # 获取最新的采集任务
    latest_task = CollectionTask.query.order_by(CollectionTask.id.desc()).first()
    if latest_task:
        print(f"最新任务 ID: {latest_task.id}, 关键字: {latest_task.keyword}")
        print(f"状态: {latest_task.status}, 创建时间: {latest_task.created_at}")
        
        # 获取该任务的所有结果
        results = CollectionResult.query.filter_by(task_id=latest_task.id).all()
        print(f"结果数量: {len(results)}")
        
        # 检查每个结果的图片URL
        for i, result in enumerate(results, 1):
            print(f"\n第{i}条结果:")
            print(f"标题: {result.title}")
            print(f"图片URL: {result.image}")
            print(f"是否有图片URL: {'是' if result.image else '否'}")
    else:
        print("数据库中没有采集任务")