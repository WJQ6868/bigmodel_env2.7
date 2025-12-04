#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加ComfyUI个人部署到模型管理系统
"""

import json
import re
import shutil
from datetime import datetime

def backup_files():
    """备份原始文件"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # 备份app.py
    shutil.copy('/home/bairuowei/bigmodel_env/app.py', 
                f'/home/bairuowei/bigmodel_env/app.py.backup_{timestamp}')
    
    # 备份models_config.json
    shutil.copy('/home/bairuowei/bigmodel_env/models_config.json',
                f'/home/bairuowei/bigmodel_env/models_config.json.backup_{timestamp}')
    
    print(f"✅ 已备份文件（时间戳: {timestamp}）")

def add_port_to_app_py():
    """在app.py的port_map中添加ComfyUI端口"""
    app_py_path = '/home/bairuowei/bigmodel_env/app.py'
    
    with open(app_py_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找port_map位置，在"Fogsight": 7330后面添加
    # 使用正则表达式找到"Fogsight": 7330,这一行
    pattern = r'(\s*"Fogsight":\s*7330,)'
    replacement = r'\1\n        "ComfyUI-Personal": 7100,'
    
    new_content = re.sub(pattern, replacement, content)
    
    if new_content != content:
        with open(app_py_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("✅ 已在app.py的port_map中添加: \"ComfyUI-Personal\": 7100")
        return True
    else:
        print("⚠️  未找到合适的位置插入端口配置")
        return False

def add_model_to_config():
    """在models_config.json中添加ComfyUI模型配置"""
    config_path = '/home/bairuowei/bigmodel_env/models_config.json'
    
    with open(config_path, 'r', encoding='utf-8') as f:
        models = json.load(f)
    
    # 创建ComfyUI模型配置
    comfyui_model = {
        "id": 71,
        "name": "ComfyUI-Personal",
        "description": "ComfyUI 是一个强大的基于节点的Stable Diffusion工作流GUI。支持节点式可视化构建AI图像生成流程，高度灵活可定制。支持Stable Diffusion、SDXL、LoRA、ControlNet、IP-Adapter等多种模型。已配置使用NAS共享模型目录（600GB资源），包含flux1-dev、dreamshaper、anything-v5等多个checkpoint模型，支持图像生成、图像编辑、动画制作等多种功能。",
        "api_url": "http://192.168.3.136:7100",
        "service_path": "/home/bairuowei/comfyui_model",
        "start_script": "start_ComfyUI.sh",
        "stop_script": "stop_ComfyUI.sh",
        "status": "normal",
        "has_web": True,
        "log_path": "/home/bairuowei/comfyui_model/comfyui.log",
        "command_details": "启动：./start_ComfyUI.sh\n停止：./stop_ComfyUI.sh\nWeb界面：http://192.168.3.136:7100\n\n功能特点：\n- 节点式工作流：可视化构建AI图像生成流程\n- 模型支持：Stable Diffusion、SDXL、LoRA、ControlNet等\n- 高性能：优化的内存管理和GPU利用率\n- 模型资源：使用NAS共享600GB模型库\n\n环境配置：\n- Python: 3.10.19\n- PyTorch: 2.5.1+cu121\n- CUDA: 12.2\n- GPU: NVIDIA RTX 4090 (48GB显存)\n- 虚拟环境：comfyui_env（独立隔离）\n\n模型挂载：\n- 本地路径：/home/bairuowei/comfyui_model/ComfyUI/models\n- NAS路径：/mnt/nas_smb/appuser/bigmodel/ComfyUI/models\n- 挂载方式：符号链接（symlink）\n- 可用模型：flux1-dev-fp8、dreamshaper_8、anything-v5等\n\n适用场景：\n- AI图像生成\n- 图像编辑与修复\n- 风格迁移\n- ControlNet控制生成\n- 动画制作（AnimateDiff）\n- 高分辨率放大\n\n注意事项：\n- 模型目录依赖NAS挂载，确保NAS可用\n- 首次使用可直接选择已有模型，无需下载\n- 支持自定义工作流和节点扩展",
        "ports": "7100",
        "port": 7100,
        "user_type": "bairuowei",
        "categories": [
            "text_to_image",
            "image_to_image",
            "image_processing"
        ],
        "port_active": True,
        "real_status": "running"
    }
    
    # 添加到模型列表
    models.append(comfyui_model)
    
    # 保存配置
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(models, f, indent=2, ensure_ascii=False)
    
    print(f"✅ 已在models_config.json中添加ComfyUI模型配置（ID: 71）")
    return True

def verify_addition():
    """验证添加是否成功"""
    print("\n" + "="*60)
    print("验证添加结果")
    print("="*60)
    
    # 验证port_map
    with open('/home/bairuowei/bigmodel_env/app.py', 'r', encoding='utf-8') as f:
        content = f.read()
        if '"ComfyUI-Personal": 7100' in content:
            print("✅ port_map配置正确")
        else:
            print("❌ port_map配置未找到")
    
    # 验证models_config.json
    with open('/home/bairuowei/bigmodel_env/models_config.json', 'r', encoding='utf-8') as f:
        models = json.load(f)
        comfyui_models = [m for m in models if m.get('name') == 'ComfyUI-Personal']
        if comfyui_models:
            print("✅ models_config.json配置正确")
            print(f"   - 模型ID: {comfyui_models[0]['id']}")
            print(f"   - 端口: {comfyui_models[0]['port']}")
            print(f"   - 用户类型: {comfyui_models[0]['user_type']}")
        else:
            print("❌ models_config.json配置未找到")
    
    print("="*60)

def main():
    print("="*60)
    print("添加ComfyUI-Personal到模型管理系统")
    print("="*60)
    
    try:
        # 1. 备份文件
        backup_files()
        
        # 2. 添加端口到app.py
        port_added = add_port_to_app_py()
        
        # 3. 添加模型配置
        model_added = add_model_to_config()
        
        # 4. 验证
        verify_addition()
        
        if port_added and model_added:
            print("\n🎉 ComfyUI-Personal添加成功！")
            print("\n下一步操作：")
            print("1. 重启bigmodel服务：cd /home/bairuowei/bigmodel_env && ./restart_bigmodel.sh")
            print("2. 访问管理界面查看新添加的ComfyUI模型卡片")
            print("3. 点击'打开网页'按钮即可访问ComfyUI Web界面")
        else:
            print("\n⚠️  添加过程中遇到问题，请检查日志")
    
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
