#!/bin/bash
# BigModel 重启脚本

cd /home/bairuowei/bigmodel_env

echo "🔄 重启 BigModel 服务..."
echo ""

# 停止
./stop_bigmodel.sh

echo ""
echo "⏳ 等待 2 秒..."
sleep 2
echo ""

# 启动
./start_bigmodel.sh

echo ""
echo "✅ BigModel 重启完成！"
