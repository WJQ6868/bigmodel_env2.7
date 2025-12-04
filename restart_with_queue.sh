#!/bin/bash
# GPU队列监控系统 - 重启脚本

echo "🔄 重启bigmodel服务（带队列监控）"
echo "================================"

# 停止所有旧进程
echo "1. 停止旧进程..."
pkill -9 -f "python.*app.py" 2>/dev/null
sleep 3

# 清理端口
echo "2. 清理端口..."
lsof -ti:6868 | xargs kill -9 2>/dev/null
sleep 2

# 清理缓存
echo "3. 清理缓存..."
cd /home/bairuowei/bigmodel_env
rm -rf __pycache__/*.pyc 2>/dev/null

# 启动服务
echo "4. 启动Web服务..."
nohup /home/bairuowei/bigmodel_env/bin/python app.py > bigmodel.log 2>&1 &
NEW_PID=$!
echo $NEW_PID > bigmodel.pid
echo "✅ Web服务已启动，PID: $NEW_PID"

# 等待启动
sleep 5

# 测试服务
echo ""
echo "5. 测试服务..."
echo "- Web界面: http://192.168.3.136:6868"
echo "- 队列API: http://192.168.3.136:6868/api/queue/stats"
echo "- API服务: http://192.168.3.136:19999/api/v2/health"

curl -s http://localhost:6868/api/queue/stats 2>&1 | head -5
echo ""
echo "================================"
echo "✅ 部署完成！请刷新浏览器查看队列监控面板"
