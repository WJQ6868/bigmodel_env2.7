#!/bin/bash
# 模型健康检查脚本

echo '╔════════════════════════════════════════════════════════════════╗'
echo '║           模型健康检查工具                                      ║'
echo '╚════════════════════════════════════════════════════════════════╝'
echo ''

# 端口映射
declare -A PORT_MAP=(
    ["FireRedTTS2"]=7850
    ["InspireMusic"]=7840
    ["Deep-Live-Cam"]=7830
    ["deploy_wan2.2"]=7820
    ["HunyuanVideo-Avatar"]=7810
    ["OpenAvatarChat"]=8282
    ["videofactory-server"]=8000
    ["OmniAvatar"]=7800
    ["VoxCPM"]=7760
    ["Linly-Dubbing"]=7730
    ["LivePortrait"]=7710
    ["Fogsight"]=7330
)

# 路径映射
declare -A PATH_MAP=(
    ["FireRedTTS2"]="/home/bairuowei/FireRedTTS2"
    ["InspireMusic"]="/home/bairuowei/InspireMusic-Deployment"
    ["Deep-Live-Cam"]="/home/bairuowei/Deep-Live-Cam"
    ["deploy_wan2.2"]="/home/bairuowei/deploy_wan2.2"
    ["HunyuanVideo-Avatar"]="/home/bairuowei/HunyuanVideo-Avatar"
    ["OpenAvatarChat"]="/home/bairuowei/OpenAvatarChat"
    ["videofactory-server"]="/home/bairuowei/videofactory-server"
    ["OmniAvatar"]="/home/bairuowei/OmniAvatar"
    ["VoxCPM"]="/home/bairuowei/VoxCPM-Deployment"
    ["Linly-Dubbing"]="/home/bairuowei/Linly-Dubbing-Deployment"
    ["LivePortrait"]="/home/bairuowei/LivePortrait"
    ["Fogsight"]="/home/bairuowei/fogsight_model/fogsight"
)

echo '检查模型状态:'
echo '════════════════════════════════════════════════════════════════'

PROBLEM_MODELS=()

for model in "${!PORT_MAP[@]}"; do
    port=${PORT_MAP[$model]}
    path=${PATH_MAP[$model]}
    
    # 检查启动脚本
    if [ -f "$path/start.sh" ]; then
        # 检查端口
        if netstat -tlnp 2>/dev/null | grep -q ":$port "; then
            echo "✅ $model (端口 $port) - 运行中"
        else
            # 检查是否有残留PID文件
            if [ -f "$path/*.pid" 2>/dev/null ]; then
                echo "⚠️  $model (端口 $port) - 有PID文件但未运行"
                PROBLEM_MODELS+=("$model:$path")
            else
                echo "🔴 $model (端口 $port) - 未运行"
            fi
        fi
    else
        echo "❌ $model - 缺少启动脚本"
    fi
done

echo ''
echo '════════════════════════════════════════════════════════════════'

if [ ${#PROBLEM_MODELS[@]} -gt 0 ]; then
    echo "发现 ${#PROBLEM_MODELS[@]} 个问题模型（有PID文件但未运行）"
    echo ''
    for item in "${PROBLEM_MODELS[@]}"; do
        model=${item%%:*}
        path=${item#*:}
        echo "修复 $model:"
        cd "$path"
        # 清理PID文件
        rm -f *.pid 2>/dev/null
        echo "  已清理PID文件"
    done
else
    echo "未发现需要修复的问题"
fi

echo ''
echo '检查完成！'
