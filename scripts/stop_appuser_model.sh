#!/bin/bash
# 停止appuser用户的模型服务

MODEL_NAME=$1
SERVICE_PATH=$2
STOP_SCRIPT=$3

if [ -z "$MODEL_NAME" ] || [ -z "$SERVICE_PATH" ] || [ -z "$STOP_SCRIPT" ]; then
    echo "用法: $0 <模型名称> <服务路径> <停止脚本>"
    exit 1
fi

echo "正在停止 $MODEL_NAME 服务..."

# 切换到appuser用户并停止服务
# 使用su命令切换用户
su - appuser -c "
    cd '$SERVICE_PATH'
    echo '当前用户: \$(whoami)'
    echo '当前目录: \$(pwd)'
    echo '执行停止脚本: $STOP_SCRIPT'
    
    # 检查停止脚本是否存在
    if [ -f '$STOP_SCRIPT' ]; then
        chmod +x '$STOP_SCRIPT'
        ./'$STOP_SCRIPT'
    else
        echo '警告: 停止脚本 $STOP_SCRIPT 不存在，尝试手动停止进程'
        # 根据模型名称查找并停止相关进程
        case '$MODEL_NAME' in
            'CosyVoice')
                pkill -f 'webui.py.*port 50004'
                ;;
            'FunASR')
                pkill -f 'funasr'
                ;;
            'ComfyUI')
                pkill -f 'main.py.*comfyui'
                ;;
        esac
    fi
" <<< "bairuowei"

if [ $? -eq 0 ]; then
    echo "$MODEL_NAME 服务停止成功"
else
    echo "$MODEL_NAME 服务停止失败"
    exit 1
fi
