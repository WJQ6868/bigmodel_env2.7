#!/bin/bash
# 启动appuser用户的模型服务

MODEL_NAME=$1
SERVICE_PATH=$2
START_SCRIPT=$3

if [ -z "$MODEL_NAME" ] || [ -z "$SERVICE_PATH" ] || [ -z "$START_SCRIPT" ]; then
    echo "用法: $0 <模型名称> <服务路径> <启动脚本>"
    exit 1
fi

echo "正在启动 $MODEL_NAME 服务..."

# 切换到appuser用户并启动服务
# 使用SSH本地连接执行命令
ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null appuser@localhost "
    cd '$SERVICE_PATH'
    echo '当前用户: \$(whoami)'
    echo '当前目录: \$(pwd)'
    echo '执行启动脚本: $START_SCRIPT'
    
    # 检查启动脚本是否存在
    if [ -f '$START_SCRIPT' ]; then
        chmod +x '$START_SCRIPT'
        ./'$START_SCRIPT'
    else
        echo '错误: 启动脚本 $START_SCRIPT 不存在'
        exit 1
    fi
"

if [ $? -eq 0 ]; then
    echo "$MODEL_NAME 服务启动成功"
else
    echo "$MODEL_NAME 服务启动失败"
    exit 1
fi
