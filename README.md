# BigModel 大模型管理平台

## 📖 项目简介

BigModel 是一个基于 Flask 的大模型管理平台，用于统一管理和监控多个 AI 模型服务。通过 Web 界面可以方便地查看模型状态、启动/停止服务、查看日志等。

**当前版本**: v2.6  
**发布日期**: 2025-11-26  
**访问地址**: http://192.168.3.136:6868  
**运行端口**: 6868

---

## 📁 项目结构

```
bigmodel_env/
├── app.py                      # Flask 主应用程序
├── models_config.json          # 模型配置文件（核心）
├── models_config.example.json  # 模型配置示例文件
├── categories_config.json      # 分类配置文件
├── user_config.json            # 用户配置文件
├── ssh_config.json             # SSH 配置文件
├── start_bigmodel.sh           # 启动脚本 ⭐
├── stop_bigmodel.sh            # 停止脚本 ⭐
├── restart_bigmodel.sh         # 重启脚本 ⭐
├── check_models_health.sh      # 模型健康检查脚本
├── bigmodel.pid                # 进程 PID 文件
├── bigmodel.log                # 运行日志文件
├── static/                     # 静态资源目录（CSS/JS）
├── templates/                  # HTML 模板目录
├── bin/                        # Python 虚拟环境可执行文件
├── lib/                        # Python 虚拟环境库文件
└── README.md                   # 本文件
```

---

## 🚀 快速开始

### 1. 启动服务

```bash
cd /home/bairuowei/bigmodel_env
./start_bigmodel.sh
```

启动成功后会显示：
```
✅ BigModel 启动成功!
   进程ID: XXXX
   端口: 6868
   访问地址: http://192.168.3.136:6868
   日志文件: bigmodel.log
```

### 2. 停止服务

```bash
cd /home/bairuowei/bigmodel_env
./stop_bigmodel.sh
```

### 3. 重启服务

```bash
cd /home/bairuowei/bigmodel_env
./restart_bigmodel.sh
```

### 4. 查看运行状态

```bash
# 查看进程
ps -ef | grep app.py

# 查看端口占用
netstat -tlnp | grep 6868

# 查看实时日志
tail -f /home/bairuowei/bigmodel_env/bigmodel.log
```

---

## 🎯 主要功能

### 1. 模型管理
- **查看模型状态**：实时显示所有模型的运行状态（运行中/已停止/异常）
- **启动/停止模型**：通过 Web 界面一键启动或停止模型服务
- **模型分类**：按功能分类显示模型（语音、图像、视频等）
- **搜索功能**：快速搜索和定位模型

### 2. 监控功能
- **健康检查**：自动检测模型服务健康状态
- **日志查看**：查看模型运行日志
- **资源监控**：查看系统资源使用情况

### 3. 远程管理
- **SSH 连接**：支持通过 SSH 远程管理模型服务
- **多用户隔离**：不同用户管理各自的模型服务

---

## 📋 管理的模型列表

### bairuowei 用户的模型：
- index-ttx2（文本转语音）
- facefusion（人脸融合）
- LatentSync（语音同步）
- FireRedTTS2（文本转语音）
- InspireMusic（音乐生成）
- Deep-Live-Cam（实时相机）
- deploy_wan2.2（语音克隆）
- HunyuanVideo-Avatar（视频生成）
- OpenAvatarChat（数字人对话）
- videofactory-server（视频工厂）
- OmniAvatar（全能数字人）
- ACE-Step-Deployment（ACE 步进）
- VoxCPM（语音合成）

### appuser 用户的模型：
- CosyVoice（语音合成）
- FunASR（语音识别）
- ComfyUI（UI 工作流）
- MuseTalk（音乐对话）
- OpenCut（视频剪辑）
- Qwen-Image（图像生成）
- SenseVoice（语音感知）
- ollama（大语言模型）
- xinference（推理引擎）

---

## 🔧 配置文件说明

### 1. models_config.json
核心配置文件，定义所有模型的详细信息：
- `name`: 模型名称
- `category`: 模型分类
- `path`: 模型服务路径
- `port`: 运行端口
- `url`: 访问 URL
- `status`: 运行状态
- `gpu`: 使用的 GPU 编号

