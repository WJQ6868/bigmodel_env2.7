#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MaxKB Chat Completions API 客户端
使用前请先设置 API Key
"""

import requests
import json
import sys
import os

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
            try:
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
            except requests.exceptions.RequestException as e:
                print(f"请求错误: {e}", file=sys.stderr)
                raise
        else:
            # 非流式请求
            try:
                response = requests.post(
                    self.api_url,
                    headers=self.headers,
                    json=data,
                    timeout=60
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 401:
                    print("认证失败，请检查 API Key", file=sys.stderr)
                elif e.response.status_code == 400:
                    print("请求参数错误", file=sys.stderr)
                    print(e.response.text, file=sys.stderr)
                raise
            except requests.exceptions.RequestException as e:
                print(f"请求错误: {e}", file=sys.stderr)
                raise
    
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


def main():
    """示例用法"""
    # 从环境变量读取配置，如果没有则使用默认值
    BASE_URL = os.getenv('MAXKB_BASE_URL', 'http://192.168.3.136:7550')
    APP_ID = os.getenv('MAXKB_APP_ID', '019a2470-a392-73f2-8f01-2e9fde102310')
    API_KEY = os.getenv('MAXKB_API_KEY', 'YOUR_API_KEY')
    
    # 检查 API Key
    if API_KEY == 'YOUR_API_KEY':
        print("错误: 请先设置 API Key")
        print("方法1: 设置环境变量: export MAXKB_API_KEY='your_api_key'")
        print("方法2: 直接修改脚本中的 API_KEY 值")
        sys.exit(1)
    
    # 初始化客户端
    client = MaxKBChatClient(BASE_URL, APP_ID, API_KEY)
    
    print("=" * 60)
    print("MaxKB Chat Completions API 客户端示例")
    print("=" * 60)
    print(f"Base URL: {BASE_URL}")
    print(f"App ID: {APP_ID}")
    print()
    
    # 示例 1: 非流式聊天
    print("示例 1: 非流式聊天")
    print("-" * 60)
    try:
        response = client.chat("你好，请介绍一下你自己", stream=False)
        content = client.get_response_content(response)
        usage = client.get_usage(response)
        
        print(f"回复: {content}")
        print(f"Token 使用: {usage}")
        print()
    except Exception as e:
        print(f"错误: {e}")
        print()
    
    # 示例 2: 流式聊天
    print("示例 2: 流式聊天")
    print("-" * 60)
    print("AI 回复: ", end='', flush=True)
    try:
        for chunk in client.chat("什么是人工智能？", stream=True):
            print(chunk, end='', flush=True)
        print()
        print()
    except Exception as e:
        print(f"\n错误: {e}")
        print()
    
    # 示例 3: 带对话历史的聊天
    print("示例 3: 带对话历史的聊天")
    print("-" * 60)
    try:
        messages_history = [
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "你好！有什么可以帮助你的吗？"}
        ]
        response = client.chat("请介绍一下 Python 编程语言", messages_history=messages_history, stream=False)
        content = client.get_response_content(response)
        print(f"回复: {content}")
    except Exception as e:
        print(f"错误: {e}")


if __name__ == "__main__":
    main()
