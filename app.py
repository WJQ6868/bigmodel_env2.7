from flask import Flask, render_template, request, jsonify, session, redirect, url_for, Response
from api_models import call_model, get_available_models
import re
import subprocess
import json
import os
import time
import socket
import psutil
from datetime import datetime


# 项目版本
VERSION = "2.6.0"
RELEASE_DATE = "2025-12-04"

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.secret_key = 'bigmodel_admin_secret_key_2024'
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

@app.context_processor
def inject_globals():
    return {'version': VERSION, 'release_date': RELEASE_DATE}

@app.after_request
def add_no_cache_headers(response):
    ct = response.headers.get('Content-Type', '')
    if any(x in ct for x in ['text/html', 'text/css', 'application/javascript']):
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response

# 管理员账号配置
ADMIN_CONFIG = {
    "username": "wjq",
    "password": "wjq"
}

# appuser账号配置
APPUSER_CONFIG = {
    "username": "appuser",
    "password": "appuser@2008.com"
}

# bairuowei账号配置
BAIRUOWEI_CONFIG = {
    "username": "bairuowei",
    "password": "bairuowei@123"
}

# 大模型配置数据 - 现在存储在JSON文件中
MODELS_FILE = 'models_config.json'


def get_model_user(service_path):
    """根据服务路径判断模型属于哪个用户"""
    if service_path.startswith('/home/appuser'):
        return 'appuser', APPUSER_CONFIG
    else:
        return 'bairuowei', BAIRUOWEI_CONFIG
def load_models():
    """加载模型配置"""
    if os.path.exists(MODELS_FILE):
        with open(MODELS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        # 默认模型配置 - 包含所有11个模型，使用正确的启动脚本
        default_models = [
            {
                "id": 1,
                "name": "index-ttx2",
                "description": "文字转语音模型",
                "api_url": "http://192.168.3.136:17861",
                "service_path": "/home/bairuowei/index-tts",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 2,
                "name": "facefusion",
                "description": "视频换脸模型",
                "api_url": "http://192.168.3.136:7866",
                "service_path": "/home/bairuowei/facefusion_project/facefusion",
                "start_script": "start_api.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 3,
                "name": "LatentSync",
                "description": "对口型模型",
                "api_url": "http://192.168.3.136:7860",
                "service_path": "/home/bairuowei/LatentSync",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 4,
                "name": "FireRedTTS2",
                "description": "文转语音双人对话模型",
                "api_url": "http://192.168.3.136:7850",
                "service_path": "/home/bairuowei/FireRedTTS2",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 5,
                "name": "InspireMusic",
                "description": "音乐生成模型",
                "api_url": "http://192.168.3.136:7840",
                "service_path": "/home/bairuowei/InspireMusic-Deployment",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 6,
                "name": "Deep-Live-Cam",
                "description": "图片、视频换脸模型",
                "api_url": "http://192.168.3.136:7830",
                "service_path": "/home/bairuowei/Deep-Live-Cam",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 7,
                "name": "deploy_wan2.2",
                "description": "文生视频、图生视频模型",
                "api_url": "http://192.168.3.136:7820",
                "service_path": "/home/bairuowei/deploy_wan2.2",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 8,
                "name": "HunyuanVideo-Avatar",
                "description": "数字人模型",
                "api_url": "http://192.168.3.136:7810",
                "service_path": "/home/bairuowei/HunyuanVideo-Avatar",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 9,
                "name": "OpenAvatarChat",
                "description": "数字人聊天模型",
                "api_url": "http://192.168.3.136:8282/ui",
                "service_path": "/home/bairuowei/OpenAvatarChat",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 10,
                "name": "videofactory-server",
                "description": "用户管理和权限控制",
                "api_url": "http://192.168.3.136:8000",
                "service_path": "/home/bairuowei/videofactory-server",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 11,
                "name": "OmniAvatar",
                "description": "虚拟形象视频生成系统",
                "api_url": "http://192.168.3.136:7800",
                "service_path": "/home/bairuowei/OmniAvatar",
                "start_script": "start.sh",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 12,
                "name": "ACE-Step-Deployment",
                "description": "音乐模型",
                "api_url": "http://192.168.3.136:7790",
                "service_path": "/home/bairuowei/ACE-Step-Deployment",
                "start_script": "python check_download_status.py",
                "stop_script": "stop.sh",
                "status": "normal"
            },
            {
                "id": 13,
                "name": "CosyVoice",
                "description": "方言模型",
                "api_url": "http://192.168.3.136:50004",
                "service_path": "/home/appuser/bigmodel/CosyVoice",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": True,
                "log_path": "/home/appuser/bigmodel/CosyVoice/server.log",
                "command_details": "指定50004端口运行方言模型命令：python webui.py --port 50004 --model_dir pretrained_models/CosyVoice-300M-Instruct\n启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "50000,50001,50002,50004"
            },
            {
                "id": 14,
                "name": "FunASR",
                "description": "语音识别模型",
                "api_url": "http://192.168.3.136:48001",
                "service_path": "/home/appuser/bigmodel/FunASR/runtime/python/http",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": True,
                "log_path": "/home/appuser/bigmodel/FunASR/runtime/python/http/server.log",
                "command_details": "启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "48001"
            },
            {
                "id": 15,
                "name": "ComfyUI",
                "description": "图像生成模型",
                "api_url": "http://192.168.3.136:28000",
                "service_path": "/home/appuser/bigmodel/ComfyUI",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": True,
                "log_path": "/home/appuser/bigmodel/ComfyUI/server.log",
                "command_details": "启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "28000"
            },
            {
                "id": 16,
                "name": "MuseTalk",
                "description": "视频生成模型",
                "api_url": "http://192.168.3.136:7860",
                "service_path": "/home/appuser/bigmodel/MuseTalk",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": False,
                "log_path": "/home/appuser/bigmodel/MuseTalk/server.log",
                "command_details": "启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "7860"
            },
            {
                "id": 17,
                "name": "OpenCut",
                "description": "视频剪辑模型",
                "api_url": "http://192.168.3.136:7861",
                "service_path": "/home/appuser/bigmodel/OpenCut",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": False,
                "log_path": "/home/appuser/bigmodel/OpenCut/server.log",
                "command_details": "启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "7861"
            },
            {
                "id": 18,
                "name": "Qwen-Image",
                "description": "图像理解模型",
                "api_url": "http://192.168.3.136:7862",
                "service_path": "/home/appuser/bigmodel/Qwen-Image",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": False,
                "log_path": "/home/appuser/bigmodel/Qwen-Image/server.log",
                "command_details": "启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "7862"
            },
            {
                "id": 19,
                "name": "SenseVoice",
                "description": "语音理解模型",
                "api_url": "http://192.168.3.136:7863",
                "service_path": "/home/appuser/bigmodel/SenseVoice",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": False,
                "log_path": "/home/appuser/bigmodel/SenseVoice/server.log",
                "command_details": "启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "7863"
            },
            {
                "id": 20,
                "name": "ollama",
                "description": "本地大语言模型",
                "api_url": "http://192.168.3.136:11434",
                "service_path": "/home/appuser/bigmodel/ollama",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": False,
                "log_path": "/home/appuser/bigmodel/ollama/server.log",
                "command_details": "启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "11434"
            },
            {
                "id": 21,
                "name": "xinference",
                "description": "推理服务框架",
                "api_url": "http://192.168.3.136:9997",
                "service_path": "/home/appuser/bigmodel/xinference",
                "start_script": "service.sh start",
                "stop_script": "service.sh stop",
                "status": "normal",
                "has_web": False,
                "log_path": "/home/appuser/bigmodel/xinference/server.log",
                "command_details": "启动：service.sh start\n状态：service.sh status\n停止：service.sh stop\n监控：service.sh monitor",
                "ports": "9997"
            },
            {
                "id": 22,
                "name": "LabelStudio",
                "description": "数据标注平台",
                "api_url": "http://192.168.3.136:7270",
                "service_path": "/home/bairuowei/LabelStudio-Deployment",
                "start_script": "start_label_studio.sh",
                "stop_script": "stop_label_studio.sh",
                "status": "normal",
                "has_web": True,
                "log_path": "/home/bairuowei/LabelStudio-Deployment/logs",
                "command_details": "启动：./start_label_studio.sh\n停止：./stop_label_studio.sh\n检查环境：./check_env.sh\n测试部署：./test_deployment.sh",
                "ports": "7270"
            }
,
            {
                "id": 23,
                "name": "MagicQuill",
                "description": "多模态交互绘图模型，融合涂鸦、指令生成高质量图像。基于SD1.5，支持LLaVA视觉理解，提供Gradio Web界面，适用于创意设计和图像编辑。",
                "api_url": "http://192.168.3.136:7140",
                "service_path": "/home/bairuowei/magic_quill_model/MagicQuill-main",
                "start_script": "start_magicquill_7140.sh",
                "stop_script": "stop.sh",
                "status": "normal",
                "has_web": True,
                "log_path": "/home/bairuowei/magic_quill_model/MagicQuill-main",
                "command_details": "启动：./start_magicquill_7140.sh\n停止：pkill -f gradio_run.py\n环境：conda activate magic_quill_new\n说明：多模态交互绘图，端口7140",
                "ports": "7140"
            },
            {
                "id": 24,
                "name": "memori",
                "description": "Memori记忆模型，为LLM提供持久化、可查询的记忆能力。支持SQL-Native存储，自动实体提取和关系映射，实现跨会话上下文保持。",
                "api_url": "http://192.168.3.136:7080",
                "service_path": "/home/bairuowei/memori",
                "start_script": "start_memori.sh",
                "stop_script": "stop_memori.sh",
                "status": "normal",
                "has_web": True,
                "log_path": "/home/bairuowei/memori/memori.log",
                "command_details": "启动：./start_memori.sh\n停止：./stop_memori.sh\n端口：7080\n说明：Memori记忆层服务",
                "ports": "7080"
            },
            {
                "id": 25,
                "name": "DreamO",
                "description": "个性化图像生成模型，支持 Reference ID/Style/IP 控制，基于 FLUX.1-dev 微调。",
                "api_url": "http://192.168.3.136:7050",
                "service_path": "/home/bairuowei/DreamO-Deployment",
                "start_script": "start_dreamo.sh",
                "stop_script": "stop_dreamo.sh",
                "status": "normal",
                "has_web": True,
                "log_path": "/home/bairuowei/DreamO-Deployment/dreamo_run.log",
                "command_details": "启动：./start_dreamo.sh\n停止：./stop_dreamo.sh\n端口：7050\n说明：个性化图像生成，支持 Reference ID/Style/IP 控制",
                "ports": "7050"
            }
        ]
        save_models(default_models)
        return default_models

def save_models(models):
    """保存模型配置"""
    with open(MODELS_FILE, 'w', encoding='utf-8') as f:
        json.dump(models, f, ensure_ascii=False, indent=2)

def get_next_id():
    """获取下一个ID"""
    models = load_models()
    if not models:
        return 1
    return max(model['id'] for model in models) + 1

def kill_processes_by_port(port, model_name=None):
    """根据端口杀死进程，支持模型名称过滤"""
    try:
        # 使用lsof查找占用端口的进程，获取更详细的信息
        result = subprocess.run(["lsof", "-i", f":{port}"], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            lines = result.stdout.strip().split("\n")[1:]  # 跳过标题行
            for line in lines:
                parts = line.split()
                if len(parts) >= 2:
                    pid = parts[1]
                    command = parts[0]
                    
                    # 如果指定了模型名称，检查进程是否属于该模型
                    if model_name:
                        # 检查进程命令是否包含模型相关的关键词
                        model_keywords = {
                            "LatentSync": ["latentsync", "latent", "sync"],
                            "MuseTalk": ["musetalk", "muse", "talk"],
                            "index-ttx2": ["index-ttx2", "index", "ttx2"],
                            "facefusion": ["facefusion", "face", "fusion"],
                            "ComfyUI": ["comfyui", "comfy", "ui"],
                            "CosyVoice": ["cosyvoice", "cosy", "voice"],
                            "FunASR": ["funasr", "fun", "asr"]
                        }
                        
                        keywords = model_keywords.get(model_name, [model_name.lower()])
                        if not any(keyword in command.lower() for keyword in keywords):
                            print(f"Skipping process {pid} ({command}) - not related to {model_name}")
                            continue
                    
                    # 先尝试优雅停止
                    subprocess.run(["kill", "-TERM", pid], capture_output=True, timeout=5)
                    time.sleep(2)
                    
                    # 检查进程是否还在运行
                    check_result = subprocess.run(["kill", "-0", pid], capture_output=True)
                    if check_result.returncode == 0:
                        # 进程还在运行，强制杀死
                        subprocess.run(["kill", "-9", pid], capture_output=True)
                        print(f"Force killed process {pid} ({command}) on port {port}")
                    else:
                        print(f"Gracefully stopped process {pid} ({command}) on port {port}")
                        
    except Exception as e:
        print(f"Error killing processes on port {port}: {e}")
def get_model_port(model_name):
    """获取模型对应的端口"""
    port_map = {
       
        "Index-tts2": 17861,
        "facefusion": 7866,
        "LatentSync": 7860,
        "FireRedTTS2": 7850,
        "InspireMusic": 7840,
        "Deep-Live-Cam": 7830,
        "deploy_wan2.2": 7820,
        "HunyuanVideo-Avatar": 7810,
        "OpenAvatarChat": 8282,
        "videofactory-server": 8000,
        "OmniAvatar": 7800,
        "ACE-Step-Deployment": 7790,
        "CosyVoice": 50004,
        "FunASR": 48001,
        "Whisper-ASR": 7300,
        "ComfyUI": 8188,
        "MuseTalk": 60000,
        "OpenCut": 7861,
        "Qwen-Image": 7862,
        "SenseVoice": 7863,
        "ollama": 11434,
        "xinference": 9997,
        "VoxCPM": 7760,
        "Linly-Dubbing": 7730,
        "LivePortrait": 7710,
        "Sonic": 7700,
        "Kokoro": 7680,
        "NeuTTS-Air": 7670,
        "Qwen3-VL": 7660,
        "HanziGen": 7740,
        "VibeVoice": 7650,
        "Hallo": 7640,
        "DocStrange": 7630,
        "MSST-WebUI": 7620,
        "UVR-WebUI": 7610,
        "DeepSeek-OCR": 7600,
        "AIPyApp": 7590,
        "Stable-Diffusion-WebUI": 7000,
        "Qwen-Image-Edit-2509": 7581,
        "HunyuanImage-2.1": 7580,
        "MaxKB智能客服平台": 7550,
        "Dia-1.6B": 7520,
        "Anime-Llasa-3B-Captions": 7510,
        "Higgs-Audio-v2": 7500,
        "Sentence-Transformers": 7490,
        "LongCat-Video": 7480,
        "InternVideo2.5": 7470,
        "SoulX-Podcast": 7460,
        "BEN2-BackgroundRemove": 7420,
        "MatAnyone": 7390,
        "FunClip": 7370,
        "PP-MattingV2": 7400,
        "MODNet": 7380,
        "MoodNet": 7410,
        "NUWAX": 7360,
        "smart-excalidraw": 7350,
        "SkyReels-V2": 7340,
        "Fogsight": 7330,
        "ComfyUI-Personal": 7100,
        "LLaMA-Factory": 7290,
        "LabelStudio": 7270,
        "Agent-S": 7250,
        "Step-Audio-EditX": 7240,
        "Pipecat": 7230,
        "UPage": 7220,
        "FLUX图像生成器": 7200,
        "PSHuman": 7160,
        "AutoClip": 7181,
        "MOSS-Speech": 7170,
        "DiffRhythm2": 7150,
        "MagicQuill": 7140,
        "IOPaint": 7130,
        "Z-Image-Turbo": 7120,
        "PuLID": 7110,
        "DeepAnalyze": 7070,
        "memori": 7080,
        "Paper2Video": 7060,
        "DreamO": 7050,
        "LightX2V": 7040,
    }
    return port_map.get(model_name)

def check_port_status(port):
    """检查端口是否被激活"""
    try:
        # 尝试连接本地回环地址
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('127.0.0.1', port))
        sock.close()
        if result == 0:
            return True
        
        # 如果本地回环失败，尝试局域网地址
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('192.168.3.136', port))
        sock.close()
        return result == 0
    except:
        return False

