#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加 PuLID 模型到 BigModel 平台
"""

import json
import os

def add_pulid_to_models_config():
    """添加 PuLID 到 models_config.json"""
    config_file = 'models_config.json'
    
    # 读取现有配置
    with open(config_file, 'r', encoding='utf-8') as f:
        models = json.load(f)
    
    # 创建 PuLID 配置
    pulid_config = {
        "id": 99,  # 使用一个新的 ID
        "name": "PuLID",
        "description": "PuLID (Pure and Lightning ID Customization) 是一个基于 SDXL 的身份定制化图像生成模型，通过对比对齐实现高保真的人物形象定制。支持人脸 ID 提取、风格化生成、提示词引导等功能。本地化部署，支持 Gradio Web 界面。",
        "api_url": "http://192.168.3.136:7110",
        "service_path": "/home/bairuowei/PuLID",
        "start_script": "start_PuLID.sh",
        "stop_script": "stop_PuLID.sh",
        "status": "normal",
        "has_web": True,
        "log_path": "/home/bairuowei/PuLID/logs/server.out",
        "command_details": "启动命令：./start_PuLID.sh\n停止命令：./stop_PuLID.sh\n查看日志：tail -f logs/server.out",
        "ports": "7110",
        "categories": ["image_generation", "face_recognition"]
    }
    
    # 检查是否已存在
    existing_names = [m['name'] for m in models]
    if 'PuLID' in existing_names:
        print("⚠️  PuLID 已存在于 models_config.json")
        # 更新现有配置
        for i, model in enumerate(models):
            if model['name'] == 'PuLID':
                models[i] = pulid_config
                print("✅ 已更新 PuLID 配置")
                break
    else:
        # 添加新配置
        models.append(pulid_config)
        print("✅ 已添加 PuLID 到 models_config.json")
    
    # 写回文件
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(models, f, ensure_ascii=False, indent=2)
    
    return True

def add_pulid_to_user_config():
    """添加 PuLID 到 user_config.json 的 bairuowei 用户"""
    config_file = 'user_config.json'
    
    # 读取现有配置
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # 检查并添加
    if 'PuLID' not in config['users']['bairuowei']['models']:
        config['users']['bairuowei']['models'].append('PuLID')
        print("✅ 已添加 PuLID 到 bairuowei 用户的模型列表")
    else:
        print("⚠️  PuLID 已存在于 bairuowei 用户的模型列表")
    
    # 写回文件
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    return True

def main():
    print("=" * 60)
    print("添加 PuLID 模型到 BigModel 平台")
    print("=" * 60)
    print()
    
    # 切换到正确的目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    try:
        # 添加到 models_config.json
        print("1. 更新 models_config.json...")
        add_pulid_to_models_config()
        print()
        
        # 添加到 user_config.json
        print("2. 更新 user_config.json...")
        add_pulid_to_user_config()
        print()
        
        print("=" * 60)
        print("✅ PuLID 模型添加完成！")
        print("=" * 60)
        print()
        print("📌 配置信息:")
        print("   模型名称: PuLID")
        print("   端口号: 7110")
        print("   访问地址: http://192.168.3.136:7110")
        print("   部署目录: /home/bairuowei/PuLID")
        print("   分类: 图像生成 / 人脸识别")
        print()
        print("🔄 下一步:")
        print("   1. 重启 BigModel 服务: ./restart_bigmodel.sh")
        print("   2. 访问管理平台: http://192.168.3.136:6868")
        print("   3. 登录 bairuowei 账号即可看到 PuLID 模型")
        print()
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    main()
