import requests

def verify_memori_integration():
    """
    Verify Memori integration in the management platform
    """
    print("Verifying Memori Integration...")
    
    # 1. Check if Memori is in app.py's default_models
    try:
        from app import load_models
        models = load_models()
        memori_model = next((m for m in models if m['name'] == 'memori'), None)
        
        if memori_model:
            print("✅ Memori model found in models configuration")
            print(f"   - ID: {memori_model['id']}")
            print(f"   - Port: {memori_model['ports']}")
            print(f"   - Service Path: {memori_model['service_path']}")
            print(f"   - Start Script: {memori_model['start_script']}")
        else:
            print("❌ Memori model NOT found in models configuration")
    except Exception as e:
        print(f"❌ Error checking models configuration: {e}")

    # 2. Check if port 7080 is in app.py's port_map
    try:
        from app import get_model_port
        port = get_model_port('memori')
        if port == 7080:
            print(f"✅ Port mapping correct: memori -> {port}")
        else:
            print(f"❌ Port mapping incorrect: memori -> {port} (Expected 7080)")
    except Exception as e:
        print(f"❌ Error checking port mapping: {e}")

    # 3. Check categories_config.json
    import json
    try:
        with open('categories_config.json', 'r') as f:
            categories = json.load(f)
            bairuowei_cats = categories.get('bairuowei', [])
            memory_cat = next((c for c in bairuowei_cats if c['id'] == 'memory_model'), None)
            
            if memory_cat:
                print("✅ 'memory_model' category found in bairuowei's categories")
            else:
                print("❌ 'memory_model' category NOT found")
    except Exception as e:
        print(f"❌ Error checking categories config: {e}")

if __name__ == "__main__":
    verify_memori_integration()
