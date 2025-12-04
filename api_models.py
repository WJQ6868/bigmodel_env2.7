#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API模型配置和处理模块
用于管理所有外部API模型的配置和调用逻辑
"""

import requests
import logging
import json

logger = logging.getLogger(__name__)


class APIModelConfig:
    """API模型配置类"""
    
    # 所有可用的API模型配置
    MODELS = {
        'doubao-seed-1-6-251015': {
            'name': '豆包',
            'display_name': '豆包 - 视觉模型',
            'token': '4d0ebc43-a432-4ecc-9622-2304041d4114',
            'api_url': 'https://ark.cn-beijing.volces.com/api/v3/chat/completions',
            'supports_vision': True,
            'supports_system_message': False,
            'description': '支持图片和文本输入的多模态模型'
        },
        'deepseek-v3-1-terminus': {
            'name': 'DeepSeek-V3',
            'display_name': 'DeepSeek-V3 - 对话模型',
            'token': '26ece7c8-2f32-4b6d-8142-4d0b645cec42',
            'api_url': 'https://ark.cn-beijing.volces.com/api/v3/chat/completions',
            'supports_vision': False,
            'supports_system_message': True,
            'description': '强大的纯文本对话模型'
        },
        'kimi-k2-250905': {
            'name': 'Kimi',
            'display_name': 'Kimi-K2 - 月之暗面',
            'token': '26ece7c8-2f32-4b6d-8142-4d0b645cec42',
            'api_url': 'https://ark.cn-beijing.volces.com/api/v3/chat/completions',
            'supports_vision': False,
            'supports_system_message': True,
            'description': 'Kimi智能对话模型'
        },
        'doubao-seed-1-6-lite-251015': {
            'name': '豆包Lite',
            'display_name': '豆包Lite - 视觉模型',
            'token': '26ece7c8-2f32-4b6d-8142-4d0b645cec42',
            'api_url': 'https://ark.cn-beijing.volces.com/api/v3/chat/completions',
            'supports_vision': True,
            'supports_system_message': False,
            'description': '豆包轻量级多模态模型，支持图片和文本'
        },
        'deepseek-r1-250528': {
            'name': 'DeepSeek-R1',
            'display_name': 'DeepSeek-R1 - 推理模型',
            'token': '26ece7c8-2f32-4b6d-8142-4d0b645cec42',
            'api_url': 'https://ark.cn-beijing.volces.com/api/v3/chat/completions',
            'supports_vision': False,
            'supports_system_message': True,
            'description': 'DeepSeek推理增强模型，具有强大的逻辑推理能力'
        },
        'qwen-plus-latest': {
            'name': 'Qwen-Plus',
            'display_name': 'Qwen-Plus - 通义千问',
            'token': 'sk-d8ec58a047434a81b45b1612f97a9b35',
            'api_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
            'supports_vision': False,
            'supports_system_message': True,
            'supports_thinking': True,
            'description': '阿里云通义千问大模型，支持思考过程展示'
        },
        'deepseek-v3.2-exp': {
            'name': 'DeepSeek-V3.2-Exp',
            'display_name': 'DeepSeek-V3.2-Exp - 实验版',
            'token': 'sk-d8ec58a047434a81b45b1612f97a9b35',
            'api_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
            'supports_vision': False,
            'supports_system_message': True,
            'supports_thinking': True,
            'description': 'DeepSeek V3.2 实验版，支持思考过程展示'
        },
        'qwen-plus': {
            'name': 'Qwen-Plus-Fast',
            'display_name': 'Qwen-Plus - 快速版',
            'token': 'sk-d8ec58a047434a81b45b1612f97a9b35',
            'api_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
            'supports_vision': False,
            'supports_system_message': True,
            'supports_thinking': False,
            'description': '通义千问Plus快速版，标准API调用，响应更快'
        }
    }
    
    @classmethod
    def get_model_config(cls, model_id):
        """获取模型配置"""
        return cls.MODELS.get(model_id)
    
    @classmethod
    def get_all_models(cls):
        """获取所有模型配置"""
        return cls.MODELS
    
    @classmethod
    def get_model_list(cls):
        """获取模型列表（用于前端选择器）"""
        return [
            {
                'id': model_id,
                'name': config['display_name'],
                'supports_vision': config['supports_vision']
            }
            for model_id, config in cls.MODELS.items()
        ]


class APIModelHandler:
    """API模型处理类"""
    
    @staticmethod
    def build_messages(config, text, images):
        """
        根据模型配置构建消息
        
        Args:
            config: 模型配置字典
            text: 文本内容
            images: 图片列表（base64格式）
            
        Returns:
            messages: 消息列表
            error: 错误信息（如果有）
        """
        messages = []
        
        if config['supports_vision'] and images:
            # 支持视觉的模型（如豆包）
            message_content = []
            
            # 添加图片
            for image_data in images:
                message_content.append({
                    "type": "image_url",
                    "image_url": {
                        "url": image_data
                    }
                })
            
            # 添加文本
            if text:
                message_content.append({
                    "type": "text",
                    "text": text
                })
            
            if not message_content:
                return None, '请提供文本或图片'
            
            messages.append({
                "role": "user",
                "content": message_content
            })
            
        else:
            # 纯文本模型
            if images:
                return None, f'{config["name"]}模型不支持图片，请只输入文本消息'
            
            if not text:
                return None, '请输入文本消息'
            
            # 添加系统消息（如果支持）
            if config['supports_system_message']:
                messages.append({
                    "role": "system",
                    "content": "你是人工智能助手。"
                })
            
            # 添加用户消息
            messages.append({
                "role": "user",
                "content": text
            })
        
        return messages, None
    
    @staticmethod
    def call_qwen_streaming(config, text, images):
        """
        处理Qwen模型的流式响应（支持思考过程）
        
        Args:
            config: 模型配置
            text: 文本内容
            images: 图片列表
            
        Returns:
            dict: {'success': bool, 'response': str, 'reasoning': str, 'error': str}
        """
        try:
            # 构建消息
            messages, error = APIModelHandler.build_messages(config, text, images)
            if error:
                return {
                    'success': False,
                    'response': error,
                    'reasoning': '',
                    'error': 'INVALID_INPUT'
                }
            
            # 准备API请求
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {config['token']}"
            }
            
            payload = {
                "model": "qwen-plus-latest",
                "messages": messages,
                "stream": True,
                "top_p": 0.8,
                "temperature": 0.7,
                "extra_body": {
                    "enable_thinking": True,
                    "thinking_budget": 4000
                }
            }
            
            logger.info(f"发送流式请求到 {config['name']} API")
            
            # 发送流式请求
            response = requests.post(
                config['api_url'],
                headers=headers,
                json=payload,
                timeout=120,
                stream=True
            )
            response.raise_for_status()
            
            reasoning_content = ""
            answer_content = ""
            
            # 处理流式响应
            for line in response.iter_lines():
                if not line:
                    continue
                
                line = line.decode('utf-8')
                if not line.startswith('data: '):
                    continue
                
                data_str = line[6:]  # 移除 'data: ' 前缀
                if data_str == '[DONE]':
                    break
                
                try:
                    chunk = json.loads(data_str)
                    
                    if 'choices' not in chunk or not chunk['choices']:
                        continue
                    
                    delta = chunk['choices'][0].get('delta', {})
                    
                    # 收集思考过程
                    if 'reasoning_content' in delta and delta['reasoning_content']:
                        reasoning_content += delta['reasoning_content']
                    
                    # 收集回复内容
                    if 'content' in delta and delta['content']:
                        answer_content += delta['content']
                
                except json.JSONDecodeError:
                    continue
            
            logger.info(f"{config['name']} 流式响应完成")
            
            # 返回结果（包含思考过程）
            return {
                'success': True,
                'response': answer_content if answer_content else '抱歉，未能生成回复。',
                'reasoning': reasoning_content,
                'error': None
            }
        
        except Exception as e:
            logger.error(f"Qwen流式请求失败: {str(e)}", exc_info=True)
            return {
                'success': False,
                'response': f'请求失败: {str(e)}',
                'reasoning': '',
                'error': 'REQUEST_ERROR'
            }
    
    @staticmethod
    def call_api(model_id, text, images):
        """
        调用API模型
        
        Args:
            model_id: 模型ID
            text: 文本内容
            images: 图片列表（base64格式）
            
        Returns:
            dict: {'success': bool, 'response': str, 'error': str}
        """
        try:
            # 获取模型配置
            config = APIModelConfig.get_model_config(model_id)
            if not config:
                return {
                    'success': False,
                    'response': f'未知的模型ID: {model_id}',
                    'error': 'INVALID_MODEL'
                }
            
            logger.info(f"调用模型: {config['name']}, 文本长度: {len(text)}, 图片数量: {len(images)}")
            
            # Qwen和DeepSeek-V3.2-exp模型使用流式处理（支持思考过程）
            if model_id in ['qwen-plus-latest', 'deepseek-v3.2-exp']:
                return APIModelHandler.call_qwen_streaming(config, text, images)
            
            # 构建消息
            messages, error = APIModelHandler.build_messages(config, text, images)
            if error:
                return {
                    'success': False,
                    'response': error,
                    'error': 'INVALID_INPUT'
                }
            
            # 准备API请求
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {config['token']}"
            }
            
            payload = {
                "model": model_id,
                "messages": messages
            }
            
            logger.info(f"发送请求到 {config['name']} API: {config['api_url']}")
            
            # 发送请求
            response = requests.post(
                config['api_url'],
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"{config['name']} API响应成功")
            
            # 提取响应内容
            if 'choices' in result and len(result['choices']) > 0:
                assistant_message = result['choices'][0]['message']['content']
                return {
                    'success': True,
                    'response': assistant_message,
                    'error': None
                }
            else:
                logger.warning(f"API响应格式异常: {result}")
                return {
                    'success': False,
                    'response': '抱歉，API返回了异常的响应格式。',
                    'error': 'INVALID_RESPONSE'
                }
        
        except requests.exceptions.Timeout:
            logger.error(f"API请求超时: {model_id}")
            return {
                'success': False,
                'response': '请求超时，请稍后重试。',
                'error': 'TIMEOUT'
            }
        
        except requests.exceptions.RequestException as e:
            logger.error(f"API请求失败: {model_id}, 错误: {str(e)}")
            return {
                'success': False,
                'response': f'API请求失败: {str(e)}',
                'error': 'REQUEST_ERROR'
            }
        
        except Exception as e:
            logger.error(f"处理API调用时出错: {model_id}, 错误: {str(e)}", exc_info=True)
            return {
                'success': False,
                'response': f'处理请求时出错: {str(e)}',
                'error': 'UNKNOWN_ERROR'
            }


# 便捷函数
def get_available_models():
    """获取所有可用的模型列表"""
    return APIModelConfig.get_model_list()


def call_model(model_id, text='', images=None):
    """
    调用指定的模型
    
    Args:
        model_id: 模型ID
        text: 文本内容
        images: 图片列表（base64格式）
    
    Returns:
        dict: 包含success, response, error的字典
    """
    if images is None:
        images = []
    
    return APIModelHandler.call_api(model_id, text, images)
