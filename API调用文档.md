# MaxKB Chat Completions API 调用文档

## 基本信息

- **接口地址**: `http://192.168.3.136:7550/chat/api/019a2470-a392-73f2-8f01-2e9fde102310/chat/completions`
- **请求方法**: `POST`
- **应用 ID**: `019a2470-a392-73f2-8f01-2e9fde102310`
- **Base URL**: `http://192.168.3.136:7550`
- **API 路径**: `/chat/api/{app_id}/chat/completions`

## 认证方式

MaxKB API 使用 Bearer Token 认证方式。需要在请求头中携带 API Key。

### 请求头设置

```http
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

### 获取 API Key

1. 登录 MaxKB 管理后台
2. 进入应用概览页面
3. 点击 "API Key" 按钮获取或生成 API Key

**注意**: 请妥善保管 API Key，不要将其提交到代码仓库或公开分享。

## 接口说明

### Chat Completions 接口

发送消息并获取 AI 回复的接口。

#### 请求参数

**URL**: `POST /chat/api/{app_id}/chat/completions`

**Headers**:
```http
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

**Body 参数** (JSON):

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 模型名称，例如: `gpt-3.5-turbo` |
| `messages` | array | 是 | 消息列表，包含对话历史 |
| `stream` | boolean | 否 | 是否流式返回，默认 `false` |
| `temperature` | number | 否 | 温度参数，控制回复的随机性（0-1），默认 0.7 |
| `max_tokens` | number | 否 | 最大生成 token 数，默认 2048 |

**messages 数组元素结构**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `role` | string | 是 | 角色，可选值：`user`（用户）、`assistant`（助手）、`system`（系统） |
| `content` | string | 是 | 消息内容 |

#### 请求示例

**非流式请求**:
```json
{
  "model": "gpt-3.5-turbo",
  "messages": [
    {
      "role": "user",
      "content": "你好，请介绍一下你自己"
    }
  ],
  "stream": false
}
```

**流式请求**:
```json
{
  "model": "gpt-3.5-turbo",
  "messages": [
    {
      "role": "user",
      "content": "请详细介绍一下人工智能"
    }
  ],
  "stream": true
}
```

**带对话历史的请求**:
```json
{
  "model": "gpt-3.5-turbo",
  "messages": [
    {
      "role": "user",
      "content": "你好"
    },
    {
      "role": "assistant",
      "content": "你好！有什么可以帮助你的吗？"
    },
    {
      "role": "user",
      "content": "请介绍一下人工智能"
    }
  ],
  "stream": false
}
```

#### 响应格式

**非流式响应** (stream: false):

```json
{
  "id": "019a80e7-cbae-7512-ace2-d4f92adc70fe",
  "object": "chat.completion",
  "created": 0,
  "model": "",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "你好！有什么可以帮助你的吗？",
        "refusal": null,
        "annotations": null,
        "audio": null,
        "function_call": null,
        "tool_calls": null
      },
      "finish_reason": "stop",
      "logprobs": null,
      "chat_id": "7205074f-c11d-11f0-a27b-eca8dd785822",
      "answer_list": [
        {
          "view_type": "many_view",
          "content": "你好！有什么可以帮助你的吗？",
          "runtime_node_id": "4279ddbab5182839db42fec4583337b0f3b6e159",
          "chat_record_id": "019a80e7-cbae-7512-ace2-d4f92adc70fe",
          "child_node": {},
          "reasoning_content": "",
          "real_node_id": "4279ddbab5182839db42fec4583337b0f3b6e159"
        }
      ]
    }
  ],
  "usage": {
    "prompt_tokens": 16,
    "completion_tokens": 14,
    "total_tokens": 30,
    "completion_tokens_details": null,
    "prompt_tokens_details": null
  },
  "service_tier": null,
  "system_fingerprint": null
}
```

