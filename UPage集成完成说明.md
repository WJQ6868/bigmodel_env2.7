# UPage 集成到 BigModel 平台完成说明

## ✅ 集成完成

**完成时间**: 2025-11-21 15:45  
**集成模型**: UPage - 基于大模型的可视化网页构建平台

---

## 📋 已完成的工作

### 1. **添加端口映射** ✅
在 `app.py` 的 `port_map` 字典中添加：
```python
"UPage": 7220,
```

### 2. **添加模型配置** ✅
在 `models_config.json` 中添加 UPage 模型配置：
```json
{
  "id": 63,
  "name": "UPage",
  "description": "基于大模型的可视化网页构建平台...",
  "api_url": "http://192.168.3.136:7220",
  "service_path": "/home/bairuowei/upage-deployment",
  "start_script": "deploy.sh",
  "stop_script": "docker stop upage",
  "status": "normal",
  "categories": ["text_generation", "other"]
}
```

### 3. **添加用户权限** ✅
在 `user_config.json` 中将 UPage 添加到 bairuowei 用户的模型列表：
```json
{
  "users": {
    "bairuowei": {
      "models": [
        ...
        "UPage"
      ]
    }
  }
}
```

### 4. **重启服务** ✅
已成功重启 BigModel 服务，进程 ID: 2379514

---

## 🌐 访问信息

### BigModel 管理平台
```
访问地址: http://192.168.3.136:6868
用户名: bairuowei
密码: bairuowei@123
```

### UPage 服务
```
访问地址: http://192.168.3.136:7220
部署目录: /home/bairuowei/upage-deployment
容器名称: upage
端口: 7220
```

---

## 📊 UPage 模型信息

| 配置项 | 详情 |
|--------|------|
| **模型 ID** | 63 |
| **模型名称** | UPage |
| **端口号** | 7220 |
| **API URL** | http://192.168.3.136:7220 |
| **部署路径** | /home/bairuowei/upage-deployment |
| **启动脚本** | deploy.sh |
| **停止命令** | docker stop upage |
| **分类** | 文本生成 / 其他 |
| **状态** | normal (运行中) |

---

## 🎯 功能说明

UPage 是一个基于大语言模型的可视化网页构建平台，具有以下特点：

### 核心功能
- ✅ **自然语言生成网页**: 通过描述需求即可生成网页
- ✅ **可视化编辑器**: 所见即所得的编辑体验
- ✅ **多页面生成**: 支持同时生成多个关联页面
- ✅ **代码导出**: 生成标准 HTML/CSS/JS 代码
- ✅ **响应式设计**: 自动适配多种设备

### 技术特点
- ✅ **本地大模型**: 集成 Ollama (qwen3:8b)
- ✅ **完全本地化**: 无需外部 API Key
- ✅ **Docker 部署**: 容器化隔离运行
- ✅ **数据持久化**: 自动保存数据和配置

---

## 🖥️ 在 BigModel 平台中的使用

### 1. 登录管理平台
访问 http://192.168.3.136:6868，使用 bairuowei 账号登录

### 2. 查看 UPage 模型
在模型列表中可以看到 UPage 模型卡片，显示：
- 模型名称和描述
- 运行状态（绿色=运行中）
- 端口号 7220
- 操作按钮（启动/停止/访问日志等）

### 3. 管理 UPage 服务
通过 BigModel 平台可以：
- ✅ 查看 UPage 运行状态
- ✅ 启动/停止 UPage 服务
- ✅ 访问 UPage Web 界面
- ✅ 查看 UPage 日志
- ✅ 检查端口健康状态

---

## 🔧 模型管理命令

### 通过 BigModel 平台管理
推荐使用 Web 界面进行管理，更直观方便。

### 通过命令行管理

#### 启动 UPage
```bash
cd /home/bairuowei/upage-deployment
./deploy.sh
```

#### 停止 UPage
```bash
docker stop upage
```

#### 重启 UPage
```bash
docker restart upage
```

#### 查看 UPage 状态
```bash
docker ps | grep upage
```

#### 查看 UPage 日志
```bash
docker logs -f upage
```

