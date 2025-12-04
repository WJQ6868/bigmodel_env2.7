#!/bin/bash
# Paper2Video 最终验证脚本

echo "=================================="
echo "Paper2Video 集成最终验证"
echo "=================================="
echo ""

# 1. 检查 port_map
echo "1. 检查 port_map 配置..."
if grep -q '"Paper2Video": 7060' /home/bairuowei/bigmodel_env/app.py; then
    echo "   ✅ port_map 中已添加 Paper2Video: 7060"
else
    echo "   ❌ port_map 中未找到 Paper2Video"
fi
echo ""

# 2. 检查 models_config.json
echo "2. 检查 models_config.json..."
if grep -q '"name": "Paper2Video"' /home/bairuowei/bigmodel_env/models_config.json; then
    echo "   ✅ models_config.json 中已添加 Paper2Video"
    PORT=$(grep -A 5 '"name": "Paper2Video"' /home/bairuowei/bigmodel_env/models_config.json | grep '"port"' | grep -o '[0-9]*')
    echo "   ✅ 配置端口: $PORT"
else
    echo "   ❌ models_config.json 中未找到 Paper2Video"
fi
echo ""

# 3. 检查服务运行
echo "3. 检查 bigmodel_env 服务..."
if ps aux | grep -v grep | grep "bigmodel_env.*app.py" > /dev/null; then
    PID=$(ps aux | grep -v grep | grep "bigmodel_env.*app.py" | awk '{print $2}' | head -1)
    echo "   ✅ bigmodel_env 服务运行中 (PID: $PID)"
else
    echo "   ❌ bigmodel_env 服务未运行"
fi
echo ""

# 4. 检查端口
echo "4. 检查端口 6868..."
if lsof -i :6868 > /dev/null 2>&1; then
    echo "   ✅ 端口 6868 正在监听"
else
    echo "   ❌ 端口 6868 未监听"
fi
echo ""

# 5. 检查界面
echo "5. 检查 Web 界面..."
sleep 2
if curl -s "http://localhost:6868/" | grep -q "Paper2Video"; then
    echo "   ✅ Web 界面中找到 Paper2Video"
else
    echo "   ❌ Web 界面中未找到 Paper2Video"
fi
echo ""

# 6. 检查 Paper2Video 服务
echo "6. 检查 Paper2Video 服务 (端口 7060)..."
if ps aux | grep -v grep | grep "web_interface_local.py" > /dev/null; then
    echo "   ✅ Paper2Video 服务运行中"
else
    echo "   ⚠️  Paper2Video 服务未运行（需要手动启动）"
fi
echo ""

echo "=================================="
echo "验证完成！"
echo "=================================="
echo ""
echo "📝 访问地址:"
echo "   bigmodel_env: http://192.168.3.136:6868"
echo "   Paper2Video:  http://192.168.3.136:7060"
echo ""
echo "💡 下一步:"
echo "   1. 访问 bigmodel_env 界面"
echo "   2. 登录 bairuowei 账号"
echo "   3. 搜索 'Paper2Video' 或 '7060'"
echo "   4. 点击启动按钮"
echo ""