**响应字段说明**:

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `id` | string | 本次对话的唯一标识符 |
| `object` | string | 对象类型，固定为 `chat.completion` |
| `created` | number | 创建时间戳 |
| `model` | string | 使用的模型名称 |
| `choices` | array | 回复选项数组 |
| `choices[].index` | number | 选项索引 |
| `choices[].message` | object | 回复消息对象 |
| `choices[].message.role` | string | 角色，通常为 `assistant` |
| `choices[].message.content` | string | 回复内容 |
| `choices[].finish_reason` | string | 完成原因，通常为 `stop` |
| `choices[].chat_id` | string | 对话 ID |
| `usage` | object | Token 使用统计 |
| `usage.prompt_tokens` | number | 输入 token 数 |
| `usage.completion_tokens` | number | 输出 token 数 |
| `usage.total_tokens` | number | 总 token 数 |

**流式响应** (stream: true):

流式响应使用 Server-Sent Events (SSE) 格式，每行以 `data: ` 开头：

```
data: {"id":"chatcmpl-xxx","object":"chat.completion.chunk","created":1234567890,"model":"","choices":[{"index":0,"delta":{"role":"assistant","content":"你好"},"finish_reason":null}]}

data: {"id":"chatcmpl-xxx","object":"chat.completion.chunk","created":1234567890,"model":"","choices":[{"index":0,"delta":{"content":"！"},"finish_reason":null}]}

data: [DONE]
```

## 代码示例

### cURL 示例

**非流式请求**:
```bash
curl -X POST "http://192.168.3.136:7550/chat/api/019a2470-a392-73f2-8f01-2e9fde102310/chat/completions" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [
      {
        "role": "user",
        "content": "你好"
      }
    ],
    "stream": false
  }'
```

**流式请求**:
```bash
curl -X POST "http://192.168.3.136:7550/chat/api/019a2470-a392-73f2-8f01-2e9fde102310/chat/completions" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [
      {
        "role": "user",
        "content": "请介绍一下人工智能"
      }
    ],
    "stream": true
  }'
```

### Python 示例

```python
import requests
import json

class MaxKBChatClient:
    def __init__(self, base_url, app_id, api_key):
        """
        初始化 MaxKB 聊天客户端
        
        Args:
            base_url: Base URL，例如: http://192.168.3.136:7550
            app_id: 应用 ID，例如: 019a2470-a392-73f2-8f01-2e9fde102310
            api_key: API Key
        """
        self.base_url = base_url
        self.app_id = app_id
        self.api_key = api_key
        self.api_url = f"{base_url}/chat/api/{app_id}/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def chat(self, message, messages_history=None, stream=False, model="gpt-3.5-turbo", temperature=0.7, max_tokens=2048):
        """
        发送聊天消息
        
        Args:
            message: 用户消息内容
            messages_history: 对话历史列表（可选）
            stream: 是否流式返回
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数
            
        Returns:
            非流式：返回完整的响应 JSON
            流式：生成器，yield 每个内容块
        """
        # 构建消息列表
        if messages_history:
            messages = messages_history + [{"role": "user", "content": message}]
        else:
            messages = [{"role": "user", "content": message}]
        
        data = {
            "model": model,
            "messages": messages,
            "stream": stream
        }
        
        if not stream:
            data["temperature"] = temperature
            data["max_tokens"] = max_tokens
        
        if stream:
            # 流式请求
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=data,
                stream=True,
                timeout=60
            )
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: '):
                        content = line_str[6:]  # 移除 'data: ' 前缀
                        if content == '[DONE]':
                            break
                        try:
                            chunk = json.loads(content)
                            if 'choices' in chunk and len(chunk['choices']) > 0:
                                delta = chunk['choices'][0].get('delta', {})
                                if 'content' in delta:
                                    yield delta['content']
                        except json.JSONDecodeError:
                            pass
        else:
            # 非流式请求
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=data,
                timeout=60
            )
            response.raise_for_status()
            return response.json()
    
    def get_response_content(self, response):
        """
        从响应中提取回复内容
        
        Args:
            response: API 响应 JSON
            
        Returns:
            回复内容字符串
        """
        if 'choices' in response and len(response['choices']) > 0:
            return response['choices'][0]['message']['content']
        return None
    
    def get_usage(self, response):
        """
        从响应中提取 Token 使用统计
        
        Args:
            response: API 响应 JSON
            
        Returns:
            usage 字典
        """
        return response.get('usage', {})


# 使用示例
if __name__ == "__main__":
    # 初始化客户端
    client = MaxKBChatClient(
        base_url="http://192.168.3.136:7550",
        app_id="019a2470-a392-73f2-8f01-2e9fde102310",
        api_key="YOUR_API_KEY"  # 替换为实际的 API Key
    )
    
    # 示例 1: 非流式聊天
    print("=" * 60)
    print("示例 1: 非流式聊天")
    print("=" * 60)
    response = client.chat("你好，请介绍一下你自己", stream=False)
    content = client.get_response_content(response)
    usage = client.get_usage(response)
    
    print(f"回复: {content}")
    print(f"Token 使用: {usage}")
    print()
    
    # 示例 2: 流式聊天
    print("=" * 60)
    print("示例 2: 流式聊天")
    print("=" * 60)
    print("AI 回复: ", end='', flush=True)
    for chunk in client.chat("什么是人工智能？", stream=True):
        print(chunk, end='', flush=True)
    print()
    print()
    
    # 示例 3: 带对话历史的聊天
    print("=" * 60)
    print("示例 3: 带对话历史的聊天")
    print("=" * 60)
    messages_history = [
        {"role": "user", "content": "你好"},
        {"role": "assistant", "content": "你好！有什么可以帮助你的吗？"}
    ]
    response = client.chat("请介绍一下 Python 编程语言", messages_history=messages_history, stream=False)
    content = client.get_response_content(response)
    print(f"回复: {content}")
```