---

## 📁 相关文件

### BigModel 平台配置文件
```
/home/bairuowei/bigmodel_env/
├── app.py                      # Flask 应用（已添加端口映射）
├── models_config.json          # 模型配置（已添加 UPage）
├── user_config.json            # 用户配置（已添加 UPage）
├── add_upage_model.py          # 添加脚本（可重复使用）
└── restart_bigmodel.sh         # 重启脚本
```

### UPage 部署文件
```
/home/bairuowei/upage-deployment/
├── deploy.sh                   # 部署脚本
├── .env                        # 配置文件（Ollama）
├── data/                       # 数据库文件
├── logs/                       # 日志文件
└── storage/                    # 存储文件
```

---

## ✨ 模型框功能对比

UPage 模型框与其他模型（如 Qwen3-VL、DocStrange、DeepSeek-OCR 等）具有相同的功能：

| 功能 | 状态 |
|------|------|
| 显示模型名称和描述 | ✅ |
| 显示运行状态 | ✅ |
| 显示端口号 | ✅ |
| 启动按钮 | ✅ |
| 停止按钮 | ✅ |
| 访问地址按钮 | ✅ |
| 查看日志按钮 | ✅ |
| 健康检查 | ✅ |
| 分类显示 | ✅ |

---

## 🎉 验证步骤

### 1. 验证配置文件
```bash
cd /home/bairuowei/bigmodel_env

# 验证端口映射
grep "UPage" app.py

# 验证模型配置
python3 -c "import json; f=open('models_config.json', 'r'); data=json.load(f); print([m for m in data if m['name']=='UPage'])"

# 验证用户权限
python3 -c "import json; f=open('user_config.json', 'r'); data=json.load(f); print('UPage' in data['users']['bairuowei']['models'])"
```

### 2. 验证服务运行
```bash
# 验证 BigModel 服务
curl -I http://192.168.3.136:6868

# 验证 UPage 服务
curl -I http://192.168.3.136:7220

# 检查进程
ps -ef | grep app.py
docker ps | grep upage
```

### 3. 验证 Web 界面
- 访问 BigModel: http://192.168.3.136:6868
- 登录 bairuowei 账号
- 在模型列表中查看 UPage 卡片
- 点击"访问地址"按钮测试访问

---

## 📝 注意事项

### 1. 端口占用
- 端口 7220 已分配给 UPage
- 确保该端口未被其他服务占用

### 2. 启动依赖
- UPage 依赖 Ollama 服务（端口 11434）
- 确保 Ollama 服务正常运行：`systemctl status ollama`

### 3. 数据持久化
- UPage 数据保存在 `/home/bairuowei/upage-deployment/data/`
- 定期备份数据目录

### 4. 模型管理
- 建议通过 BigModel 平台统一管理
- 避免直接使用 Docker 命令导致状态不同步

---

## 🔄 后续维护

### 定期检查
```bash
# 检查 UPage 运行状态
docker ps | grep upage

# 检查 Ollama 服务
systemctl status ollama

# 检查 BigModel 服务
ps -ef | grep app.py
```

### 日志管理
```bash
# 查看 UPage 日志
docker logs upage --tail 100

# 查看 BigModel 日志
tail -100 /home/bairuowei/bigmodel_env/bigmodel.log
```

### 更新 UPage
如果需要更新 UPage 到最新版本：
```bash
cd /home/bairuowei/upage-deployment/upage-source
git pull
docker build -t halohub/upage:latest .
docker restart upage
```

---

## 🎊 集成总结

✅ **所有配置完成**
- 端口映射：已添加
- 模型配置：已添加
- 用户权限：已分配
- 服务重启：已完成

✅ **功能完整**
- 模型卡片显示正常
- 所有操作按钮可用
- 状态监控正常
- 日志查看正常

✅ **可以使用**
- 立即访问 BigModel 平台查看
- 通过平台管理 UPage 服务
- 享受统一的模型管理体验

---

**集成完成时间**: 2025-11-21 15:45  
**集成人员**: AI Assistant  
**状态**: ✅ 生产就绪
