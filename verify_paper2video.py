#!/usr/bin/env python3
"""
验证 Paper2Video 是否在 bigmodel_env 中正确显示
"""
import requests
import json

BASE_URL = "http://localhost:6868"

def check_models_api():
    """检查模型 API"""
    print("=" * 60)
    print("检查模型 API")
    print("=" * 60)
    
    try:
        # 尝试获取模型列表
        response = requests.get(f"{BASE_URL}/api/models", timeout=10)
        if response.status_code == 200:
            models = response.json()
            print(f"✅ 成功获取模型列表，共 {len(models)} 个模型")
            
            # 查找 Paper2Video
            paper2video = None
            for model in models:
                if model.get('name') == 'Paper2Video' or model.get('port') == 7060:
                    paper2video = model
                    break
            
            if paper2video:
                print("\n✅ 找到 Paper2Video！")
                print(f"   ID: {paper2video.get('id')}")
                print(f"   名称: {paper2video.get('name')}")
                print(f"   端口: {paper2video.get('port')}")
                print(f"   状态: {paper2video.get('status')}")
                print(f"   URL: {paper2video.get('api_url')}")
                return True
            else:
                print("\n❌ 未找到 Paper2Video")
                print("   可能原因:")
                print("   1. 配置文件未正确加载")
                print("   2. 服务需要重启")
                return False
        else:
            print(f"❌ API 返回错误: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return False

def check_config_file():
    """检查配置文件"""
    print("\n" + "=" * 60)
    print("检查配置文件")
    print("=" * 60)
    
    try:
        with open('/home/bairuowei/bigmodel_env/models_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print(f"✅ 配置文件加载成功，共 {len(config)} 个模型")
        
        # 查找 Paper2Video
        paper2video = None
        for model in config:
            if model.get('name') == 'Paper2Video':
                paper2video = model
                break
        
        if paper2video:
            print("\n✅ 配置文件中找到 Paper2Video")
            print(f"   ID: {paper2video.get('id')}")
            print(f"   端口: {paper2video.get('port')}")
            return True
        else:
            print("\n❌ 配置文件中未找到 Paper2Video")
            return False
    except Exception as e:
        print(f"❌ 读取配置文件失败: {e}")
        return False

def check_service():
    """检查服务状态"""
    print("\n" + "=" * 60)
    print("检查服务状态")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/", timeout=10)
        if response.status_code == 200:
            print("✅ bigmodel_env 服务正在运行")
            print(f"   URL: {BASE_URL}")
            return True
        else:
            print(f"❌ 服务返回错误: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 无法连接到服务: {e}")
        return False

def main():
    """主函数"""
    print("\n" + "🔍" * 30)
    print("Paper2Video 验证工具")
    print("🔍" * 30 + "\n")
    
    results = []
    
    # 1. 检查服务
    results.append(("服务运行", check_service()))
    
    # 2. 检查配置文件
    results.append(("配置文件", check_config_file()))
    
    # 3. 检查 API
    results.append(("模型API", check_models_api()))
    
    # 总结
    print("\n" + "=" * 60)
    print("验证总结")
    print("=" * 60)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name:15s} {status}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\n总计: {passed}/{total} 检查通过")
    
    if passed == total:
        print("\n🎉 Paper2Video 已正确配置！")
        print("\n访问地址:")
        print(f"   bigmodel_env: http://192.168.3.136:6868")
        print(f"   Paper2Video: http://192.168.3.136:7060")
    else:
        print("\n⚠️  存在问题，建议:")
        if not results[0][1]:
            print("   1. 检查 bigmodel_env 服务是否运行")
            print("      ps aux | grep app.py")
        if not results[1][1]:
            print("   2. 检查配置文件是否正确")
            print("      cat /home/bairuowei/bigmodel_env/models_config.json | grep Paper2Video")
        if not results[2][1]:
            print("   3. 重启 bigmodel_env 服务")
            print("      cd /home/bairuowei/bigmodel_env && bash restart_bigmodel.sh")

if __name__ == "__main__":
    main()
