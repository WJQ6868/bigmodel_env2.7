import json
import os

# 1. 读取现有配置
config_path = 'models_config.json'
if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        models = json.load(f)
else:
    models = []

# 2. 检查 DreamO 是否已存在
existing_dreamo = next((m for m in models if m['name'] == 'DreamO'), None)

# 3. 构建 DreamO 配置
dreamo_config = {
    "id": max([m.get('id', 0) for m in models] or [0]) + 1 if not existing_dreamo else existing_dreamo['id'],
    "name": "DreamO",
    "description": "个性化图像生成模型，支持 Reference ID/Style/IP 控制，基于 FLUX.1-dev 微调。",
    "api_url": "http://192.168.3.136:7050",
    "service_path": "/home/bairuowei/DreamO-Deployment",
    "start_script": "start_dreamo.sh",
    "stop_script": "stop_dreamo.sh",
    "status": "normal",
    "has_web": True,
    "log_path": "/home/bairuowei/DreamO-Deployment/dreamo_run.log",
    "command_details": "启动：bash start_dreamo.sh\n停止：bash stop_dreamo.sh\n端口：7050",
    "ports": "7050"
}

# 4. 更新或追加
if existing_dreamo:
    print("DreamO 已存在，更新配置...")
    # 保持 ID 不变，更新其他字段
    index = models.index(existing_dreamo)
    models[index].update(dreamo_config)
else:
    print("添加新模型 DreamO...")
    models.append(dreamo_config)

# 5. 保存
with open(config_path, 'w', encoding='utf-8') as f:
    json.dump(models, f, ensure_ascii=False, indent=2)

print("models_config.json 更新完成！")
