#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# 读取文件
with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 找到api_chat函数的开始和结束位置
start_line = None
end_line = None
for i, line in enumerate(lines):
    if '@app.route(\'/api/chat\'' in line:
        start_line = i
    if start_line is not None and i > start_line and line.strip().startswith('except Exception as e:'):
        # 找到异常处理的最后一行
        for j in range(i, min(i+10, len(lines))):
            if 'return jsonify' in lines[j] and 'message' in lines[j]:
                end_line = j + 1
                break
        break

if start_line is not None and end_line is not None:
    # 准备新的函数代码
    new_function = '''@app.route('/api/chat', methods=['POST'])
def api_chat():
    """处理API聊天请求"""
    try:
        data = request.json
        model = data.get('model', 'doubao-seed-1-6-251015')
        text = data.get('text', '')
        images = data.get('images', [])
        
        app.logger.info(f"收到聊天请求 - 模型: {model}, 文本长度: {len(text)}, 图片数量: {len(images)}")
        
        # 根据模型选择API配置
        api_configs = {
            'doubao-seed-1-6-251015': {
                'token': '4d0ebc43-a432-4ecc-9622-2304041d4114',
                'supports_vision': True
            },
            'deepseek-v3-1-terminus': {
                'token': '26ece7c8-2f32-4b6d-8142-4d0b645cec42',
                'supports_vision': False
            }
        }
        
        config = api_configs.get(model, api_configs['doubao-seed-1-6-251015'])
        
        # 构建消息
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
            
            messages.append({
                "role": "user",
                "content": message_content
            })
        else:
            # 纯文本模型（如DeepSeek-V3）
            if not text:
                return jsonify({'success': False, 'message': '该模型不支持图片，请输入文本消息'}), 400
            
            messages = [
                {"role": "system", "content": "你是人工智能助手。"},
                {"role": "user", "content": text}
            ]
        
        if not messages:
            return jsonify({'success': False, 'message': '没有提供有效的消息内容'}), 400
        
        # 准备API请求
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config['token']}"
        }
        
        payload = {
            "model": model,
            "messages": messages
        }
        
        api_url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
        app.logger.info(f"发送API请求到: {api_url}, 模型: {model}")
        
        response = requests.post(api_url, headers=headers, json=payload, stream=False)
        response.raise_for_status()
        
        api_response = response.json()
        app.logger.info("API响应成功")
        
        if api_response and api_response.get('choices'):
            assistant_message = api_response['choices'][0]['message']['content']
            return jsonify({'success': True, 'response': assistant_message})
        else:
            app.logger.warning(f"API响应格式不正确或无内容: {api_response}")
            return jsonify({'success': False, 'message': 'API响应格式不正确或无内容'}), 500
    
    except requests.exceptions.RequestException as req_err:
        app.logger.error(f"API请求失败: {req_err}", exc_info=True)
        return jsonify({'success': False, 'message': f'API请求失败: {str(req_err)}'}), 500
    except Exception as e:
        app.logger.error(f"处理聊天请求时出错: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': f'处理请求失败: {str(e)}'}), 500

'''
    
    # 替换函数
    new_lines = lines[:start_line] + [new_function + '\n'] + lines[end_line:]
    
    # 保存文件
    with open('app.py', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    
    print(f"步骤2完成：更新API处理函数 (行 {start_line+1} 到 {end_line+1})")
else:
    print("未找到api_chat函数")
