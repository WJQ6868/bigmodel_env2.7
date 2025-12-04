#!/bin/bash
# BigModel 停止脚本（只停止BigModel，不影响其他模型）

cd /home/bairuowei/bigmodel_env

echo "🛑 停止 BigModel 服务..."

# 检查PID文件
if [ ! -f bigmodel.pid ]; then
    echo "⚠️  未找到 bigmodel.pid 文件"
    echo "   尝试查找进程..."
    
    # 只查找bigmodel_env目录下的app.py进程
    PIDS=$(ps aux | grep "[p]ython.*app.py" | grep "bigmodel_env" | awk '{print $2}')
    
    if [ -z "$PIDS" ]; then
        echo "❌ 未找到 BigModel 进程"
        exit 1
    else
        echo "🔍 找到进程: $PIDS"
        for PID in $PIDS; do
            echo "   停止进程 $PID..."
            kill $PID 2>/dev/null
        done
    fi
else
    # 使用PID文件停止
    PID=$(cat bigmodel.pid)
    
    if ps -p $PID > /dev/null 2>&1; then
        echo "🔍 找到 BigModel 进程 (PID: $PID)"
        echo "   正在停止..."
        
        # 优雅停止
        kill $PID 2>/dev/null
        
        # 等待进程结束
        for i in {1..10}; do
            if ! ps -p $PID > /dev/null 2>&1; then
                break
            fi
            sleep 1
        done
        
        # 如果还在运行，强制停止
        if ps -p $PID > /dev/null 2>&1; then
            echo "   进程未响应，强制停止..."
            kill -9 $PID 2>/dev/null
            sleep 1
        fi
        
        if ! ps -p $PID > /dev/null 2>&1; then
            echo "✅ BigModel 已停止"
        else
            echo "❌ 无法停止进程 $PID"
            exit 1
        fi
    else
        echo "⚠️  PID $PID 对应的进程不存在"
    fi
    
    # 清理PID文件
    rm -f bigmodel.pid
fi

# 验证端口已释放
sleep 2
if netstat -tlnp 2>/dev/null | grep -q ":6868 "; then
    echo "⚠️  端口 6868 仍被占用"
else
    echo "✅ 端口 6868 已释放"
fi

echo ""
echo "📊 验证其他模型是否仍在运行："
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 检查VoxCPM
if ps aux | grep -v grep | grep -q "voxcpm.*app.py"; then
    echo "✅ VoxCPM 仍在运行"
else
    echo "⚠️  VoxCPM 未运行"
fi

# 检查index-tts
if ps aux | grep -v grep | grep -q "webui.py.*17861"; then
    echo "✅ index-tts 仍在运行"
else
    echo "⚠️  index-tts 未运行"
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

exit 0
