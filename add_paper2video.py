#!/usr/bin/env python3
"""
添加 Paper2Video 模型到 bigmodel_env
"""
import json
import os
from datetime import datetime

# 配置文件路径
MODELS_CONFIG_FILE = '/home/bairuowei/bigmodel_env/models_config.json'
BACKUP_SUFFIX = f'.backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}'

# Paper2Video 模型配置
PAPER2VIDEO_CONFIG = {
    "id": 102,
    "name": "Paper2Video",
    "description": "学术论文转演示视频模型。支持 LaTeX 和 PDF 输入，自动生成幻灯片、字幕、语音和视频。支持本地大模型（Qwen3:8b、DeepSeek-R1:8b、Gemma3:4b）和云端 API（Gemini、OpenAI）。完全免费使用本地模型，数据隐私安全。",
    "api_url": "http://192.168.3.136:7060",
    "service_path": "/home/bairuowei/Paper2Video-Deployment",
    "start_script": "start_Paper2Video_local.sh",
    "stop_script": "stop_Paper2Video.sh",
    "status": "normal",
    "has_web": True,
    "log_path": "/home/bairuowei/Paper2Video-Deployment/logs",
    "command_details": "启动：./start_Paper2Video_local.sh\n停止：./stop_Paper2Video.sh\n端口：7060\n说明：学术论文转演示视频，支持本地模型和云端API",
    "ports": "7060",
    "port": 7060,
    "user_type": "bairuowei",
    "categories": [
        "text_to_video",
        "document_processing",
        "ai_presentation"
    ]
}

def backup_config():
    """备份配置文件"""
    if os.path.exists(MODELS_CONFIG_FILE):
        backup_file = MODELS_CONFIG_FILE + BACKUP_SUFFIX
        with open(MODELS_CONFIG_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
        with open(backup_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ 配置文件已备份到: {backup_file}")
        return True
    else:
        print(f"❌ 配置文件不存在: {MODELS_CONFIG_FILE}")
        return False

def load_config():
    """加载配置文件"""
    with open(MODELS_CONFIG_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_config(config):
    """保存配置文件"""
    with open(MODELS_CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def check_if_exists(config):
    """检查 Paper2Video 是否已存在"""
    for model in config:
        if model.get('name') == 'Paper2Video' or model.get('id') == 102:
            return True
    return False

def find_max_id(config):
    """找到最大的 ID"""
    max_id = 0
    for model in config:
        model_id = model.get('id', 0)
        if model_id > max_id:
            max_id = model_id
    return max_id

def add_paper2video():
    """添加 Paper2Video 到配置"""
    print("=" * 60)
    print("添加 Paper2Video 到 bigmodel_env")
    print("=" * 60)
    
    # 1. 备份配置
    print("\n1. 备份配置文件...")
    if not backup_config():
        return False
    
    # 2. 加载配置
    print("\n2. 加载配置文件...")
    try:
        config = load_config()
        print(f"✅ 成功加载，当前有 {len(config)} 个模型")
    except Exception as e:
        print(f"❌ 加载配置失败: {e}")
        return False
    
    # 3. 检查是否已存在
    print("\n3. 检查 Paper2Video 是否已存在...")
    if check_if_exists(config):
        print("⚠️  Paper2Video 已存在，将更新配置")
        # 删除旧配置
        config = [m for m in config if m.get('name') != 'Paper2Video' and m.get('id') != 102]
    else:
        print("✅ Paper2Video 不存在，将添加新配置")
    
    # 4. 确定 ID
    max_id = find_max_id(config)
    if PAPER2VIDEO_CONFIG['id'] <= max_id:
        PAPER2VIDEO_CONFIG['id'] = max_id + 1
        print(f"⚠️  ID 冲突，使用新 ID: {PAPER2VIDEO_CONFIG['id']}")
    
    # 5. 添加配置
    print(f"\n4. 添加 Paper2Video 配置 (ID: {PAPER2VIDEO_CONFIG['id']})...")
    config.append(PAPER2VIDEO_CONFIG)
    
    # 6. 保存配置
    print("\n5. 保存配置文件...")
    try:
        save_config(config)
        print(f"✅ 配置已保存，现在有 {len(config)} 个模型")
    except Exception as e:
        print(f"❌ 保存配置失败: {e}")
        return False
    
    # 7. 验证
    print("\n6. 验证配置...")
    try:
        verify_config = load_config()
        if check_if_exists(verify_config):
            print("✅ Paper2Video 已成功添加到配置")
        else:
            print("❌ 验证失败，Paper2Video 未找到")
            return False
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        return False
    
    return True

def print_summary():
    """打印配置摘要"""
    print("\n" + "=" * 60)
    print("Paper2Video 配置信息")
    print("=" * 60)
    print(f"ID: {PAPER2VIDEO_CONFIG['id']}")
    print(f"名称: {PAPER2VIDEO_CONFIG['name']}")
    print(f"描述: {PAPER2VIDEO_CONFIG['description']}")
    print(f"API URL: {PAPER2VIDEO_CONFIG['api_url']}")
    print(f"服务路径: {PAPER2VIDEO_CONFIG['service_path']}")
    print(f"启动脚本: {PAPER2VIDEO_CONFIG['start_script']}")
    print(f"停止脚本: {PAPER2VIDEO_CONFIG['stop_script']}")
    print(f"端口: {PAPER2VIDEO_CONFIG['port']}")
    print(f"分类: {', '.join(PAPER2VIDEO_CONFIG['categories'])}")
    print(f"用户: {PAPER2VIDEO_CONFIG['user_type']}")
    print("=" * 60)

def main():
    """主函数"""
    print_summary()
    
    if add_paper2video():
        print("\n" + "🎉" * 30)
        print("✅ Paper2Video 已成功添加到 bigmodel_env！")
        print("🎉" * 30)
        
        print("\n📝 后续步骤:")
        print("1. 重启 bigmodel_env 服务:")
        print("   cd /home/bairuowei/bigmodel_env")
        print("   bash restart_bigmodel.sh")
        print("")
        print("2. 访问 bigmodel_env 界面:")
        print("   http://192.168.3.136:5000")
        print("")
        print("3. 在界面中找到 Paper2Video 模型卡片")
        print("")
        print("4. 点击启动按钮或直接访问:")
        print("   http://192.168.3.136:7060")
        
        return 0
    else:
        print("\n❌ 添加失败，请检查错误信息")
        return 1

if __name__ == "__main__":
    exit(main())
