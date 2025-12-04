#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加 UPage 模型到 BigModel 平台
"""

import json
import os

def add_upage_to_models_config():
    """添加 UPage 到 models_config.json"""
    config_file = 'models_config.json'
    
    # 读取现有配置
    with open(config_file, 'r', encoding='utf-8') as f:
        models = json.load(f)
    
    # 创建 UPage 配置
    upage_config = {
        "id": 63,
        "name": "UPage",
        "description": "基于大模型的可视化网页构建平台，支持通过自然语言描述需求快速生成个性化、高颜值的网页。支持可视化编辑、多页面生成、标准代码导出、响应式设计等功能。集成 Ollama 本地大模型（qwen3:8b），完全本地化部署，无需外部 API。",
        "api_url": "http://192.168.3.136:7220",
        "service_path": "/home/bairuowei/upage-deployment",
        "start_script": "deploy.sh",
        "stop_script": "docker stop upage",
        "status": "normal",
        "categories": ["text_generation", "other"]
    }
    
    # 检查是否已存在
    existing_names = [m['name'] for m in models]
    if 'UPage' in existing_names:
        print("⚠️  UPage 已存在于 models_config.json")
        # 更新现有配置
        for i, model in enumerate(models):
            if model['name'] == 'UPage':
                models[i] = upage_config
                print("✅ 已更新 UPage 配置")
                break
    else:
        # 添加新配置
        models.append(upage_config)
        print("✅ 已添加 UPage 到 models_config.json")
    
    # 写回文件
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(models, f, ensure_ascii=False, indent=2)
    
    return True

def add_upage_to_user_config():
    """添加 UPage 到 user_config.json 的 bairuowei 用户"""
    config_file = 'user_config.json'
    
    # 读取现有配置
    with open(config_file, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # 检查并添加
    if 'UPage' not in config['users']['bairuowei']['models']:
        config['users']['bairuowei']['models'].append('UPage')
        print("✅ 已添加 UPage 到 bairuowei 用户的模型列表")
    else:
        print("⚠️  UPage 已存在于 bairuowei 用户的模型列表")
    
    # 写回文件
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    return True

def main():
    print("=" * 60)
    print("添加 UPage 模型到 BigModel 平台")
    print("=" * 60)
    print()
    
    # 切换到正确的目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    try:
        # 添加到 models_config.json
        print("1. 更新 models_config.json...")
        add_upage_to_models_config()
        print()
        
        # 添加到 user_config.json
        print("2. 更新 user_config.json...")
        add_upage_to_user_config()
        print()
        
        print("=" * 60)
        print("✅ UPage 模型添加完成！")
        print("=" * 60)
        print()
        print("📌 配置信息:")
        print("   模型名称: UPage")
        print("   端口号: 7220")
        print("   访问地址: http://192.168.3.136:7220")
        print("   部署目录: /home/bairuowei/upage-deployment")
        print("   分类: 文本生成 / 其他")
        print()
        print("🔄 下一步:")
        print("   1. 重启 BigModel 服务: ./restart_bigmodel.sh")
        print("   2. 访问管理平台: http://192.168.3.136:6868")
        print("   3. 登录 bairuowei 账号即可看到 UPage 模型")
        print()
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == '__main__':
    main()