### JavaScript/Node.js 示例

```javascript
const axios = require('axios');

class MaxKBChatClient {
    constructor(baseUrl, appId, apiKey) {
        this.baseUrl = baseUrl;
        this.appId = appId;
        this.apiKey = apiKey;
        this.apiUrl = `${baseUrl}/chat/api/${appId}/chat/completions`;
        this.headers = {
            'Authorization': `Bearer ${apiKey}`,
            'Content-Type': 'application/json'
        };
    }
    
    async chat(message, messagesHistory = null, stream = false, model = 'gpt-3.5-turbo') {
        const messages = messagesHistory 
            ? [...messagesHistory, { role: 'user', content: message }]
            : [{ role: 'user', content: message }];
        
        const data = {
            model: model,
            messages: messages,
            stream: stream
        };
        
        if (stream) {
            // 流式请求需要使用 fetch
            const response = await fetch(this.apiUrl, {
                method: 'POST',
                headers: this.headers,
                body: JSON.stringify(data)
            });
            
            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            
            return {
                async *[Symbol.asyncIterator]() {
                    while (true) {
                        const { done, value } = await reader.read();
                        if (done) break;
                        
                        const chunk = decoder.decode(value);
                        const lines = chunk.split('\n');
                        
                        for (const line of lines) {
                            if (line.startsWith('data: ')) {
                                const content = line.slice(6);
                                if (content === '[DONE]') return;
                                try {
                                    const json = JSON.parse(content);
                                    if (json.choices && json.choices[0].delta.content) {
                                        yield json.choices[0].delta.content;
                                    }
                                } catch (e) {
                                    // 忽略解析错误
                                }
                            }
                        }
                    }
                }
            };
        } else {
            // 非流式请求
            const response = await axios.post(this.apiUrl, data, { headers: this.headers });
            return response.data;
        }
    }
    
    getResponseContent(response) {
        if (response.choices && response.choices.length > 0) {
            return response.choices[0].message.content;
        }
        return null;
    }
    
    getUsage(response) {
        return response.usage || {};
    }
}

// 使用示例
async function main() {
    const client = new MaxKBChatClient(
        'http://192.168.3.136:7550',
        '019a2470-a392-73f2-8f01-2e9fde102310',
        'YOUR_API_KEY'  // 替换为实际的 API Key
    );
    
    // 非流式聊天
    console.log('示例 1: 非流式聊天');
    const response = await client.chat('你好，请介绍一下你自己', null, false);
    console.log('回复:', client.getResponseContent(response));
    console.log('Token 使用:', client.getUsage(response));
    console.log();
    
    // 流式聊天
    console.log('示例 2: 流式聊天');
    console.log('AI 回复: ');
    const stream = await client.chat('什么是人工智能？', null, true);
    for await (const chunk of stream) {
        process.stdout.write(chunk);
    }
    console.log();
}

main().catch(console.error);
```