### 2. user_config.json
用户配置文件，定义用户和其管理的模型：
```json
{
  "users": {
    "username": {
      "password": "密码",
      "description": "用户描述",
      "models": ["模型1", "模型2"]
    }
  }
}
```

### 3. categories_config.json
分类配置文件，定义模型的分类和图标。

### 4. ssh_config.json
SSH 配置文件，定义远程连接信息。

---

## 🛠️ 常见问题

### 1. 启动失败怎么办？

```bash
# 查看日志
cat bigmodel.log

# 检查端口占用
netstat -tlnp | grep 6868

# 清理残留进程
lsof -ti:6868 | xargs kill -9
```

### 2. 如何添加新模型？

编辑 `models_config.json` 文件，添加新模型的配置：
```json
{
  "name": "新模型名称",
  "category": "分类",
  "path": "/模型路径",
  "port": 端口号,
  "url": "http://IP:端口",
  "status": "stopped",
  "gpu": "GPU编号"
}
```

### 3. 如何检查所有模型健康状态？

```bash
cd /home/bairuowei/bigmodel_env
./check_models_health.sh
```

### 4. 忘记密码怎么办？

编辑 `user_config.json` 或 `app.py` 中的账号配置，修改密码。

---

## 📝 日志管理

### 查看实时日志
```bash
tail -f bigmodel.log
```

### 清理日志
```bash
# 清空日志（谨慎操作）
> bigmodel.log

# 或者删除后自动生成新日志
rm bigmodel.log
```

### 日志文件大小控制
定期检查日志文件大小，防止占用过多磁盘空间：
```bash
ls -lh bigmodel.log
```

---

## ⚙️ 技术栈

- **后端框架**: Flask (Python)
- **前端**: HTML5 + CSS3 + JavaScript
- **进程管理**: Shell Script + PID 文件
- **配置格式**: JSON
- **日志系统**: Python logging

---

## 📞 维护建议

1. **定期备份配置文件**
   ```bash
   cp models_config.json models_config.json.backup_$(date +%Y%m%d)
   ```

2. **定期清理日志文件**
   ```bash
   # 保留最近1000行
   tail -1000 bigmodel.log > bigmodel.log.tmp
   mv bigmodel.log.tmp bigmodel.log
   ```

3. **定期检查模型健康状态**
   ```bash
   ./check_models_health.sh
   ```

4. **监控磁盘空间**
   ```bash
   df -h /home/bairuowei/bigmodel_env
   ```

---

## 🔄 更新历史

### v2.1.0 (2025-11-03)
- 整理项目结构
- 删除备份文件和临时文档
- 优化日志管理
- 添加 README 使用手册

### v2.6 (2025-11-26)
- 🎨 **界面优化**: 简化GPU队列监控界面，移除复杂功能
- 🐛 **问题修复**: 解决VoxCPM模型启动失败问题，安装缺失的safehttpx依赖
- 📱 **响应式改进**: 优化模型卡片布局，改用auto-fit网格系统
- 🧹 **代码清理**: 移除冗余的API接口和JavaScript代码
- ⚡ **性能提升**: 简化模型管理流程，提升系统稳定性
- 🔧 **技术改进**: 清理管理员界面，保持核心功能

### v2.0.0 (2025-11-01)
- 新增搜索功能
- 优化界面设计
- 添加搜索历史记录

---

## 📧 联系方式

如有问题或建议，请联系系统管理员。

---

**最后更新**: 2025-11-26  
**维护者**: bairuowei
## DiffRhythm2 模型框

- 部署位置：`/home/bairuowei/DiffRhythm2-Deployment/repo/DiffRhythm2`
- 端口配置：`7150`（`app.py` 的 `port_map` 已添加 `"DiffRhythm2": 7150`）
- 启停脚本：`start.sh` / `stop.sh`（使用 `conda run -n diffrhythm2`）
- 功能说明：歌词解析（支持结构标记），风格提示（文本或参考音频），自动下载权重，输出 MP3 到 `results` 目录；提供 Gradio WebUI
- 使用注意事项：
  - 需存在 Conda 环境 `diffrhythm2`（Python 3.10）并已安装 `requirements.txt`
  - 首次运行自动下载模型权重，耗时较长
  - 如本机无法访问 localhost，WebUI 启动参数已启用共享链接兼容
