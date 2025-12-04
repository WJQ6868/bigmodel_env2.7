#!/usr/bin/env python3
"""添加 MOSS-Speech 模型到配置文件"""
import json
import os

# 读取 models_config.json
with open('models_config.json', 'r', encoding='utf-8') as f:
    models_config = json.load(f)

# 检查是否已存在
existing = [m for m in models_config if m.get('name') == 'MOSS-Speech']
if existing:
    print("MOSS-Speech 已存在于 models_config.json 中")
else:
    # 获取下一个 ID
    max_id = max(m.get('id', 0) for m in models_config)
    next_id = max_id + 1
    
    # 创建新模型配置
    moss_speech_config = {
        "id": next_id,
        "name": "MOSS-Speech",
        "description": "端到端语音到语音大语言模型，无需文本中转。显存需求约15-20GB，基于Qwen3-8B，支持直接的语音对话、情感理解、上下文感知等功能。采用流式生成技术，实现自然流畅的语音交互，适用于智能语音助手、客服系统、语音内容生成等场景。",
        "api_url": "http://192.168.3.136:7170",
        "service_path": "/home/bairuowei/MOSS-Speech-Deployment",
        "start_script": "scripts/start_moss_speech.sh",
        "stop_script": "scripts/stop_moss_speech.sh",
        "status": "normal",
        "has_web": True,
        "log_path": "/home/bairuowei/MOSS-Speech-Deployment/logs/moss_speech.log",
        "command_details": "启动：cd /home/bairuowei/MOSS-Speech-Deployment/scripts && bash start_moss_speech.sh\n停止：pkill -f gradio_demo.py\nWeb界面：http://192.168.3.136:7170\n功能：语音对话、情感理解、上下文感知\n模型：MOSS-Speech (基于 Qwen3-8B)",
        "ports": "7170",
        "port": 7170,
        "user_type": "bairuowei",
        "gpu_id": 0,
        "categories": [
            "ai_chat",
            "audio_to_audio"
        ]
    }
    
    # 添加到配置
    models_config.append(moss_speech_config)
    
    # 保存
    with open('models_config.json', 'w', encoding='utf-8') as f:
        json.dump(models_config, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 已添加 MOSS-Speech 到 models_config.json (ID: {next_id})")

# 读取 user_config.json
with open('user_config.json', 'r', encoding='utf-8') as f:
    user_config = json.load(f)

# 检查 bairuowei 用户的模型列表
if 'MOSS-Speech' in user_config['users']['bairuowei']['models']:
    print("MOSS-Speech 已存在于 bairuowei 用户的模型列表中")
else:
    # 添加到 bairuowei 用户的模型列表
    user_config['users']['bairuowei']['models'].append('MOSS-Speech')
    
    # 保存
    with open('user_config.json', 'w', encoding='utf-8') as f:
        json.dump(user_config, f, ensure_ascii=False, indent=4)
    
    print("✅ 已将 MOSS-Speech 添加到 bairuowei 用户的模型列表")

print("\n✅ MOSS-Speech 模型配置完成！")
print("📝 模型信息:")
print("   - 名称: MOSS-Speech")
print("   - 端口: 7170")
print("   - 用户: bairuowei")
print("   - GPU: 0")
print("   - 服务路径: /home/bairuowei/MOSS-Speech-Deployment")
print("\n🔄 请重启 bigmodel_env 服务以应用更改:")
print("   cd /home/bairuowei/bigmodel_env")
print("   bash restart_bigmodel.sh")