def get_mock_gpu_info():
    """返回模拟的GPU信息（当nvidia-smi不可用时）"""
    import logging
    logging.warning("⚠️  nvidia-smi不可用，使用模拟GPU数据 - 请检查NVIDIA驱动")
    return [
        {
            'gpu_id': 0,
            'name': 'GPU 0 (驱动异常 - 需修复)',
            'memory_used': 0,
            'memory_total': 49140,
            'memory_percent': 0.0,
            'utilization': 0,
            'error': True
        },
        {
            'gpu_id': 1,
            'name': 'GPU 1 (驱动异常 - 需修复)',
            'memory_used': 0,
            'memory_total': 49140,
            'memory_percent': 0.0,
            'utilization': 0,
            'error': True
        }
    ]

def get_gpu_memory_info():
    """获取GPU显存使用情况"""
    try:
        # 尝试使用nvidia-smi获取GPU信息
        result = subprocess.run(['nvidia-smi', '--query-gpu=index,name,memory.used,memory.total,utilization.gpu', '--format=csv,noheader,nounits'], 
                              capture_output=True, text=True, timeout=5)
        # 检查返回码和输出内容
        if result.returncode == 0 and 'Failed to initialize NVML' not in result.stdout and 'Driver/library version mismatch' not in result.stdout:
            lines_data = result.stdout.strip().split('\n')
            gpu_info = []
            for line in lines_data:
                if line.strip():
                    parts = line.split(', ')
                    if len(parts) >= 5:
                        gpu_id = int(parts[0])
                        name = parts[1]
                        used = int(parts[2])
                        total = int(parts[3])
                        utilization = int(parts[4])
                        gpu_info.append({
                            'gpu_id': gpu_id,
                            'name': name,
                            'memory_used': used,
                            'memory_total': total,
                            'memory_percent': round((used / total) * 100, 1),
                            'utilization': utilization
                        })
            return gpu_info if gpu_info else get_mock_gpu_info()
        else:
            # nvidia-smi失败，返回模拟数据
            return get_mock_gpu_info()
    except Exception as e:
        # 任何异常都返回模拟数据
        import logging
        logging.error(f"获取GPU信息失败: {str(e)}")
        return get_mock_gpu_info()


    except:
        return []

def get_model_real_status(model):
    """获取模型的真实状态（基于端口检测）"""
    port = get_model_port(model['name'])
    if port:
        port_active = check_port_status(port)
        return 'active' if port_active else 'inactive'
    return 'unknown'

