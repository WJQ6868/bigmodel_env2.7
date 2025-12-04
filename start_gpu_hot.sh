#!/bin/bash
# GPU-Hot 启动脚本
# 用于启动 gpu-hot 监控服务

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 启动 GPU-Hot 监控服务...${NC}"

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker 未安装，请先安装 Docker${NC}"
    exit 1
fi

# 检查 nvidia-smi 是否可用
if ! command -v nvidia-smi &> /dev/null; then
    echo -e "${YELLOW}⚠️  警告: nvidia-smi 不可用，GPU 监控可能无法正常工作${NC}"
fi

# 检查端口是否已被占用
if lsof -Pi :1312 -sTCP:LISTEN -t >/dev/null 2>&1 || ss -tuln | grep -q ':1312 '; then
    echo -e "${YELLOW}⚠️  端口 1312 已被占用，尝试停止现有服务...${NC}"
    docker ps | grep gpu-hot | awk '{print $1}' | xargs -r docker stop 2>/dev/null || true
    sleep 2
fi

# 启动 gpu-hot 容器
echo -e "${GREEN}📦 启动 gpu-hot Docker 容器...${NC}"

# 使用官方 Docker 镜像
docker run -d \
    --name gpu-hot \
    --gpus all \
    -p 1312:1312 \
    --restart unless-stopped \
    ghcr.io/psalias2006/gpu-hot:latest

# 等待服务启动
echo -e "${GREEN}⏳ 等待服务启动...${NC}"
sleep 5

# 检查服务是否正常运行
if curl -s http://127.0.0.1:1312 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ GPU-Hot 服务已成功启动！${NC}"
    echo -e "${GREEN}📍 访问地址: http://localhost:1312${NC}"
    echo -e "${GREEN}📍 或通过代理: http://localhost:6868/gpu-hot${NC}"
else
    echo -e "${YELLOW}⚠️  服务可能还在启动中，请稍后访问 http://localhost:1312${NC}"
    echo -e "${YELLOW}💡 查看日志: docker logs gpu-hot${NC}"
fi

# 显示容器状态
echo -e "\n${GREEN}📊 容器状态:${NC}"
docker ps | grep gpu-hot || echo -e "${RED}❌ 容器未运行${NC}"

echo -e "\n${GREEN}💡 常用命令:${NC}"
echo -e "  查看日志: ${YELLOW}docker logs -f gpu-hot${NC}"
echo -e "  停止服务: ${YELLOW}docker stop gpu-hot${NC}"
echo -e "  启动服务: ${YELLOW}docker start gpu-hot${NC}"
echo -e "  删除容器: ${YELLOW}docker rm -f gpu-hot${NC}"
