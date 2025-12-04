# DeepAnalyze 集成到 bigmodel_env 说明

## ✅ 集成完成

**日期**: 2025-12-01  
**集成到**: bairuowei 账号下  
**模型ID**: 100

---

## 📋 已完成的配置

### 1. app.py 修改

在 `port_map` 字典中添加端口映射：

```python
"DeepAnalyze": 7070,
```

**位置**: `/home/bairuowei/bigmodel_env/app.py` 第 486 行

---

### 2. models_config.json 配置

添加完整模型配置：

```json
{
  "id": 100,
  "name": "DeepAnalyze",
  "description": "自主数据科学智能体大模型",
  "api_url": "http://192.168.3.136:7070",
  "service_path": "/home/bairuowei/DeepAnalyze-Deployment",
  "start_script": "start_DeepAnalyze.sh",
  "stop_script": "stop_DeepAnalyze.sh",
  "status": "normal",
  "has_web": true,
  "log_path": "/home/bairuowei/DeepAnalyze-Deployment/logs/vllm.log",
  "command_details": "自主数据科学分析模型\n端口: 7070 (Web UI), 8200 (Backend API), 8888 (vLLM)\n启动: bash start_DeepAnalyze.sh\n停止: bash stop_DeepAnalyze.sh\n状态检查: bash check_status.sh",
  "ports": "7070,8200,8100,8888"
}
```

---

### 3. GPU 内存优化

修改启动脚本以适应 GPU 内存限制：

**文件**: `/home/bairuowei/DeepAnalyze-Deployment/start_DeepAnalyze.sh`

**优化参数**:
```bash
--gpu-memory-utilization 0.4   # 从 0.9 降低到 0.4
--max-model-len 4096           # 从 8192 降低到 4096
```

**原因**: GPU 0 有 21.3GB 占用，GPU 1 有 27.1GB 占用，需要降低内存使用率避免冲突。

---

## 🌐 服务端口

| 服务 | 端口 | 说明 |
|------|------|------|
| **Web UI** | 7070 | 主要访问界面 |
| Backend API | 8200 | 后端API服务 |
| File Service | 8100 | 文件服务 |
| vLLM API | 8888 | 模型推理服务 |

---

## 🚀 使用方法

### 通过 bigmodel_env 管理

1. **访问管理界面**:
   ```
   http://192.168.3.136:5000
   ```

2. **登录 bairuowei 账号**:
   - 用户名: `bairuowei`
   - 密码: `bairuowei@123`

3. **找到 DeepAnalyze 模型框**:
   - 模型名称: DeepAnalyze
   - 端口: 7070
   - 描述: 自主数据科学智能体大模型

4. **启动/停止模型**:
   - 点击"启动"按钮启动服务
   - 点击"停止"按钮停止服务
   - 点击"访问"按钮打开 Web 界面

---

### 直接访问 Web 界面

**本地访问**:
```
http://localhost:7070
```

**局域网访问**:
```
http://192.168.3.136:7070
```

---

## 🔧 命令行管理

### 启动服务
```bash
cd /home/bairuowei/DeepAnalyze-Deployment
bash start_DeepAnalyze.sh
```

### 停止服务
```bash
cd /home/bairuowei/DeepAnalyze-Deployment
bash stop_DeepAnalyze.sh
```

### 检查状态
```bash
cd /home/bairuowei/DeepAnalyze-Deployment
bash check_status.sh
```

### 查看日志
```bash
# vLLM 日志
tail -f /home/bairuowei/DeepAnalyze-Deployment/logs/vllm.log

# Backend 日志
tail -f /home/bairuowei/DeepAnalyze-Deployment/logs/backend.log

# Frontend 日志
tail -f /home/bairuowei/DeepAnalyze-Deployment/logs/frontend.log
```

---

## 📊 模型功能

DeepAnalyze 是首个自主数据科学智能体大模型，支持：

### 1. 完整数据科学流程
- ✅ 数据准备和清洗
- ✅ 数据分析和探索
- ✅ 机器学习建模
- ✅ 数据可视化
- ✅ 报告自动生成

### 2. 多类型数据支持
- ✅ 结构化数据：CSV, Excel, 数据库
- ✅ 半结构化数据：JSON, XML, YAML
- ✅ 非结构化数据：TXT, Markdown

### 3. 自主执行
- ✅ 无需人工干预
- ✅ 自动生成分析师级别报告
- ✅ 完整的推理过程展示

---

## ⚠️ 注意事项

### GPU 内存管理

由于系统中运行多个模型，DeepAnalyze 配置为使用较低的 GPU 内存占用（40%）：

- 如果其他模型停止，可以提高内存利用率以获得更好性能
- 修改 `start_DeepAnalyze.sh` 中的 `--gpu-memory-utilization` 参数

### 端口冲突

确保以下端口未被占用：
- 7070 (Web UI)
- 8200 (Backend API)
- 8100 (File Service)
- 8888 (vLLM)

---

## 🔍 故障排查

### 问题 1: 启动失败 - GPU 内存不足

**症状**: vLLM 报错 "Free memory on device is less than desired GPU memory utilization"

**解决方案**:
1. 停止其他不用的模型释放 GPU 内存
2. 或降低 `--gpu-memory-utilization` 参数（已设为 0.4）

### 问题 2: 端口被占用

**症状**: 启动时提示端口已被使用

**解决方案**:
```bash
# 停止服务
bash stop_DeepAnalyze.sh

# 检查端口
netstat -tlnp | grep -E "7070|8200|8888"

# 重新启动
bash start_DeepAnalyze.sh
```

### 问题 3: 前端无法访问

**症状**: 浏览器无法打开 Web 界面

**解决方案**:
```bash
# 检查日志
tail -f /home/bairuowei/DeepAnalyze-Deployment/logs/frontend.log

# 重启服务
bash stop_DeepAnalyze.sh && bash start_DeepAnalyze.sh
```

---

## 📞 获取帮助

### 官方资源
- **GitHub**: https://github.com/ruc-datalab/DeepAnalyze
- **论文**: https://arxiv.org/abs/2510.16872
- **模型**: https://huggingface.co/RUC-DataLab/DeepAnalyze-8B

### 本地文档
- 完整部署文档: `/home/bairuowei/DeepAnalyze-Deployment/README.md`
- 快速启动指南: `/home/bairuowei/DeepAnalyze-Deployment/QUICKSTART.md`
- 部署成功报告: `/home/bairuowei/DeepAnalyze-Deployment/DEPLOYMENT_SUCCESS.md`

---

## ✅ 集成验证

### 配置验证

```bash
# 验证 port_map
grep "DeepAnalyze" /home/bairuowei/bigmodel_env/app.py

# 验证模型配置
python3 -c "import json; models=json.load(open('/home/bairuowei/bigmodel_env/models_config.json')); print([m for m in models if m['name']=='DeepAnalyze'][0])"
```

### 服务验证

```bash
# 检查服务状态
bash /home/bairuowei/DeepAnalyze-Deployment/check_status.sh

# 检查端口
netstat -tlnp | grep -E "7070|8200|8888"
```

---

## 🎉 集成完成

DeepAnalyze 已成功集成到 bigmodel_env 管理系统的 bairuowei 账号下！

**立即访问**: http://192.168.3.136:7070

---

**集成日期**: 2025-12-01  
**集成人员**: AI Assistant  
**版本**: v1.0
