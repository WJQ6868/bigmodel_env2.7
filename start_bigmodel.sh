#!/bin/bash
# BigModel 启动脚本（集成 GPU-Hot 监控服务）

cd /home/bairuowei/bigmodel_env

echo "🚀 启动 BigModel 服务（包含 GPU-Hot 监控）..."
echo ""

# ==================== 启动 GPU-Hot 服务 ====================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 步骤 1/2: 启动 GPU-Hot 监控服务"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker 未安装，跳过 GPU-Hot 启动"
    echo "   如需 GPU 监控，请先安装 Docker"
else
    # 检查 nvidia-smi 是否可用
    if ! command -v nvidia-smi &> /dev/null; then
        echo "⚠️  警告: nvidia-smi 不可用，GPU 监控可能无法正常工作"
    fi

    # 检查 gpu-hot 容器是否已存在
    if docker ps -a | grep -q "gpu-hot"; then
        # 如果容器已存在但未运行，启动它
        if ! docker ps | grep -q "gpu-hot"; then
            echo "🔄 发现已存在的 gpu-hot 容器，正在启动..."
            docker start gpu-hot
            sleep 3
        else
            echo "✅ gpu-hot 容器已在运行"
        fi
    else
        # 检查端口是否已被占用
        if lsof -Pi :1312 -sTCP:LISTEN -t >/dev/null 2>&1 || ss -tuln | grep -q ':1312 '; then
            echo "⚠️  端口 1312 已被占用，尝试停止现有服务..."
            docker ps | grep gpu-hot | awk '{print $1}' | xargs -r docker stop 2>/dev/null || true
            sleep 2
        fi

        # 启动新的 gpu-hot 容器
        echo "📦 启动 gpu-hot Docker 容器..."
        docker run -d \
            --name gpu-hot \
            --gpus all \
            -p 1312:1312 \
            --restart unless-stopped \
            ghcr.io/psalias2006/gpu-hot:latest 2>&1 | grep -v "Unable to find image" || true
        
        # 等待服务启动
        echo "⏳ 等待 GPU-Hot 服务启动..."
        sleep 5
    fi

    # 检查服务是否正常运行
    if curl -s http://127.0.0.1:1312 > /dev/null 2>&1; then
        echo "✅ GPU-Hot 服务已启动"
        echo "   访问地址: http://localhost:1312"
        echo "   代理地址: http://localhost:6868/gpu-hot"
    else
        echo "⚠️  GPU-Hot 服务可能还在启动中"
        echo "   查看日志: docker logs gpu-hot"
    fi
fi

echo ""

# ==================== 启动 BigModel 服务 ====================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🌐 步骤 2/2: 启动 BigModel Web 服务"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 检查是否已经在运行
if [ -f bigmodel.pid ]; then
    OLD_PID=$(cat bigmodel.pid)
    if ps -p $OLD_PID > /dev/null 2>&1; then
        echo "⚠️  BigModel 已经在运行 (PID: $OLD_PID)"
        echo "   如需重启，请先执行: ./stop_bigmodel.sh"
        exit 1
    else
        echo "🔄 清理旧的PID文件..."
        rm -f bigmodel.pid
    fi
fi

# 检查端口占用
if netstat -tlnp 2>/dev/null | grep -q ":6868 "; then
    echo "⚠️  端口 6868 已被占用，正在清理..."
    lsof -ti:6868 | xargs kill -9 2>/dev/null || true
    sleep 2
fi

# 激活虚拟环境并启动服务
echo "🚀 启动 Flask 应用..."
source bin/activate
nohup python app.py > bigmodel.log 2>&1 &
PID=$!

# 保存PID
echo $PID > bigmodel.pid

# 等待启动
sleep 3

# 验证进程
if ps -p $PID > /dev/null 2>&1; then
    echo "✅ BigModel 启动成功!"
    echo "   进程ID: $PID"
    echo "   端口: 6868"
    echo "   访问地址: http://192.168.3.136:6868"
    echo "   日志文件: bigmodel.log"
    echo "   停止命令: ./stop_bigmodel.sh"
else
    echo "❌ BigModel 启动失败，查看日志:"
    tail -20 bigmodel.log
    rm -f bigmodel.pid
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 所有服务启动完成！"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📍 BigModel 主服务: http://192.168.3.136:6868"
echo "📍 GPU-Hot 监控: http://localhost:1312 (或通过主服务访问)"
echo ""
echo "💡 常用命令:"
echo "   停止所有服务: ./stop_bigmodel.sh"
echo "   查看 BigModel 日志: tail -f bigmodel.log"
echo "   查看 GPU-Hot 日志: docker logs -f gpu-hot"
echo ""

exit 0