## 错误处理

### 常见错误码

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 1003 | 未登录，请先登录 | 检查 API Key 是否正确，是否在请求头中正确设置 |
| 1001 | 参数错误 | 检查请求参数格式是否正确 |
| 1002 | 权限不足 | 确认 API Key 是否有访问该应用的权限 |
| 400 | 请求错误 | 检查请求体格式和参数 |
| 500 | 服务器内部错误 | 联系管理员或稍后重试 |

### 错误响应格式

```json
{
  "code": 1003,
  "message": "未登录，请先登录",
  "data": null
}
```

### Python 错误处理示例

```python
import requests

try:
    response = client.chat("你好", stream=False)
    content = client.get_response_content(response)
    print(content)
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 401:
        print("认证失败，请检查 API Key")
    elif e.response.status_code == 400:
        print("请求参数错误")
        print(e.response.text)
    else:
        print(f"HTTP 错误: {e}")
except requests.exceptions.RequestException as e:
    print(f"请求错误: {e}")
```

## 最佳实践

1. **API Key 安全**
   - 使用环境变量存储 API Key，不要硬编码在代码中
   - 不要将 API Key 提交到版本控制系统
   - 定期轮换 API Key

2. **错误处理**
   - 始终实现完善的错误处理机制
   - 对于网络错误，实现重试逻辑
   - 记录错误日志以便调试

3. **性能优化**
   - 对于实时交互场景，使用流式请求
   - 合理设置超时时间
   - 对于批量请求，考虑使用异步处理

4. **对话历史管理**
   - 维护对话历史以保持上下文
   - 注意 token 限制，避免历史过长
   - 适时清理或总结历史对话

5. **监控和日志**
   - 记录 API 调用情况
   - 监控 token 使用量
   - 跟踪响应时间和错误率

## 环境变量配置示例

```bash
# .env 文件
MAXKB_BASE_URL=http://192.168.3.136:7550
MAXKB_APP_ID=019a2470-a392-73f2-8f01-2e9fde102310
MAXKB_API_KEY=your_api_key_here
```

```python
# 使用环境变量
import os
from dotenv import load_dotenv

load_dotenv()

client = MaxKBChatClient(
    base_url=os.getenv('MAXKB_BASE_URL'),
    app_id=os.getenv('MAXKB_APP_ID'),
    api_key=os.getenv('MAXKB_API_KEY')
)
```

## 测试脚本

创建一个简单的测试脚本 `test_api.sh`:

```bash
#!/bin/bash

API_URL="http://192.168.3.136:7550/chat/api/019a2470-a392-73f2-8f01-2e9fde102310/chat/completions"
API_KEY="${MAXKB_API_KEY:-YOUR_API_KEY}"

if [ "$API_KEY" = "YOUR_API_KEY" ]; then
    echo "错误: 请设置 MAXKB_API_KEY 环境变量"
    exit 1
fi

echo "测试 API 接口..."
curl -X POST "$API_URL" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [
      {
        "role": "user",
        "content": "你好"
      }
    ],
    "stream": false
  }' | jq '.'
```

使用方式:
```bash
export MAXKB_API_KEY="your_api_key"
chmod +x test_api.sh
./test_api.sh
```

## 更新日志

- 2024-11-14: 初始版本，包含完整的 API 调用文档和示例代码

## 相关资源

- MaxKB 管理后台: `http://192.168.3.136:7550`
- API 文档地址: `http://192.168.3.136:7550/chat/api-doc/`