def get_gpu_models_usage():
    """自动发现所有GPU进程（包括bairuowei和appuser用户）
    返回: {gpu_id: [{'name': model_name, 'memory_used': X, 'memory_percent': Y}]}
    """
    try:
        # 获取所有GPU信息
        gpu_info = get_gpu_memory_info()
        if not gpu_info:
            return {0: [], 1: []}
        
        # 获取所有GPU进程
        result = subprocess.run(['nvidia-smi', '--query-compute-apps=pid,process_name,gpu_uuid,used_memory', 
                               '--format=csv,noheader,nounits'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode != 0:
            return {0: [], 1: []}
        
        # 获取GPU UUID映射
        gpu_uuids = []
        gpu_result = subprocess.run(['nvidia-smi', '--query-gpu=uuid', '--format=csv,noheader,nounits'], 
                                  capture_output=True, text=True, timeout=5)
        if gpu_result.returncode == 0:
            gpu_uuids = [line.strip() for line in gpu_result.stdout.strip().split('\n') if line.strip()]
        
        gpu_processes = {}
        for gpu in gpu_info:
            gpu_processes[gpu['gpu_id']] = {}  # {model_name: memory}
        
        for line in result.stdout.strip().split('\n'):
            if not line.strip():
                continue
                
            parts = line.split(', ')
            if len(parts) >= 4:
                pid, process_name, gpu_uuid, used_memory = parts[0].strip(), parts[1].strip(), parts[2].strip(), int(parts[3].strip())
                
                # 确定GPU ID
                gpu_id = None
                for i, uuid in enumerate(gpu_uuids):
                    if uuid == gpu_uuid:
                        gpu_id = i
                        break
                
                if gpu_id is None or gpu_id not in gpu_processes:
                    continue
                
                # 获取用户信息和完整命令行
                try:
                    user_result = subprocess.run(['ps', '-p', pid, '-o', 'user,args', '--no-headers'], 
                                               capture_output=True, text=True, timeout=2)
                    if user_result.returncode != 0:
                        continue
                    
                    user_line = user_result.stdout.strip()
                    parts = user_line.split(None, 1)
                    user = parts[0] if parts else "unknown"
                    cmdline = parts[1] if len(parts) > 1 else process_name
                    
                    # 尝试获取工作目录（可能失败）
                    pwd_result = subprocess.run(['pwdx', pid], 
                                              capture_output=True, text=True, timeout=2)
                    pwd = ""
                    if pwd_result.returncode == 0:
                        pwd_line = pwd_result.stdout.strip()
                        if ':' in pwd_line:
                            pwd = pwd_line.split(':', 1)[1].strip()
                    
                    # 推断模型名称
                    model_name = None
                    
                    if pwd:
                        # 从工作目录提取
                        if '/home/bairuowei/' in pwd:
                            model_name = pwd.replace('/home/bairuowei/', '').split('/')[0]
                        elif '/home/appuser/bigmodel/' in pwd:
                            model_name = pwd.replace('/home/appuser/bigmodel/', '').split('/')[0]
                        elif '/home/appuser/' in pwd:
                            model_name = pwd.replace('/home/appuser/', '').split('/')[0]
                    
                    if not model_name:
                        # 从命令行推断
                        if 'scripts.api' in cmdline or 'scripts/api' in cmdline:
                            model_name = "Stable-Diffusion-API"
                        elif 'gradio_app' in cmdline:
                            model_name = "LatentSync"
                        elif 'webui.py' in cmdline:
                            if '--port 17861' in cmdline or 'index-tts' in pwd:
                                model_name = "index-ttx2"
                            else:
                                model_name = "WebUI"
                        elif 'app.py' in cmdline and 'voxcpm' in cmdline.lower():
                            model_name = "VoxCPM"
                        elif user == "appuser":
                            # appuser的未识别进程，使用进程名
                            model_name = f"appuser-{process_name}"
                        else:
                            # 跳过无法识别的进程
                            continue
                    
                    # 清理模型名称
                    if model_name:
                        # 移除后缀如-deployment, -Deployment等
                        model_name = re.sub(r'-(deployment|Deployment)$', '', model_name)
                        model_name = re.sub(r'-(server|Server)$', '', model_name)
                        
                        # 累加同一模型的显存
                        if model_name in gpu_processes[gpu_id]:
                            gpu_processes[gpu_id][model_name] += used_memory
                        else:
                            gpu_processes[gpu_id][model_name] = used_memory
                
                except Exception as e:
                    # print(f"处理PID {pid}失败: {e}")
                    pass
        
        # 转换为最终格式
        final_gpu_models = {}
        for gpu_id, models_dict in gpu_processes.items():
            final_gpu_models[gpu_id] = []
            total_memory = gpu_info[gpu_id]['memory_total'] if gpu_id < len(gpu_info) else 49140
            for model_name, memory_used in models_dict.items():
                memory_percent = round((memory_used / total_memory) * 100, 1) if total_memory > 0 else 0.0
                final_gpu_models[gpu_id].append({
                    'name': model_name,
                    'memory_used': memory_used,
                    'memory_percent': memory_percent
                })
        
        return final_gpu_models
    
    except Exception as e:
        print(f"获取GPU模型使用情况失败: {e}")
        import traceback
        traceback.print_exc()
        return {0: [], 1: []}

def get_model_gpu_usage(model_name, selected_gpu_id=None):
    """获取特定模型的GPU使用情况"""
    try:
        # 获取所有GPU信息
        gpu_info = get_gpu_memory_info()
        if not gpu_info:
            return None
        
        # 检查模型是否在运行
        port = get_model_port(model_name)
        if not port or not check_port_status(port):
            return None
        
        # 如果指定了GPU ID，使用指定的GPU，否则检测实际使用的GPU
        if selected_gpu_id is not None and selected_gpu_id < len(gpu_info):
            gpu_id = selected_gpu_id
        else:
                # 检测模型实际使用的GPU
                gpu_id_list = detect_model_actual_gpu(model_name)
                if gpu_id_list and len(gpu_id_list) > 0:
                    # 使用检测到的第一个GPU
                    gpu_id = gpu_id_list[0]
                else:
                    # 如果检测失败，使用默认分配策略
                    model_gpu_mapping = {
                        "index-ttx2": 0,
                        "facefusion": 0,
                        "LatentSync": 1,  # 修改为默认使用GPU 1
                        "FireRedTTS2": 0,
                        "InspireMusic": 0,
                        "Deep-Live-Cam": 0,
                        "deploy_wan2.2": 1,
                        "HunyuanVideo-Avatar": 1,
                        "OpenAvatarChat": 1,
                        "videofactory-server": 1,
                        "OmniAvatar": 1,
                        "ACE-Step-Deployment": 0,
                        "CosyVoice": 1,
                        "FunASR": 0,
                        "ComfyUI": 0,
                        "MuseTalk": 1,
                        "OpenCut": 1,
                        "Qwen-Image": 1,
                        "SenseVoice": 0,
                        "ollama": 0,
                        "xinference": 1,
                        "Linly-Dubbing": 0,
                        "LivePortrait": 1,
                        "Sonic": 0,
                    }
                    gpu_id = model_gpu_mapping.get(model_name, 0)
        
        if gpu_id < len(gpu_info):
            gpu_data = gpu_info[gpu_id].copy()
            
            # 获取该模型实际使用的GPU显存
            model_memory_used, model_memory_percent = get_model_actual_gpu_usage(model_name, gpu_id)
            
            gpu_data['model_memory_used'] = model_memory_used
            gpu_data['model_memory_percent'] = round(model_memory_percent, 1)
            
            return gpu_data
        else:
            return gpu_info[0] if gpu_info else None
    except Exception as e:
        print(f"获取模型GPU使用情况失败: {e}")
        return None

def get_model_actual_gpu_usage(model_name, gpu_id):
    """获取模型实际使用的GPU显存（仅统计bairuowei的模型）"""
    try:
        # 获取GPU进程信息
        result = subprocess.run(['nvidia-smi', '--query-compute-apps=pid,process_name,gpu_uuid,used_memory', '--format=csv,noheader,nounits'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode != 0:
            return 0, 0.0
        
        # 获取GPU UUID列表
        gpu_uuids = []
        gpu_result = subprocess.run(['nvidia-smi', '--query-gpu=uuid', '--format=csv,noheader,nounits'], 
                                  capture_output=True, text=True, timeout=5)
        if gpu_result.returncode == 0:
            gpu_uuids = [line.strip() for line in gpu_result.stdout.strip().split('\n') if line.strip()]
        
        if gpu_id >= len(gpu_uuids):
            return 0, 0.0
        
        target_gpu_uuid = gpu_uuids[gpu_id]
        
        # 查找该模型的进程
        model_processes = []
        for line in result.stdout.strip().split('\n'):
            if line.strip():
                parts = line.split(', ')
                if len(parts) >= 4:
                    pid, process_name, gpu_uuid, used_memory = parts[0], parts[1], parts[2], parts[3]
                    if gpu_uuid == target_gpu_uuid:
                        # 通过PID获取完整的命令行
                        try:
                            cmdline_result = subprocess.run(['ps', '-p', pid, '-o', 'args', '--no-headers'], 
                                                          capture_output=True, text=True, timeout=2)
                            pwdx_result = subprocess.run(['pwdx', pid], 
                                                        capture_output=True, text=True, timeout=2)
                            
                            if cmdline_result.returncode == 0:
                                full_cmdline = cmdline_result.stdout.strip()
                                
                                # 获取进程工作目录并拼接
                                if pwdx_result.returncode == 0:
                                    pwd_line = pwdx_result.stdout.strip()
                                    if ':' in pwd_line:
                                        pwd = pwd_line.split(':', 1)[1].strip()
                                        full_cmdline = pwd + " " + full_cmdline
                                
                                # 检查命令行是否包含模型相关的关键词
                                # 使用更宽松的匹配条件
                                if is_model_process(full_cmdline, model_name):
                                    model_processes.append({
                                        'pid': int(pid),
                                        'process_name': process_name,
                                        'used_memory': int(used_memory)
                                    })
                        except:
                            pass
        
        # 计算该模型使用的总显存
        total_memory_used = sum(proc['used_memory'] for proc in model_processes)
        
        # 获取GPU总显存
        gpu_info = get_gpu_memory_info()
        if gpu_id < len(gpu_info):
            total_memory = gpu_info[gpu_id]['memory_total']
            memory_percent = (total_memory_used / total_memory) * 100 if total_memory > 0 else 0.0
            return total_memory_used, memory_percent
        
        return total_memory_used, 0.0
        
    except Exception as e:
        print(f"获取模型GPU使用情况失败: {e}")
        return 0, 0.0

def detect_model_actual_gpu(model_name):
    """检测模型实际使用的GPU（仅检测bairuowei的模型）
    返回: GPU ID列表，例如 [0] 或 [0, 1]，如果未检测到则返回 []
    """
    try:
        # 获取GPU进程信息
        result = subprocess.run(['nvidia-smi', '--query-compute-apps=pid,process_name,gpu_uuid,used_memory', '--format=csv,noheader,nounits'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode != 0:
            return []
        
        # 获取GPU UUID列表
        gpu_uuids = []
        gpu_result = subprocess.run(['nvidia-smi', '--query-gpu=uuid', '--format=csv,noheader,nounits'], 
                                  capture_output=True, text=True, timeout=5)
        if gpu_result.returncode == 0:
            gpu_uuids = [line.strip() for line in gpu_result.stdout.strip().split('\n') if line.strip()]
        
        # 收集该模型使用的所有GPU
        detected_gpus = set()
        
        # 查找该模型的进程
        for line in result.stdout.strip().split('\n'):
            if line.strip():
                parts = line.split(', ')
                if len(parts) >= 4:
                    pid, process_name, gpu_uuid, used_memory = parts[0], parts[1], parts[2], parts[3]
                    
                    # 通过PID获取完整的命令行和工作目录
                    try:
                        cmdline_result = subprocess.run(['ps', '-p', pid, '-o', 'args', '--no-headers'], 
                                                      capture_output=True, text=True, timeout=2)
                        pwdx_result = subprocess.run(['pwdx', pid], 
                                                    capture_output=True, text=True, timeout=2)
                        
                        full_cmdline = ""
                        if cmdline_result.returncode == 0:
                            full_cmdline = cmdline_result.stdout.strip()
                        
                        # 获取进程工作目录
                        pwd = ""
                        if pwdx_result.returncode == 0:
                            pwd_line = pwdx_result.stdout.strip()
                            if ':' in pwd_line:
                                pwd = pwd_line.split(':', 1)[1].strip()
                                full_cmdline = pwd + " " + full_cmdline
                        
                        # 检查完整命令行是否包含模型相关的关键词
                        # 只检测bairuowei用户的进程
                        if pwd and "/home/bairuowei/" in pwd and is_model_process(full_cmdline, model_name):
                            # 找到该进程使用的GPU ID
                            for i, uuid in enumerate(gpu_uuids):
                                if uuid == gpu_uuid:
                                    detected_gpus.add(i)
                    except:
                        pass
        
        return sorted(list(detected_gpus))
        
    except Exception as e:
        print(f"检测模型GPU失败: {e}")
        return []

def is_model_process(process_name, model_name):
    """判断进程是否属于指定模型（仅检测bairuowei的模型）"""
    process_name_lower = process_name.lower()
    model_name_lower = model_name.lower()
    
    # 仅包含bairuowei用户的模型
    model_keywords = {
        "latentsync": ["gradio_app", "gradio", "latentsync"],
        "facefusion": ["facefusion", "fusion_api_server"],
        "index-ttx2": ["webui.py", "port 17860", "port 17861", "index-ttx2"],
        "fireredtts2": ["gradio_demo", "firered"],
        "inspiremusic": ["inspire", "music"],
        "deep-live-cam": ["web_interface", "deep_live"],
        "deploy_wan2.2": ["web_ui", "wan"],
        "hunyuanvideo-avatar": ["gradio", "hunyuan"],
        "openavatarchat": ["openavatar", "chat"],
        "videofactory-server": ["videofactory", "manage.py runserver"],
        "omniavatar": ["omniavatar", "gradio_app.py", "port 7800"],
        "ace-step-deployment": ["simple_music_demo", "ace-step"],
        "liveportrait": ["liveportrait", "port 7710", "app.py"],
        "voxcpm": ["voxcpm", "port 7760"],
        "voxcpm-deployment": ["voxcpm", "app.py"],
        "linly-dubbing": ["linly", "dubbing", "port 7730"],
        "sonic": ["sonic", "gradio_app", "port 7700"],
        "hallo": ["hallo", "gradio_app", "port 7640"],
        "docstrange": ["docstrange", "app.py", "port 7630"],
        "msst-webui": ["msst-webui", "webui.py", "port 7620"],
        "uvr-webui": ["uvr", "webui", "port 7610"],
        "diffrhythm2": ["diffrhythm2", "gradio_app", "/home/bairuowei/diffrhythm2-deployment/repo/diffrhythm2", "port 7150"]
    }
    
    keywords = model_keywords.get(model_name_lower, [])
    
    # 如果模型不在bairuowei的列表中，直接返回False（不统计appuser的模型）
    if not keywords:
        return False
    
    # 特殊处理一些模型
    if model_name_lower == "latentsync":
        return "gradio_app" in process_name_lower or "latentsync" in process_name_lower
    
    if model_name_lower == "index-ttx2":
        return "webui.py" in process_name_lower and ("port 17860" in process_name_lower or "port 17861" in process_name_lower)
    
    if model_name_lower == "videofactory-server":
        return "manage.py runserver" in process_name_lower or "videofactory" in process_name_lower
    
    if model_name_lower == "ace-step-deployment":
        return "acestep" in process_name_lower and "port 7790" in process_name_lower
    
    if model_name_lower == "liveportrait":
        return ("liveportrait" in process_name_lower or "port 7710" in process_name_lower) and "app.py" in process_name_lower
    
    if model_name_lower == "voxcpm":
        return "voxcpm" in process_name_lower or "port 7760" in process_name_lower
    
    if model_name_lower == "linly-dubbing":
        return ("linly" in process_name_lower or "dubbing" in process_name_lower or "port 7730" in process_name_lower)
    
    if model_name_lower == "sonic":
        return ("/home/bairuowei/sonic" in process_name_lower or "sonic" in process_name_lower) and "gradio_app" in process_name_lower
    
    if model_name_lower == "omniavatar":
        # 匹配主进程 (gradio_app.py) 和推理子进程 (scripts/inference.py)
        return "/home/bairuowei/omniavatar" in process_name_lower and ("gradio_app.py" in process_name_lower or "scripts/inference.py" in process_name_lower)
    
    if model_name_lower == "hallo":
        return "/home/bairuowei/hallo" in process_name_lower and ("gradio_app" in process_name_lower or "port 7640" in process_name_lower)
    
    if model_name_lower == "docstrange":
        return "/home/bairuowei/docstrange" in process_name_lower and "app.py" in process_name_lower
    
    if model_name_lower == "msst-webui":
        return "/home/bairuowei/msst-webui" in process_name_lower and "webui.py" in process_name_lower
    
    if model_name_lower == "uvr-webui":
        return "/home/bairuowei/uvr" in process_name_lower and "webui" in process_name_lower
    
    # 对于其他模型，使用关键词匹配（更宽松的匹配）
    return any(keyword in process_name_lower for keyword in keywords)

@app.route('/')
def index():
    """主页路由"""
    models = load_models()
    # 为每个模型添加实时状态和端口信息
    for model in models:
        model['real_status'] = get_model_real_status(model)
        model['port'] = get_model_port(model['name'])
        model['port_active'] = check_port_status(model['port']) if model['port'] else False
        model['gpu_usage'] = get_model_gpu_usage(model['name'])
        
        # 如果模型有多个启动脚本，检查每个端口的激活状态
        if 'start_scripts' in model:
            ports_active = {}
            for script_config in model['start_scripts']:
                port = script_config.get('port')
                if port:
                    ports_active[str(port)] = check_port_status(port)
            model['ports_active'] = ports_active
        # 添加用户信息
        user_type, user_config = get_model_user(model['service_path'])
        model['user_type'] = user_type
        model['user_name'] = user_config['username']
        user_type, user_config = get_model_user(model['service_path'])
        model['user_type'] = user_type
        model['user_name'] = user_config['username']
    
    # 获取GPU信息（包含运行的模型）
    gpu_info = get_gpu_memory_info()
    gpu_models = get_gpu_models_usage()
    
    # 将模型信息添加到GPU信息中
    for gpu in gpu_info:
        gpu_id = gpu.get('gpu_id')
        if gpu_id in gpu_models:
            gpu['models'] = gpu_models[gpu_id]
        else:
            gpu['models'] = []
    
    # 加载分类配置
    categories_config = load_categories()
    
    # 按分类组织模型（转换为列表结构，方便模板遍历）
    categorized_models = {
        'bairuowei': [],
        'appuser': []
    }
    
    for user_type in ['bairuowei', 'appuser']:
        user_categories = categories_config.get(user_type, [])
        
        # 为每个分类创建模型列表
        for cat_config in user_categories:
            category_info = {
                'id': cat_config['id'],
                'name': cat_config['name'],
                'icon': cat_config.get('icon', 'fa-folder'),
                'models': []
            }
            
            # 找出属于这个分类的模型
            for model in models:
                if model.get('user_type') == user_type:
                    # 支持多分类：categories是数组
                    model_categories = model.get('categories', model.get('category', ['other']))
                    # 兼容旧数据：如果是字符串，转换为数组
                    if isinstance(model_categories, str):
                        model_categories = [model_categories]
                    
                    if cat_config['id'] in model_categories:
                        category_info['models'].append(model)
            
            # 只添加有模型的分类
            if category_info['models']:
                categorized_models[user_type].append(category_info)
    
    # 对分类排序："其他"分类始终放在最后
    for user_type in ['bairuowei', 'appuser']:
        categorized_models[user_type].sort(key=lambda x: (x['id'] == 'other', x['id']))
    
    gpu_hot_url = os.environ.get('GPU_HOT_URL') or 'http://192.168.3.136:1312'
    return render_template('index.html', categorized_models=categorized_models, models=models, gpu_info=gpu_info, version=VERSION, release_date=RELEASE_DATE, gpu_hot_url=gpu_hot_url)

@app.route('/test')
def test_page():
    """测试页面 - 显示所有检测到的模型"""
    return render_template('test.html')


@app.route('/help')
def help_page():
    """使用说明页面"""
    return render_template('help.html')

@app.route('/memory-monitor')
def memory_monitor():
    """内存监控页面"""
    return render_template('memory_monitor.html')

@app.route('/api/memory/current')
def get_current_memory():
    """获取当前系统内存使用情况"""
    try:
        # 获取系统内存信息
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        # 获取进程内存信息（top 10）
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'memory_percent', 'memory_info', 'username', 'cmdline']):
            try:
                pinfo = proc.info
                # 获取完整的命令行
                cmdline = pinfo.get('cmdline', [])
                if cmdline:
                    # 组合命令行参数，限制长度避免过长
                    full_cmd = ' '.join(cmdline)
                    # 截取前150个字符，如果太长则添加省略号
                    display_cmd = full_cmd if len(full_cmd) <= 150 else full_cmd[:150] + '...'
                else:
                    display_cmd = pinfo['name']
                
                processes.append({
                    'pid': pinfo['pid'],
                    'name': pinfo['name'],
                    'cmdline': display_cmd,
                    'memory_percent': round(pinfo['memory_percent'], 2),
                    'memory_mb': round(pinfo['memory_info'].rss / 1024 / 1024, 2),
                    'username': pinfo['username']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # 按内存使用量排序，获取前10个
        processes.sort(key=lambda x: x['memory_mb'], reverse=True)
        top_processes = processes[:10]
        
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'memory': {
                'total': round(mem.total / 1024 / 1024 / 1024, 2),  # GB
                'available': round(mem.available / 1024 / 1024 / 1024, 2),  # GB
                'used': round(mem.used / 1024 / 1024 / 1024, 2),  # GB
                'percent': mem.percent,
                'free': round(mem.free / 1024 / 1024 / 1024, 2)  # GB
            },
            'swap': {
                'total': round(swap.total / 1024 / 1024 / 1024, 2),  # GB
                'used': round(swap.used / 1024 / 1024 / 1024, 2),  # GB
                'free': round(swap.free / 1024 / 1024 / 1024, 2),  # GB
                'percent': swap.percent
            },
            'top_processes': top_processes
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/memory/history')
def get_memory_history():
    """获取内存历史数据（从日志文件读取最近的记录）"""
    try:
        history_file = 'memory_history.json'
        
        # 如果文件不存在，返回空历史
        if not os.path.exists(history_file):
            return jsonify({
                'success': True,
                'history': []
            })
        
        # 读取历史数据
        with open(history_file, 'r', encoding='utf-8') as f:
            history = json.load(f)
        
        # 只返回最近100条记录
        return jsonify({
            'success': True,
            'history': history[-100:]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/memory/record', methods=['POST'])
def record_memory():
    """记录当前内存状态到历史，并检测峰值和异常"""
    try:
        mem = psutil.virtual_memory()
        
        record = {
            'timestamp': datetime.now().isoformat(),
            'total': round(mem.total / 1024 / 1024 / 1024, 2),
            'used': round(mem.used / 1024 / 1024 / 1024, 2),
            'percent': mem.percent
        }
        
        history_file = 'memory_history.json'
        
        # 读取现有历史
        history = []
        if os.path.exists(history_file):
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
        
        # 添加新记录
        history.append(record)
        
        # 只保留最近1000条记录
        if len(history) > 1000:
            history = history[-1000:]
        
        # 保存历史
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
        
        # 检测峰值（使用率>=80%）
        if mem.percent >= 80:
            record_peak_event(mem.percent, mem.used, mem.total)
        
        return jsonify({
            'success': True,
            'message': '记录成功'
        })
    except Exception as e:
        # 记录异常
        record_exception_event(str(e))
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

def record_peak_event(percent, used, total):
    """记录内存峰值事件"""
    try:
        peaks_file = 'memory_peaks.json'
        
        # 获取Top 5内存占用进程
        top_processes = []
        for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cmdline']):
            try:
                pinfo = proc.info
                cmdline = pinfo.get('cmdline', [])
                display_cmd = ' '.join(cmdline) if cmdline else pinfo['name']
                top_processes.append({
                    'pid': pinfo['pid'],
                    'name': pinfo['name'],
                    'cmdline': display_cmd[:100],  # 限制长度
                    'memory_mb': round(pinfo['memory_info'].rss / 1024 / 1024, 2)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # 排序并取前5
        top_processes.sort(key=lambda x: x['memory_mb'], reverse=True)
        top_5 = top_processes[:5]
        
        peak_record = {
            'timestamp': datetime.now().isoformat(),
            'percent': round(percent, 2),
            'used_gb': round(used / 1024 / 1024 / 1024, 2),
            'total_gb': round(total / 1024 / 1024 / 1024, 2),
            'top_processes': top_5,
            'type': 'peak'
        }
        
        # 读取现有峰值记录
        peaks = []
        if os.path.exists(peaks_file):
            with open(peaks_file, 'r', encoding='utf-8') as f:
                peaks = json.load(f)
        
        # 添加新记录
        peaks.append(peak_record)
        
        # 只保留最近100条峰值记录
        if len(peaks) > 100:
            peaks = peaks[-100:]
        
        # 保存峰值记录
        with open(peaks_file, 'w', encoding='utf-8') as f:
            json.dump(peaks, f, ensure_ascii=False, indent=2)
        
        app.logger.warning(f"内存峰值告警: {percent:.1f}% ({used / 1024 / 1024 / 1024:.2f}GB / {total / 1024 / 1024 / 1024:.2f}GB)")
        
    except Exception as e:
        app.logger.error(f"记录峰值事件失败: {str(e)}")

def record_exception_event(error_message):
    """记录内存相关异常事件"""
    try:
        peaks_file = 'memory_peaks.json'
        
        mem = psutil.virtual_memory()
        exception_record = {
            'timestamp': datetime.now().isoformat(),
            'percent': round(mem.percent, 2),
            'used_gb': round(mem.used / 1024 / 1024 / 1024, 2),
            'total_gb': round(mem.total / 1024 / 1024 / 1024, 2),
            'error': error_message,
            'type': 'exception'
        }
        
        # 读取现有记录
        peaks = []
        if os.path.exists(peaks_file):
            with open(peaks_file, 'r', encoding='utf-8') as f:
                peaks = json.load(f)
        
        # 添加异常记录
        peaks.append(exception_record)
        
        # 只保留最近100条记录
        if len(peaks) > 100:
            peaks = peaks[-100:]
        
        # 保存记录
        with open(peaks_file, 'w', encoding='utf-8') as f:
            json.dump(peaks, f, ensure_ascii=False, indent=2)
        
        app.logger.error(f"内存异常记录: {error_message}")
        
    except Exception as e:
        app.logger.error(f"记录异常事件失败: {str(e)}")

@app.route('/api/memory/peaks')
def get_memory_peaks():
    """获取内存峰值和异常历史记录"""
    try:
        peaks_file = 'memory_peaks.json'
        
        if not os.path.exists(peaks_file):
            return jsonify({
                'success': True,
                'peaks': []
            })
        
        with open(peaks_file, 'r', encoding='utf-8') as f:
            peaks = json.load(f)
        
        # 按时间倒序排列，最新的在前面
        peaks.reverse()
        
        return jsonify({
            'success': True,
            'peaks': peaks
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/memory/peaks/<int:index>', methods=['DELETE'])
def delete_peak_record(index):
    """删除指定的峰值/异常记录"""
    try:
        peaks_file = 'memory_peaks.json'
        
        if not os.path.exists(peaks_file):
            return jsonify({
                'success': False,
                'message': '记录文件不存在'
            }), 404
        
        with open(peaks_file, 'r', encoding='utf-8') as f:
            peaks = json.load(f)
        
        # 反转后的索引，因为前端显示是倒序的
        actual_index = len(peaks) - 1 - index
        
        if 0 <= actual_index < len(peaks):
            deleted = peaks.pop(actual_index)
            
            # 保存更新后的记录
            with open(peaks_file, 'w', encoding='utf-8') as f:
                json.dump(peaks, f, ensure_ascii=False, indent=2)
            
            return jsonify({
                'success': True,
                'message': '删除成功',
                'deleted': deleted
            })
        else:
            return jsonify({
                'success': False,
                'message': '索引超出范围'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/memory/peaks/clear', methods=['POST'])
def clear_all_peaks():
    """清除所有峰值和异常记录"""
    try:
        peaks_file = 'memory_peaks.json'
        
        # 清空文件
        with open(peaks_file, 'w', encoding='utf-8') as f:
            json.dump([], f)
        
        return jsonify({
            'success': True,
            'message': '所有记录已清除'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/gpu-hot')
def gpu_hot_root():
    import requests
    # 优先使用环境变量，其次使用模板默认地址，最后回退到本地
    target = os.environ.get('GPU_HOT_URL') or 'http://192.168.3.136:1312'
    try:
        r = requests.get(target, params=request.args, timeout=5)
        headers = {k: v for k, v in r.headers.items() if k.lower() not in ['x-frame-options', 'content-security-policy']}
        # 添加允许 iframe 嵌入的头部
        headers['X-Frame-Options'] = 'SAMEORIGIN'
        return Response(r.content, status=r.status_code, headers=headers)
    except Exception as e:
        # 尝试回退到本地地址
        try:
            fallback = 'http://127.0.0.1:1312'
            r = requests.get(fallback, params=request.args, timeout=5)
            headers = {k: v for k, v in r.headers.items() if k.lower() not in ['x-frame-options', 'content-security-policy']}
            headers['X-Frame-Options'] = 'SAMEORIGIN'
            return Response(r.content, status=r.status_code, headers=headers)
        except Exception as e2:
            # 返回友好的错误页面
            error_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>GPU-Hot 服务未启动</title>
                <style>
                    body {{ font-family: Arial, sans-serif; text-align: center; padding: 50px; background: #1a1a2e; color: white; }}
                    .error-box {{ background: rgba(255,0,0,0.1); border: 2px solid #ff4444; border-radius: 10px; padding: 30px; max-width: 600px; margin: 0 auto; }}
                    h1 {{ color: #ff4444; }}
                    code {{ background: rgba(0,0,0,0.3); padding: 5px 10px; border-radius: 5px; }}
                </style>
            </head>
            <body>
                <div class="error-box">
                    <h1>⚠️ GPU-Hot 服务未启动</h1>
                    <p>无法连接到 GPU-Hot 监控服务。</p>
                    <p><strong>错误信息：</strong><br><code>{str(e)}</code></p>
                    <p><strong>解决方案：</strong></p>
                    <ol style="text-align: left; display: inline-block;">
                        <li>确保 gpu-hot 服务正在运行</li>
                        <li>检查服务是否监听在端口 1312</li>
                        <li>运行启动脚本：<code>./start_gpu_hot.sh</code></li>
                    </ol>
                </div>
            </body>
            </html>
            """
            return Response(error_html, status=502, mimetype='text/html')

@app.route('/gpu-hot/<path:path>')
def gpu_hot_proxy(path):
    import requests
    base = os.environ.get('GPU_HOT_URL') or 'http://192.168.3.136:1312'
    url = f"{base.rstrip('/')}/{path}"
    try:
        r = requests.get(url, params=request.args, timeout=5)
        headers = {k: v for k, v in r.headers.items() if k.lower() not in ['x-frame-options', 'content-security-policy']}
        headers['X-Frame-Options'] = 'SAMEORIGIN'
        return Response(r.content, status=r.status_code, headers=headers)
    except Exception as e:
        # 回退到本地地址
        try:
            fallback = f"http://127.0.0.1:1312/{path}"
            r = requests.get(fallback, params=request.args, timeout=5)
            headers = {k: v for k, v in r.headers.items() if k.lower() not in ['x-frame-options', 'content-security-policy']}
            headers['X-Frame-Options'] = 'SAMEORIGIN'
            return Response(r.content, status=r.status_code, headers=headers)
        except Exception as e2:
            return Response(f"GPU-Hot代理错误: {e2}", status=502, mimetype='text/plain')


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """管理员登录"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_CONFIG['username'] and password == ADMIN_CONFIG['password']:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_panel'))
        else:
            return render_template('admin_login.html', error='用户名或密码错误')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    """管理员登出"""
    session.pop('admin_logged_in', None)
    return redirect(url_for('index'))

@app.route('/admin')
def admin_panel():
    """管理员面板"""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    models = load_models()
    # 为每个模型添加实时状态和端口信息
    for model in models:
        model['real_status'] = get_model_real_status(model)
        model['port'] = get_model_port(model['name'])
        model['port_active'] = check_port_status(model['port']) if model['port'] else False
        model['gpu_usage'] = get_model_gpu_usage(model['name'])
        
        # 如果模型有多个启动脚本，检查每个端口的激活状态
        if 'start_scripts' in model:
            ports_active = {}
            for script_config in model['start_scripts']:
                port = script_config.get('port')
                if port:
                    ports_active[str(port)] = check_port_status(port)
            model['ports_active'] = ports_active
        # 添加用户信息
        user_type, user_config = get_model_user(model['service_path'])
        model['user_type'] = user_type
        model['user_name'] = user_config['username']
        user_type, user_config = get_model_user(model['service_path'])
        model['user_type'] = user_type
        model['user_name'] = user_config['username']
    
    # 获取GPU信息（包含运行的模型）
    gpu_info = get_gpu_memory_info()
    gpu_models = get_gpu_models_usage()
    
    # 将模型信息添加到GPU信息中
    for gpu in gpu_info:
        gpu_id = gpu.get('gpu_id')
        if gpu_id in gpu_models:
            gpu['models'] = gpu_models[gpu_id]
        else:
            gpu['models'] = []
    
    return render_template('admin_panel.html', models=models, gpu_info=gpu_info)

@app.route('/api/models')
def get_models():
    """获取所有大模型信息"""
    models = load_models()
    # 为每个模型添加实时状态和端口信息
    for model in models:
        model['real_status'] = get_model_real_status(model)
        model['port'] = get_model_port(model['name'])
        model['port_active'] = check_port_status(model['port']) if model['port'] else False
        model['gpu_usage'] = get_model_gpu_usage(model['name'])
        
        # 如果模型有多个启动脚本，检查每个端口的激活状态
        if 'start_scripts' in model:
            ports_active = {}
            for script_config in model['start_scripts']:
                port = script_config.get('port')
                if port:
                    ports_active[str(port)] = check_port_status(port)
            model['ports_active'] = ports_active
        # 添加用户信息
        user_type, user_config = get_model_user(model['service_path'])
        model['user_type'] = user_type
        model['user_name'] = user_config['username']
    
    # 获取GPU信息（包含运行的模型）
    gpu_info = get_gpu_memory_info()
    gpu_models = get_gpu_models_usage()
    
    # 将模型信息添加到GPU信息中
    for gpu in gpu_info:
        gpu_id = gpu.get('gpu_id')
        if gpu_id in gpu_models:
            gpu['models'] = gpu_models[gpu_id]
        else:
            gpu['models'] = []
    
    return jsonify({
        'models': models,
        'gpu_info': gpu_info,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/gpu_info')
def get_gpu_info():
    """获取GPU详细信息（包含运行的模型）"""
    gpu_info = get_gpu_memory_info()
    gpu_models = get_gpu_models_usage()
    
    # 将模型信息添加到GPU信息中
    for gpu in gpu_info:
        gpu_id = gpu.get('gpu_id')
        if gpu_id in gpu_models:
            gpu['models'] = gpu_models[gpu_id]
        else:
            gpu['models'] = []
    
    return jsonify({
        'gpu_info': gpu_info,
        'timestamp': datetime.now().isoformat()
    })



@app.route('/test/gpu_html')
def test_gpu_html():
    """测试页面：显示GPU监控实时更新"""
    return render_template('gpu_test.html')

@app.route('/api/switch_gpu', methods=['POST'])
def switch_model_gpu():
    """切换模型的GPU"""
    data = request.get_json()
    model_name = data.get('model_name')
    gpu_id = data.get('gpu_id')
    
    if not model_name or gpu_id is None:
        return jsonify({'success': False, 'message': '缺少必要参数'}), 400
    
    try:
        # 检查模型是否在运行
        port = get_model_port(model_name)
        if not port or not check_port_status(port):
            return jsonify({
                'success': False,
                'message': f'{model_name} 未运行，无法切换GPU'
            }), 400
        
        # 停止当前模型
        stop_result = stop_model_by_name(model_name)
        if not stop_result['success']:
            return jsonify({
                'success': False,
                'message': f'停止 {model_name} 失败: {stop_result["message"]}'
            }), 500
        
        # 等待进程完全停止
        import time
        time.sleep(3)
        
        # 修改启动脚本中的GPU设置
        update_model_gpu_setting(model_name, int(gpu_id))
        
        # 重新启动模型
        start_result = start_model_by_name(model_name)
        if not start_result['success']:
            return jsonify({
                'success': False,
                'message': f'启动 {model_name} 失败: {start_result["message"]}'
            }), 500
        
        # 等待模型启动
        time.sleep(5)
        
        # 获取新的GPU使用情况
        gpu_usage = get_model_gpu_usage(model_name, int(gpu_id))
        
        if gpu_usage:
            return jsonify({
                'success': True,
                'message': f'{model_name} 已切换到 GPU {gpu_id}',
                'gpu_usage': gpu_usage
            })
        else:
            return jsonify({
                'success': False,
                'message': f'无法获取 {model_name} 的GPU使用情况'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'切换GPU失败: {str(e)}'
        }), 500

def stop_model_by_name(model_name):
    """根据模型名称停止模型"""
    try:
        models = load_models()
        model = next((m for m in models if m['name'] == model_name), None)
        if not model:
            return {'success': False, 'message': '模型不存在'}
        
        service_path = model['service_path']
        stop_script = model['stop_script']
        
        # 检查是否是appuser用户的模型
        appuser_models = ['CosyVoice', 'FunASR', 'ComfyUI', 'MuseTalk', 'OpenCut', 'Qwen-Image', 'SenseVoice', 'ollama', 'xinference']
        if model_name in appuser_models:
            # 使用expect脚本切换到appuser用户并执行停止命令
            return stop_appuser_model(model_name, service_path, stop_script)
        else:
            # 普通模型的停止逻辑
            if stop_script and service_path:
                stop_script_path = os.path.join(service_path, stop_script)
                if os.path.exists(stop_script_path):
                    result = subprocess.run(['bash', stop_script_path], 
                                          capture_output=True, text=True, timeout=30)
                    if result.returncode == 0:
                        return {'success': True, 'message': '模型停止成功'}
                    else:
                        return {'success': False, 'message': f'停止失败: {result.stderr}'}
                else:
                    return {'success': False, 'message': '停止脚本不存在'}
            else:
                return {'success': False, 'message': '停止脚本未配置'}
    except Exception as e:
        return {'success': False, 'message': f'停止模型失败: {str(e)}'}

def start_model_by_name(model_name):
    """根据模型名称启动模型"""
    try:
        models = load_models()
        model = next((m for m in models if m['name'] == model_name), None)
        if not model:
            return {'success': False, 'message': '模型不存在'}
        
        service_path = model['service_path']
        start_script = model['start_script']
        
        # 检查是否是appuser用户的模型
        appuser_models = ['CosyVoice', 'FunASR', 'ComfyUI', 'MuseTalk', 'OpenCut', 'Qwen-Image', 'SenseVoice', 'ollama', 'xinference']
        if model_name in appuser_models:
            # 使用expect脚本切换到appuser用户并执行启动命令
            return start_appuser_model(model_name, service_path, start_script)
        
        # 检查是否是ACE-Step-Deployment模型（特殊处理）
        if model_name == 'ACE-Step-Deployment':
            # 对于ACE-Step-Deployment，使用start.sh脚本
            start_script = 'start.sh'
        
        # 普通模型的启动逻辑
        if start_script and service_path:
            start_script_path = os.path.join(service_path, start_script)
            if os.path.exists(start_script_path):
                result = subprocess.run(['bash', start_script_path], 
                                      cwd=service_path,
                                      capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    return {'success': True, 'message': '模型启动成功'}
                else:
                    return {'success': False, 'message': f'启动失败: {result.stderr}'}
            else:
                return {'success': False, 'message': '启动脚本不存在'}
        else:
            return {'success': False, 'message': '启动脚本未配置'}
    except Exception as e:
        return {'success': False, 'message': f'启动模型失败: {str(e)}'}

def start_appuser_model(model_name, service_path, start_script):
    """启动appuser用户的模型（使用sudo）"""
    try:
        # 首先确保service.sh脚本存在
        script_path = f"{service_path}/service.sh"
        
        # 检查脚本是否存在，如果不存在则创建
        import os
        if not os.path.exists(script_path):
            print(f"⚠️  {model_name} 的 service.sh 脚本不存在，正在创建...")
            create_service_script_for_model(model_name, service_path)
        
        # 使用sudo直接执行appuser的service.sh脚本
        result = subprocess.run(['sudo', '-u', 'appuser', script_path, 'start'], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode != 0:
            return {'success': False, 'message': f'启动失败: {result.stderr}'}
        
        # 等待服务启动
        import time
        time.sleep(5)
        
        # 检查端口是否在监听（验证启动成功）
        port = get_model_port(model_name)
        if port and check_port_status(port):
            return {'success': True, 'message': f'{model_name} 启动成功'}
        else:
            # 即使端口没有立即监听，脚本执行成功也认为启动成功
            # 某些服务需要较长时间初始化
            return {'success': True, 'message': f'{model_name} 启动命令已执行，请稍候检查状态'}
            
    except subprocess.TimeoutExpired:
        return {'success': False, 'message': '启动超时'}
    except Exception as e:
        return {'success': False, 'message': f'启动失败: {str(e)}'}

def create_service_script_for_model(model_name, service_path):
    """为模型创建service.sh启动脚本"""
    
    # 根据模型名称确定端口和启动命令
    model_configs = {
        'CosyVoice': {
            'port': 50004,
            'start_cmd': 'python webui.py --port 50004 --model_dir pretrained_models/CosyVoice-300M-Instruct',
            'check_file': 'webui.py'
        },
        'FunASR': {
            'port': 48001,
            'start_cmd': 'python funasr_wss_server.py --port 48001',
            'check_file': 'funasr_wss_server.py'
        },
        'MuseTalk': {
            'port': 60000,
            'start_cmd': '. /usr/local/miniconda3/etc/profile.d/conda.sh && conda activate musetalk && python -m scripts.api',
            'check_file': 'scripts/api.py'
        }
    }
    
    if model_name not in model_configs:
        print(f"❌ 不支持的模型: {model_name}")
        return False
    
    config = model_configs[model_name]
    port = config['port']
    start_cmd = config['start_cmd']
    check_file = config['check_file']
    
    service_script_content = f"""#!/bin/bash

# {model_name} 服务管理脚本
# 端口{port}

MODEL_NAME="{model_name}"
SERVICE_DIR="{service_path}"
PORT={port}
PID_FILE="$SERVICE_DIR/{model_name.lower()}.pid"
LOG_FILE="$SERVICE_DIR/server.log"

# 检查服务状态
status() {{
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            echo "$MODEL_NAME 服务正在运行 (PID: $PID, 端口: $PORT)"
            return 0
        else
            echo "$MODEL_NAME 服务已停止 (PID文件存在但进程不存在)"
            rm -f "$PID_FILE"
            return 1
        fi
    else
        echo "$MODEL_NAME 服务已停止"
        return 1
    fi
}}

# 启动服务
start() {{
    echo "🚀 启动 $MODEL_NAME 服务..."
    
    # 检查是否已经在运行
    if status > /dev/null 2>&1; then
        echo "⚠️  $MODEL_NAME 服务已经在运行"
        return 0
    fi
    
    # 检查端口是否被占用
    if netstat -tlnp 2>/dev/null | grep -q ":$PORT "; then
        echo "❌ 端口 $PORT 已被占用，请检查其他服务"
        return 1
    fi
    
    # 切换到服务目录
    cd "$SERVICE_DIR" || {{
        echo "❌ 无法切换到服务目录: $SERVICE_DIR"
        return 1
    }}
    
    # 检查必要文件
    if [ ! -f "{check_file}" ]; then
        echo "❌ 找不到 {check_file} 文件"
        echo "   当前目录内容:"
        ls -la
        return 1
    fi
    
    # 启动服务
    echo "📝 启动命令: {start_cmd}"
    nohup {start_cmd} > "$LOG_FILE" 2>&1 &
    
    # 保存进程ID
    echo $! > "$PID_FILE"
    
    # 等待服务启动
    echo "⏳ 等待服务启动..."
    sleep 5
    
    # 检查启动状态
    if status > /dev/null 2>&1; then
        echo "✅ $MODEL_NAME 服务启动成功!"
        echo "   端口: $PORT"
        echo "   进程ID: $(cat $PID_FILE)"
        echo "   日志文件: $LOG_FILE"
        echo "   访问地址: http://192.168.3.136:$PORT"
    else
        echo "❌ $MODEL_NAME 服务启动失败，请检查日志:"
        echo "   tail -f $LOG_FILE"
        return 1
    fi
}}

# 停止服务
stop() {{
    echo "🛑 停止 $MODEL_NAME 服务..."
    
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            kill $PID
            echo "⏳ 等待进程结束..."
            sleep 3
            
            # 强制杀死如果还在运行
            if ps -p $PID > /dev/null 2>&1; then
                kill -9 $PID
                echo "🔨 强制终止进程"
            fi
            
            rm -f "$PID_FILE"
            echo "✅ $MODEL_NAME 服务已停止"
        else
            echo "⚠️  进程不存在，清理PID文件"
            rm -f "$PID_FILE"
        fi
    else
        echo "⚠️  PID文件不存在，尝试通过端口杀死进程"
        PID=$(netstat -tlnp 2>/dev/null | grep ":$PORT " | awk '{{print $7}}' | cut -d'/' -f1)
        if [ ! -z "$PID" ]; then
            kill $PID
            echo "✅ 通过端口杀死了进程 $PID"
        else
            echo "ℹ️  没有找到运行中的进程"
        fi
    fi
}}

# 重启服务
restart() {{
    echo "🔄 重启 $MODEL_NAME 服务..."
    stop
    sleep 2
    start
}}

# 监控服务
monitor() {{
    echo "📊 $MODEL_NAME 服务监控信息:"
    echo "================================"
    status
    echo ""
    
    if [ -f "$LOG_FILE" ]; then
        echo "📝 最近的日志 (最后10行):"
        echo "------------------------"
        tail -10 "$LOG_FILE"
    fi
    
    echo ""
    echo "🔍 端口状态:"
    netstat -tlnp 2>/dev/null | grep ":$PORT " || echo "   端口 $PORT 未监听"
    
    echo ""
    echo "💾 系统资源:"
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            echo "   进程内存使用: $(ps -p $PID -o rss= | awk '{{print $1/1024 " MB"}}')"
            echo "   CPU使用率: $(ps -p $PID -o %cpu= | awk '{{print $1"%}}')"
        fi
    fi
}}

# 主逻辑
case "$1" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        restart
        ;;
    status)
        status
        ;;
    monitor)
        monitor
        ;;
    *)
        echo "用法: $0 {{start|stop|restart|status|monitor}}"
        echo ""
        echo "命令说明:"
        echo "  start   - 启动 $MODEL_NAME 服务"
        echo "  stop    - 停止 $MODEL_NAME 服务"
        echo "  restart - 重启 $MODEL_NAME 服务"
        echo "  status  - 查看服务状态"
        echo "  monitor - 查看详细监控信息"
        exit 1
        ;;
esac

exit $?"""
    
    # 使用sudo创建目录和文件
    import subprocess
    
    try:
        # 创建目录
        subprocess.run(['sudo', 'mkdir', '-p', service_path], check=True)
        
        # 写入service.sh文件
        script_path = f"{service_path}/service.sh"
        with open('/tmp/temp_service.sh', 'w') as f:
            f.write(service_script_content)
        
        # 复制文件并设置权限
        subprocess.run(['sudo', 'cp', '/tmp/temp_service.sh', script_path], check=True)
        subprocess.run(['sudo', 'chmod', '+x', script_path], check=True)
        subprocess.run(['sudo', 'chown', 'appuser:appuser', script_path], check=True)
        
        # 清理临时文件
        os.remove('/tmp/temp_service.sh')
        
        print(f"✅ 已创建 {model_name} 的 service.sh 脚本: {script_path}")
        return True
    except Exception as e:
        print(f"❌ 创建 {model_name} service.sh 脚本失败: {e}")
        return False

def stop_appuser_model(model_name, service_path, stop_script):
    """停止appuser用户的模型（使用sudo）"""
    try:
        # 使用sudo直接执行appuser的service.sh脚本
        script_path = f"{service_path}/service.sh"
        result = subprocess.run(['sudo', '-u', 'appuser', script_path, 'stop'], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            return {'success': True, 'message': f'{model_name} 停止成功'}
        else:
            return {'success': False, 'message': f'停止失败: {result.stderr}'}
            
    except subprocess.TimeoutExpired:
        return {'success': False, 'message': '停止超时'}
    except Exception as e:
        return {'success': False, 'message': f'停止失败: {str(e)}'}

def update_model_gpu_setting(model_name, gpu_id):
    """更新模型的GPU设置"""
    try:
        # 模型启动脚本路径映射
        script_paths = {
            "LatentSync": "/home/bairuowei/LatentSync/run_api.sh",
            "facefusion": "/home/bairuowei/facefusion_project/facefusion/start_api.sh",
            "index-ttx2": "/home/bairuowei/index-tts/start.sh",
            "FireRedTTS2": "/home/bairuowei/FireRedTTS2/start.sh",
            "Deep-Live-Cam": "/home/bairuowei/Deep-Live-Cam/start.sh",
            "deploy_wan2.2": "/home/bairuowei/deploy_wan2.2/start.sh",
            "HunyuanVideo-Avatar": "/home/bairuowei/HunyuanVideo-Avatar/start.sh",
        }
        
        script_path = script_paths.get(model_name)
        if not script_path or not os.path.exists(script_path):
            return False
        
        # 读取脚本内容
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新CUDA_VISIBLE_DEVICES设置
        import re
        pattern = r'export CUDA_VISIBLE_DEVICES=\d+'
        replacement = f'export CUDA_VISIBLE_DEVICES={gpu_id}'
        
        if re.search(pattern, content):
            # 替换现有的设置
            new_content = re.sub(pattern, replacement, content)
        else:
            # 添加新的设置
            new_content = content.replace('export PYTHONPATH=.', f'export PYTHONPATH=.\nexport CUDA_VISIBLE_DEVICES={gpu_id}')
        
        # 写回文件
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return True
    except Exception as e:
        print(f"更新GPU设置失败: {e}")
        return False


@app.route('/api/add_model', methods=['POST'])
def add_model():
    """添加新模型"""
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': '未授权访问'}), 401
    
    data = request.get_json()
    
    # 验证必填字段
    required_fields = ['name', 'description', 'api_url', 'service_path', 'start_script']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'success': False, 'message': f'缺少必填字段: {field}'}), 400
    
    models = load_models()
    new_model = {
        'id': get_next_id(),
        'name': data['name'],
        'description': data['description'],
        'api_url': data['api_url'],
        'service_path': data['service_path'],
        'start_script': data['start_script'],
        'stop_script': data.get('stop_script', 'stop.sh'),
        'status': 'normal'
    }
    
    models.append(new_model)
    save_models(models)
    
    return jsonify({'success': True, 'message': '模型添加成功', 'model': new_model})

@app.route('/api/update_model/<int:model_id>', methods=['POST'])
def update_model(model_id):
    """更新模型"""
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': '未授权访问'}), 401
    
    data = request.get_json()
    models = load_models()
    
    for i, model in enumerate(models):
        if model['id'] == model_id:
            models[i].update({
                'name': data.get('name', model['name']),
                'description': data.get('description', model['description']),
                'api_url': data.get('api_url', model['api_url']),
                'service_path': data.get('service_path', model['service_path']),
                'start_script': data.get('start_script', model['start_script']),
                'stop_script': data.get('stop_script', model.get('stop_script', 'stop.sh'))
            })
            save_models(models)
            return jsonify({'success': True, 'message': '模型更新成功', 'model': models[i]})
    
    return jsonify({'success': False, 'message': '模型不存在'}), 404

@app.route('/api/delete_model/<int:model_id>', methods=['DELETE'])
def delete_model(model_id):
    """删除模型"""
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': '未授权访问'}), 401
    
    models = load_models()
    models = [model for model in models if model['id'] != model_id]
    save_models(models)
    
    return jsonify({'success': True, 'message': '模型删除成功'})

@app.route('/api/start_model', methods=['POST'])
def start_model():
    """启动大模型服务"""
    data = request.get_json()
    model_id = data.get('model_id')
    username = data.get('username')
    password = data.get('password')
    start_script = data.get('start_script')  # 可选的启动脚本
    port = data.get('port')  # 可选的端口
    
    if not model_id or not username or not password:
        return jsonify({'success': False, 'message': '缺少必要参数'}), 400
    
    models = load_models()
    model = next((m for m in models if m['id'] == model_id), None)
    if not model:
        return jsonify({'success': False, 'message': '模型不存在'}), 404
    
    # 根据模型路径判断使用哪个用户，并验证密码
    user_type, user_config = get_model_user(model['service_path'])
    
    # 可以使用管理员密码或对应用户密码
    valid_password = (username == ADMIN_CONFIG['username'] and password == ADMIN_CONFIG['password']) or                      (username == user_config['username'] and password == user_config['password'])
    
    if not valid_password:
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401
    
    
    try:
        # 检查是否是appuser用户的模型
        appuser_models = ['CosyVoice', 'FunASR', 'ComfyUI', 'MuseTalk', 'OpenCut', 'Qwen-Image', 'SenseVoice', 'ollama', 'xinference']
        if model['name'] in appuser_models:
            # 使用sudo执行appuser的service.sh脚本
            result = start_appuser_model(model['name'], model['service_path'], model['start_script'])
            if result['success']:
                model['status'] = 'normal'
                save_models(models)
                return jsonify({
                    'success': True, 
                    'message': result['message'],
                    'status': 'normal'
                })
            else:
                model['status'] = 'abnormal'
                save_models(models)
                return jsonify({
                    'success': False, 
                    'message': result['message'],
                    'status': 'abnormal'
                }), 500
        
        # bairuowei用户的模型使用原来的启动方式
        # 先清理可能存在的进程
        port = get_model_port(model['name'])
        if port:
            kill_processes_by_port(port, model["name"])
            time.sleep(2)  # 等待端口释放
        
        # 构建启动命令
        if model['start_script'].startswith('python'):
            cmd = f"cd {model['service_path']} && {model['start_script']}"
            # 对于 Python 直接启动的，使用 Popen
            process = subprocess.Popen(
                cmd, 
                shell=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid  # 创建新的进程组
            )
            
            # 等待一段时间检查进程是否正常启动
            time.sleep(3)
            
            # 检查进程是否还在运行
            if process.poll() is None:
                # 进程还在运行，启动成功
                model['status'] = 'normal'
                save_models(models)
                return jsonify({
                    'success': True, 
                    'message': f'{model["name"]} 启动成功',
                    'status': 'normal'
                })
            else:
                # 进程已退出，启动失败
                stdout, stderr = process.communicate()
                model['status'] = 'abnormal'
                save_models(models)
                return jsonify({
                    'success': False, 
                    'message': f'启动失败: {stderr.decode() if stderr else "未知错误"}',
                    'status': 'abnormal'
                }), 500
        else:
            # 对于 .sh 脚本，直接执行让脚本自己管理后台进程
            # 使用传入的启动脚本，如果没有则使用模型配置中的默认脚本
            script_to_use = start_script if start_script else model['start_script']
            start_script_path = os.path.join(model['service_path'], script_to_use)
            try:
                result = subprocess.run(
                    ['bash', start_script_path],
                    cwd=model['service_path'],
                    capture_output=True,
                    text=True,
                    timeout=120 if model["name"] in ["VibeVoice", "FunClip", "PuLID"] else 30
                )
                
                # 等待服务启动
                if model["name"] == "FunClip":
                    time.sleep(90)  # FunClip 需要加载多个 FunASR 模型
                elif model["name"] == "PuLID":
                    time.sleep(60)  # PuLID 需要更长时间加载模型
                else:
                    time.sleep(5)
                
                # 检查端口是否在监听（验证启动成功）
                if port and check_port_status(port):
                    model['status'] = 'normal'
                    save_models(models)
                    return jsonify({
                        'success': True,
                        'message': f'{model["name"]} 启动成功',
                        'status': 'normal'
                    })
                else:
                    # 即使端口没有立即监听，脚本执行成功也认为启动成功
                    model['status'] = 'normal'
                    save_models(models)
                    return jsonify({
                        'success': True,
                        'message': f'{model["name"]} 启动命令已执行，请稍候检查状态',
                        'status': 'normal'
                    })
            except subprocess.TimeoutExpired:
                model['status'] = 'abnormal'
                save_models(models)
                return jsonify({
                    'success': False,
                    'message': '启动超时',
                    'status': 'abnormal'
                }), 500
            except Exception as e:
                model['status'] = 'abnormal'
                save_models(models)
                return jsonify({
                    'success': False,
                    'message': f'启动失败: {str(e)}',
                    'status': 'abnormal'
                }), 500
            
    except Exception as e:
        # 其他错误，设置为异常状态
        model['status'] = 'abnormal'
        save_models(models)
        return jsonify({
            'success': False, 
            'message': f'启动失败: {str(e)}',
            'status': 'abnormal'
        }), 500

@app.route('/api/stop_model', methods=['POST'])
def stop_model():
    """停止大模型服务"""
    data = request.get_json()
    model_id = data.get('model_id')
    username = data.get('username')
    password = data.get('password')
    stop_script = data.get('stop_script')  # 可选的停止脚本
    port = data.get('port')  # 可选的端口
    
    print(f"[STOP] 收到停止请求 - model_id: {model_id}, username: {username}, stop_script: {stop_script}, port: {port}")
    
    if not model_id or not username or not password:
        print(f"[STOP] 缺少必要参数")
        return jsonify({'success': False, 'message': '缺少必要参数'}), 400
    
    models = load_models()
    model = next((m for m in models if m['id'] == model_id), None)
    if not model:
        print(f"[STOP] 模型不存在 - model_id: {model_id}")
        return jsonify({'success': False, 'message': '模型不存在'}), 404
    
    print(f"[STOP] 找到模型 - name: {model['name']}, service_path: {model['service_path']}, stop_script: {model.get('stop_script', 'stop.sh')}")
    
    # 根据模型路径判断使用哪个用户，并验证密码
    user_type, user_config = get_model_user(model['service_path'])
    
    # 可以使用管理员密码或对应用户密码
    valid_password = (username == ADMIN_CONFIG['username'] and password == ADMIN_CONFIG['password']) or \
                     (username == user_config['username'] and password == user_config['password'])
    
    if not valid_password:
        print(f"[STOP] 密码验证失败")
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401
    
    print(f"[STOP] 密码验证成功")
    
    try:
        # 检查是否是appuser用户的模型
        appuser_models = ['CosyVoice', 'FunASR', 'ComfyUI', 'MuseTalk', 'OpenCut', 'Qwen-Image', 'SenseVoice', 'ollama', 'xinference']
        if model['name'] in appuser_models:
            print(f"[STOP] 检测到 appuser 模型，使用 sudo 方式停止")
            # 使用sudo执行appuser的service.sh脚本
            result = stop_appuser_model(model['name'], model['service_path'], model.get('stop_script', 'stop.sh'))
            model['status'] = 'abnormal'
            save_models(models)
            if result['success']:
                return jsonify({
                    'success': True, 
                    'message': result['message'],
                    'status': 'abnormal'
                })
            else:
                return jsonify({
                    'success': False, 
                    'message': result['message']
                }), 500
        
        # bairuowei用户的模型使用原来的停止方式
        print(f"[STOP] 检测到 bairuowei 模型，使用常规方式停止")
        # 构建停止命令
        # 使用传入的停止脚本，如果没有则使用模型配置中的默认脚本
        script_to_use = stop_script if stop_script else model.get('stop_script', 'stop.sh')
        cmd = f"cd {model['service_path']} && ./{script_to_use}"
        print(f"[STOP] 执行命令: {cmd}")
        
        # 执行停止命令
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        print(f"[STOP] 命令返回码: {result.returncode}")
        print(f"[STOP] 命令标准输出: {result.stdout}")
        print(f"[STOP] 命令标准错误: {result.stderr}")
        
        # 额外清理端口
        port = get_model_port(model['name'])
        if port:
            print(f"[STOP] 清理端口 {port}")
            kill_processes_by_port(port, model["name"])
        
        # 更新模型状态
        model['status'] = 'abnormal'
        save_models(models)
        print(f"[STOP] 模型状态已更新为 abnormal")
        
        return jsonify({
            'success': True, 
            'message': f'{model["name"]} 停止成功',
            'status': 'abnormal'
        })
            
    except subprocess.TimeoutExpired:
        print(f"[STOP] 停止命令超时")
        return jsonify({
            'success': False, 
            'message': '停止超时，请检查脚本'
        }), 500
    except Exception as e:
        print(f"[STOP] 停止失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False, 
            'message': f'停止失败: {str(e)}'
        }), 500



# ============= 分类管理API =============
CATEGORIES_CONFIG_FILE = 'categories_config.json'

def load_categories():
    """加载分类配置"""
    try:
        with open(CATEGORIES_CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"bairuowei": [], "appuser": []}

def save_categories(categories):
    """保存分类配置"""
    with open(CATEGORIES_CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(categories, f, ensure_ascii=False, indent=2)

@app.route('/api/categories')
def get_categories():
    """获取分类配置"""
    try:
        categories = load_categories()
        return jsonify(categories)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/model/<int:model_id>/category', methods=['POST'])
def assign_model_category(model_id):
    """为模型分配分类（支持多分类）"""
    try:
        data = request.json
        category_ids = data.get('category_ids')  # 现在接收数组
        
        # 兼容旧接口：如果传的是category_id（单个），转换为数组
        if not category_ids and data.get('category_id'):
            category_ids = [data.get('category_id')]
        
        if not category_ids or not isinstance(category_ids, list):
            return jsonify({'success': False, 'message': '请提供有效的分类ID数组'}), 400
        
        models = load_models()
        model = next((m for m in models if m['id'] == model_id), None)
        
        if model:
            # 更新为categories数组
            model['categories'] = category_ids
            # 删除旧的category字段（如果存在）
            if 'category' in model:
                del model['category']
            save_models(models)
            app.logger.info(f"模型 {model_id} 的分类已更新为: {category_ids}")
            return jsonify({'success': True, 'message': '分类已更新'})
        else:
            return jsonify({'success': False, 'message': '模型不存在'}), 404
    except Exception as e:
        app.logger.error(f"更新模型分类时出错: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500




@app.route('/api/categories/<user_type>', methods=['POST'])
def update_categories(user_type):
    """更新用户分类配置"""
    try:
        data = request.json
        categories = load_categories()
        
        if user_type in ['bairuowei', 'appuser']:
            categories[user_type] = data.get('categories', [])
            save_categories(categories)
            return jsonify({'success': True, 'message': '分类已更新'})
        else:
            return jsonify({'success': False, 'message': '无效的用户类型'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/categories/<user_type>/add', methods=['POST'])
def add_category(user_type):
    """添加新分类"""
    try:
        data = request.json
        app.logger.info(f"添加分类请求 - 用户类型: {user_type}, 数据: {data}")
        
        categories = load_categories()
        
        if user_type not in ['bairuowei', 'appuser']:
            app.logger.warning(f"无效的用户类型: {user_type}")
            return jsonify({'success': False, 'message': '无效的用户类型'}), 400
        
        # 获取并验证数据
        category_id = data.get('id', '').strip() if data.get('id') else ''
        category_name = data.get('name', '').strip() if data.get('name') else ''
        category_icon = data.get('icon', 'fa-folder').strip()
        
        # 验证必填字段
        if not category_id:
            app.logger.warning("分类ID为空")
            return jsonify({'success': False, 'message': '分类ID不能为空'}), 400
        
        if not category_name:
            app.logger.warning("分类名称为空")
            return jsonify({'success': False, 'message': '分类名称不能为空'}), 400
        
        # 验证ID格式（只允许字母、数字、下划线）
        import re
        if not re.match(r'^[a-zA-Z0-9_]+$', category_id):
            app.logger.warning(f"分类ID格式无效: {category_id}")
            return jsonify({'success': False, 'message': '分类ID只能包含字母、数字和下划线'}), 400
        
        new_category = {
            'id': category_id,
            'name': category_name,
            'icon': category_icon
        }
        
        # 检查ID是否已存在
        if any(cat['id'] == new_category['id'] for cat in categories[user_type]):
            app.logger.warning(f"分类ID已存在: {category_id}")
            return jsonify({'success': False, 'message': f'分类ID "{category_id}" 已存在，请使用其他ID'}), 400
        
        categories[user_type].append(new_category)
        save_categories(categories)
        app.logger.info(f"分类添加成功: {new_category}")
        return jsonify({'success': True, 'message': '分类已添加', 'category': new_category})
    except Exception as e:
        app.logger.error(f"添加分类时出错: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'}), 500

@app.route('/api/categories/<user_type>/<category_id>', methods=['PUT'])
def edit_category(user_type, category_id):
    """编辑分类"""
    try:
        data = request.json
        categories = load_categories()
        
        if user_type not in ['bairuowei', 'appuser']:
            return jsonify({'success': False, 'message': '无效的用户类型'}), 400
        
        for cat in categories[user_type]:
            if cat['id'] == category_id:
                cat['name'] = data.get('name', cat['name'])
                cat['icon'] = data.get('icon', cat['icon'])
                save_categories(categories)
                return jsonify({'success': True, 'message': '分类已更新', 'category': cat})
        
        return jsonify({'success': False, 'message': '分类不存在'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/categories/<user_type>/<category_id>', methods=['DELETE'])
def delete_category(user_type, category_id):
    """删除分类"""
    try:
        categories = load_categories()
        
        if user_type not in ['bairuowei', 'appuser']:
            return jsonify({'success': False, 'message': '无效的用户类型'}), 400
        
        # 不允许删除预置分类
        protected = ['text_to_image', 'image_to_image', 'text_to_audio', 'text_to_video', 'other']
        if category_id in protected:
            return jsonify({'success': False, 'message': '不能删除系统预置分类'}), 400
        
        categories[user_type] = [cat for cat in categories[user_type] if cat['id'] != category_id]
        save_categories(categories)
        
        # 从模型的categories数组中移除该分类
        models = load_models()
        for model in models:
            if model.get('user_type') == user_type:
                # 支持新旧格式
                categories_list = model.get('categories', model.get('category', ['other']))
                if isinstance(categories_list, str):
                    categories_list = [categories_list]
                
                if category_id in categories_list:
                    categories_list.remove(category_id)
                    # 如果删除后没有分类了，添加到"其他"
                    if not categories_list:
                        categories_list = ['other']
                    model['categories'] = categories_list
                    # 删除旧的category字段
                    if 'category' in model:
                        del model['category']
        save_models(models)
        
        return jsonify({'success': True, 'message': '分类已删除'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500




@app.route('/api/chat', methods=['POST'])
def api_chat():
    """处理API聊天请求 - 调用api_models模块"""
    try:
        data = request.json
        model_id = data.get('model', 'doubao-seed-1-6-251015')
        text = data.get('text', '')
        images = data.get('images', [])
        
        app.logger.info(f"收到聊天请求 - 模型: {model_id}, 文本长度: {len(text)}, 图片数量: {len(images)}")
        
        # 调用api_models模块处理请求
        result = call_model(model_id, text, images)
        
        # 返回结果
        if result['success']:
            return jsonify({'success': True, 'response': result['response']})
        else:
            return jsonify({'success': False, 'response': result['response']}), 400
    
    except Exception as e:
        app.logger.error(f"处理聊天请求时出错: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'response': f'处理请求时出错: {str(e)}'}), 500


# ======================== 队列管理 API ========================

@app.route('/api/queue/stats', methods=['GET'])
def get_queue_stats():
    """获取所有队列统计信息（连接新队列系统）"""
    try:
        import requests
        
        # 调用新的队列系统 API
        response = requests.get('http://localhost:19999/queue/info', timeout=5)
        
        if response.status_code == 200:
            queue_data = response.json()
            
            # 转换数据格式以匹配前端期望
            stats = {}
            
            # 定义模型映射
            model_mapping = {
                "fireredtts2": "fireredtts2",
                "latentsync": "latentsync",
                "matanyone": "matanyone",
                "ben2": "ben2",
                "voxcpm": "voxcpm",
                "indextts": "indextts"
            }
            
            # 从队列系统获取各模型的统计信息
            models_data = queue_data.get('models', {})
            
            for backend_name, frontend_id in model_mapping.items():
                model_stats = models_data.get(backend_name, {})
                
                stats[frontend_id] = {
                    "total_queued": model_stats.get('queued', 0),
                    "total_processing": model_stats.get('processing', 0),
                    "total_completed": model_stats.get('completed', 0),
                    "total_failed": model_stats.get('failed', 0),
                    "avg_processing_time": model_stats.get('avg_processing_time', 0)
                }
            
            return jsonify(stats)
        else:
            # 返回默认空数据
            return jsonify({
                "latentsync": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
                "matanyone": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
                "ben2": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
                "voxcpm": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
                "fireredtts2": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
                "indextts": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0}
            })
    except Exception as e:
        app.logger.error(f"获取队列统计失败: {e}")
        # 返回默认空数据
        return jsonify({
            "latentsync": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
            "matanyone": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
            "ben2": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
            "voxcpm": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
            "fireredtts2": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0},
            "indextts": {"total_queued": 0, "total_processing": 0, "total_completed": 0, "total_failed": 0}
        })

@app.route('/api/queue/<model_name>/tasks', methods=['GET'])
def get_queue_tasks(model_name):
    """获取指定模型队列的任务列表（优化版）"""
    try:
        import requests
        from datetime import datetime
        
        # 从队列系统获取整体信息
        response = requests.get('http://localhost:19999/queue/info', timeout=5)
        
        if response.status_code == 200:
            queue_data = response.json()
            models_data = queue_data.get('models', {})
            model_stats = models_data.get(model_name, {})
            
            # 返回任务列表（基于统计数据）
            tasks = []
            current_time = datetime.now().strftime('%H:%M:%S')
            
            # 添加处理中的任务
            processing_count = model_stats.get('processing', 0)
            for i in range(processing_count):
                tasks.append({
                    'id': f'processing_task_{i+1}',
                    'status': 'processing',
                    'model': model_name,
                    'created_at': current_time,
                    'message': '正在GPU上处理...',
                    'progress': 50
                })
            
            # 添加排队中的任务
            queued_count = model_stats.get('queued', 0)
            for i in range(queued_count):
                tasks.append({
                    'id': f'queued_task_{i+1}',
                    'status': 'queued',
                    'model': model_name,
                    'position': i + 1,
                    'created_at': current_time,
                    'message': f'排队中（第 {i+1} 位）',
                    'progress': 0
                })
            
            # 返回成功响应
            return jsonify({
                'success': True,
                'tasks': tasks,
                'total': len(tasks),
                'stats': {
                    'queued': queued_count,
                    'processing': processing_count,
                    'completed': model_stats.get('completed', 0),
                    'failed': model_stats.get('failed', 0)
                },
                'timestamp': current_time
            })
        else:
            # 队列API返回错误
            return jsonify({
                'success': True,
                'tasks': [],
                'total': 0,
                'stats': {'queued': 0, 'processing': 0, 'completed': 0, 'failed': 0},
                'message': '队列系统暂时不可用'
            })
            
    except Exception as e:
        # 捕获所有异常，返回友好错误
        return jsonify({
            'success': True,
            'tasks': [],
            'total': 0,
            'stats': {'queued': 0, 'processing': 0, 'completed': 0, 'failed': 0},
            'message': '暂无任务',
            'error': str(e)
        })

@app.route('/api/task/<task_id>/status', methods=['GET'])
def get_task_status(task_id):
    """获取任务状态"""
    try:
        import requests
        response = requests.get(
            f'http://localhost:19999/api/v2/task/{task_id}/status',
            timeout=5
        )
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/task/<task_id>/cancel', methods=['POST'])
def cancel_task(task_id):
    """取消任务"""
    try:
        import requests
        response = requests.post(
            f'http://localhost:19999/api/v2/task/{task_id}/cancel',
            timeout=5
        )
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/model/<int:model_id>/readme', methods=['GET'])
def get_model_readme(model_id):
    """获取模型的README文件内容"""
    try:
        models = load_models()
        model = next((m for m in models if m['id'] == model_id), None)
        
        if not model:
            return jsonify({'success': False, 'message': '模型不存在'}), 404
        
        # 查找README文件
        service_path = model.get('service_path', '')
        readme_files = [
            'STARTUP_README.md',
            'README.md',
            'readme.md',
            'README.txt',
            'STARTUP_README.md',
            'readme.txt'
        ]
        
        readme_content = None
        readme_file_found = None
        
        for readme_file in readme_files:
            readme_path = os.path.join(service_path, readme_file)
            if os.path.exists(readme_path):
                try:
                    with open(readme_path, 'r', encoding='utf-8') as f:
                        readme_content = f.read()
                        readme_file_found = readme_file
                        break
                except Exception as e:
                    app.logger.error(f"读取README文件失败: {readme_path}, 错误: {str(e)}")
                    continue
        
        if readme_content:
            return jsonify({
                'success': True,
                'content': readme_content,
                'file_name': readme_file_found,
                'model_name': model.get('name', ''),
                'service_path': service_path
            })
        else:
            return jsonify({
                'success': False,
                'message': f'未找到README文件',
                'searched_files': readme_files,
                'service_path': service_path
            }), 404
            
    except Exception as e:
        app.logger.error(f"获取README失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


# ======================== BigModel API 管理 ========================

@app.route('/api/bigmodel/start', methods=['POST'])
def start_bigmodel_api():
    """启动 BigModel API 服务"""
    try:
        # BigModel API 项目路径
        api_path = '/home/bairuowei/bigmodel_api'
        start_script = os.path.join(api_path, 'start.sh')
        
        # 检查启动脚本是否存在
        if not os.path.exists(start_script):
            return jsonify({
                'success': False,
                'message': f'启动脚本不存在: {start_script}'
            }), 404
        
        # 执行启动脚本
        result = subprocess.run(
            ['bash', start_script],
            cwd=api_path,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            app.logger.info("BigModel API 启动成功")
            return jsonify({
                'success': True,
                'message': 'BigModel API 启动成功',
                'output': result.stdout
            })
        else:
            app.logger.error(f"BigModel API 启动失败: {result.stderr}")
            return jsonify({
                'success': False,
                'message': 'BigModel API 启动失败',
                'error': result.stderr
            }), 500
            
    except subprocess.TimeoutExpired:
        return jsonify({
            'success': False,
            'message': '启动超时，请稍后检查服务状态'
        }), 500
    except Exception as e:
        app.logger.error(f"启动 BigModel API 时发生错误: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'message': f'启动失败: {str(e)}'
        }), 500


@app.route('/api/bigmodel/stop', methods=['POST'])
def stop_bigmodel_api():
    """停止 BigModel API 服务"""
    try:
        # BigModel API 项目路径
        api_path = '/home/bairuowei/bigmodel_api'
        stop_script = os.path.join(api_path, 'stop.sh')
        
        # 检查停止脚本是否存在
        if not os.path.exists(stop_script):
            return jsonify({
                'success': False,
                'message': f'停止脚本不存在: {stop_script}'
            }), 404
        
        # 执行停止脚本
        result = subprocess.run(
            ['bash', stop_script],
            cwd=api_path,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            app.logger.info("BigModel API 停止成功")
            return jsonify({
                'success': True,
                'message': 'BigModel API 停止成功',
                'output': result.stdout
            })
        else:
            app.logger.error(f"BigModel API 停止失败: {result.stderr}")
            return jsonify({
                'success': False,
                'message': 'BigModel API 停止失败',
                'error': result.stderr
            }), 500
            
    except subprocess.TimeoutExpired:
        return jsonify({
            'success': False,
            'message': '停止超时，请稍后检查服务状态'
        }), 500
    except Exception as e:
        app.logger.error(f"停止 BigModel API 时发生错误: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'message': f'停止失败: {str(e)}'
        }), 500


# ======================== 队列监控模型管理 API ========================

QUEUE_MODELS_CONFIG_FILE = '/home/bairuowei/bigmodel_api/models_queue_config.json'

def load_queue_models_config():
    """加载队列模型配置"""
    try:
        if os.path.exists(QUEUE_MODELS_CONFIG_FILE):
            with open(QUEUE_MODELS_CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return {"models": [], "metadata": {"version": "1.0", "last_updated": datetime.now().isoformat()}}
    except Exception as e:
        app.logger.error(f"加载队列模型配置失败: {str(e)}")
        return {"models": [], "metadata": {"version": "1.0", "last_updated": datetime.now().isoformat()}}

def save_queue_models_config(config):
    """保存队列模型配置"""
    try:
        # 更新元数据
        config['metadata']['last_updated'] = datetime.now().isoformat()
        
        # 确保目录存在
        os.makedirs(os.path.dirname(QUEUE_MODELS_CONFIG_FILE), exist_ok=True)
        
        with open(QUEUE_MODELS_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        app.logger.error(f"保存队列模型配置失败: {str(e)}")
        return False

@app.route('/api/queue/models', methods=['GET'])
def get_queue_models():
    """获取所有队列监控模型"""
    try:
        config = load_queue_models_config()
        return jsonify({
            'success': True,
            'models': config.get('models', []),
            'metadata': config.get('metadata', {})
        })
    except Exception as e:
        app.logger.error(f"获取队列模型失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'获取失败: {str(e)}'
        }), 500

@app.route('/api/queue/models', methods=['POST'])
def add_queue_model():
    """添加新的队列监控模型"""
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': '需要管理员权限'}), 403
    
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['id', 'display_name', 'description', 'icon', 'primary_color']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'缺少必需字段: {field}'
                }), 400
        
        # 加载现有配置
        config = load_queue_models_config()
        
        # 检查ID是否已存在
        existing_ids = [model['id'] for model in config['models']]
        if data['id'] in existing_ids:
            return jsonify({
                'success': False,
                'message': f'模型ID "{data["id"]}" 已存在'
            }), 400
        
        # 添加新模型
        new_model = {
            'id': data['id'],
            'name': data['id'].title(),
            'display_name': data['display_name'],
            'description': data['description'],
            'icon': data['icon'],
            'color': {
                'primary': data['primary_color'],
                'gradient_start': data['primary_color'] + '1a',
                'gradient_end': data['primary_color'] + '0d',
                'border': data['primary_color'] + '33'
            },
            'queue_config': {
                'max_queue_size': 50,
                'default_timeout': 300,
                'max_retry': 3,
                'max_workers': 1
            },
            'enabled': data.get('enabled', True)
        }
        
        config['models'].append(new_model)
        
        # 保存配置
        if save_queue_models_config(config):
            app.logger.info(f"添加队列模型成功: {data['id']}")
            return jsonify({
                'success': True,
                'message': '模型添加成功',
                'model': new_model
            })
        else:
            return jsonify({
                'success': False,
                'message': '保存配置失败'
            }), 500
            
    except Exception as e:
        app.logger.error(f"添加队列模型失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'添加失败: {str(e)}'
        }), 500

@app.route('/api/queue/models/<model_id>', methods=['DELETE'])
def delete_queue_model(model_id):
    """删除队列监控模型"""
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': '需要管理员权限'}), 403
    
    try:
        config = load_queue_models_config()
        
        # 查找要删除的模型
        model_index = None
        for i, model in enumerate(config['models']):
            if model['id'] == model_id:
                model_index = i
                break
        
        if model_index is None:
            return jsonify({
                'success': False,
                'message': f'模型 "{model_id}" 不存在'
            }), 404
        
        # 删除模型
        deleted_model = config['models'].pop(model_index)
        
        # 保存配置
        if save_queue_models_config(config):
            app.logger.info(f"删除队列模型成功: {model_id}")
            return jsonify({
                'success': True,
                'message': '模型删除成功',
                'deleted_model': deleted_model
            })
        else:
            return jsonify({
                'success': False,
                'message': '保存配置失败'
            }), 500
            
    except Exception as e:
        app.logger.error(f"删除队列模型失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'删除失败: {str(e)}'
        }), 500


@app.route('/api/queue/models/scan', methods=['GET'])
def scan_new_models():
    """扫描 bigmodel_api 目录，发现新的模型接口"""
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': '需要管理员权限'}), 403
    
    try:
        # bigmodel_api 模型目录
        models_dir = '/home/bairuowei/bigmodel_api/models'
        
        if not os.path.exists(models_dir):
            return jsonify({
                'success': False,
                'message': f'模型目录不存在: {models_dir}'
            }), 404
        
        # 获取现有配置中的模型ID
        config = load_queue_models_config()
        existing_model_ids = [model['id'] for model in config.get('models', [])]
        
        # 扫描目录中的模型
        new_models = []
        
        for item in os.listdir(models_dir):
            model_path = os.path.join(models_dir, item)
            
            # 跳过文件和特殊目录
            if not os.path.isdir(model_path) or item.startswith('.') or item == '__pycache__':
                continue
            
            # 跳过已存在的模型
            if item in existing_model_ids:
                continue
            
            # 检查是否有 router.py 文件
            router_file = os.path.join(model_path, 'router.py')
            if not os.path.exists(router_file):
                continue
            
            # 分析模型信息
            model_info = analyze_model_directory(item, model_path)
            if model_info:
                new_models.append(model_info)
        
        app.logger.info(f"扫描完成，发现 {len(new_models)} 个新模型")
        
        return jsonify({
            'success': True,
            'new_models': new_models,
            'total_scanned': len([d for d in os.listdir(models_dir) if os.path.isdir(os.path.join(models_dir, d))]),
            'existing_count': len(existing_model_ids)
        })
        
    except Exception as e:
        app.logger.error(f"扫描新模型失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'扫描失败: {str(e)}'
        }), 500


def analyze_model_directory(model_id, model_path):
    """分析模型目录，提取模型信息"""
    try:
        router_file = os.path.join(model_path, 'router.py')
        
        # 读取 router.py 文件内容
        with open(router_file, 'r', encoding='utf-8') as f:
            router_content = f.read()
        
        # 提取模型信息
        model_info = {
            'id': model_id,
            'name': model_id.title(),
            'display_name': model_id.title(),
            'description': '自动发现的模型接口',
            'endpoints_count': 0,
            'suggested_icon': 'cube',
            'suggested_color': '#6366f1'
        }
        
        # 从注释中提取描述
        lines = router_content.split('\n')
        for i, line in enumerate(lines[:20]):  # 只检查前20行
            line = line.strip()
            if line.startswith('"""') or line.startswith("'''"):
                # 找到文档字符串
                doc_lines = []
                for j in range(i+1, min(i+10, len(lines))):
                    if '"""' in lines[j] or "'''" in lines[j]:
                        break
                    doc_lines.append(lines[j].strip())
                
                if doc_lines:
                    model_info['description'] = ' '.join(doc_lines).strip()
                break
        
        # 统计接口数量
        import re
        router_patterns = [
            r'@router\.(get|post|put|delete|patch)',
            r'@.*\.route\(',
        ]
        
        for pattern in router_patterns:
            matches = re.findall(pattern, router_content, re.IGNORECASE)
            model_info['endpoints_count'] += len(matches)
        
        # 根据模型名称推荐图标和颜色
        icon_mapping = {
            'tts': 'volume-up',
            'speech': 'microphone', 
            'audio': 'music',
            'video': 'video',
            'clip': 'scissors',
            'image': 'image',
            'text': 'font',
            'chat': 'message-circle',
            'llm': 'brain',
            'ai': 'magic'
        }
        
        color_mapping = {
            'tts': '#f59e0b',
            'speech': '#10b981',
            'audio': '#8b5cf6',
            'video': '#ef4444',
            'clip': '#06b6d4',
            'image': '#f97316',
            'text': '#6366f1',
            'chat': '#3b82f6',
            'llm': '#8b5cf6',
            'ai': '#ec4899'
        }
        
        model_lower = model_id.lower()
        for keyword, icon in icon_mapping.items():
            if keyword in model_lower:
                model_info['suggested_icon'] = icon
                model_info['suggested_color'] = color_mapping.get(keyword, '#6366f1')
                break
        
        return model_info
        
    except Exception as e:
        app.logger.error(f"分析模型目录 {model_id} 失败: {str(e)}")
        return None


@app.route('/api/queue/models/import', methods=['POST'])
def import_model():
    """导入新发现的模型到队列监控配置"""
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': '需要管理员权限'}), 403
    
    try:
        data = request.get_json()
        model_id = data.get('model_id')
        
        if not model_id:
            return jsonify({
                'success': False,
                'message': '缺少模型ID'
            }), 400
        
        # 重新分析模型目录获取最新信息
        model_path = f'/home/bairuowei/bigmodel_api/models/{model_id}'
        if not os.path.exists(model_path):
            return jsonify({
                'success': False,
                'message': f'模型目录不存在: {model_path}'
            }), 404
        
        model_info = analyze_model_directory(model_id, model_path)
        if not model_info:
            return jsonify({
                'success': False,
                'message': '无法分析模型信息'
            }), 400
        
        # 构建完整的模型配置
        new_model = {
            'id': model_info['id'],
            'name': model_info['name'],
            'display_name': model_info['display_name'],
            'description': model_info['description'],
            'icon': model_info['suggested_icon'],
            'color': {
                'primary': model_info['suggested_color'],
                'gradient_start': model_info['suggested_color'] + '1a',
                'gradient_end': model_info['suggested_color'] + '0d',
                'border': model_info['suggested_color'] + '33'
            },
            'queue_config': {
                'max_queue_size': 50,
                'default_timeout': 300,
                'max_retry': 3,
                'max_workers': 1
            },
            'enabled': True
        }
        
        # 加载现有配置
        config = load_queue_models_config()
        
        # 检查是否已存在
        existing_ids = [model['id'] for model in config['models']]
        if model_id in existing_ids:
            return jsonify({
                'success': False,
                'message': f'模型 "{model_id}" 已存在于配置中'
            }), 400
        
        # 添加新模型
        config['models'].append(new_model)
        
        # 保存配置
        if save_queue_models_config(config):
            app.logger.info(f"成功导入模型: {model_id}")
            return jsonify({
                'success': True,
                'message': '模型导入成功',
                'model': new_model
            })
        else:
            return jsonify({
                'success': False,
                'message': '保存配置失败'
            }), 500
            
    except Exception as e:
        app.logger.error(f"导入模型失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'导入失败: {str(e)}'
        }), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=6868)
