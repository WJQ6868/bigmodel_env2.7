/**
 * MaxKB 自定义聊天窗口 - 使用OpenAI兼容API + Markdown支持
 * 参考官方文档: https://maxkb.cn/docs/v1/dev_manual/APIKey_chat/
 * 
 * API格式: POST /chat/api/{app_id}/chat/completions
 * 认证: Authorization: Bearer {api_key}
 */

class MaxKBChatWidget {
    constructor(config) {
        this.config = {
            maxkbUrl: config.maxkbUrl || 'http://192.168.3.136:7550',
            applicationId: config.applicationId || '019a2470-a392-73f2-8f01-2e9fde102310',
            apiKey: config.apiKey || 'application-3ab27c22794d5570826f2eac9580e75d',
            logoUrl: config.logoUrl || '/static/magicpensoft-logo.png',
            title: config.title || '神笔AI助手',
            position: config.position || 'bottom-right',
            zIndex: config.zIndex || 9999,
            ...config
        };
        
        this.isOpen = false;
        this.messages = [];
        this.init();
    }
    
    init() {
        this.loadMarkdownLibrary();
        this.injectStyles();
        this.createFloatingButton();
        this.createChatWindow();
        this.attachEventListeners();
    }
    
    loadMarkdownLibrary() {
        // 加载 marked.js 库
        if (!window.marked) {
            const script = document.createElement('script');
            script.src = 'https://cdn.jsdelivr.net/npm/marked@11.1.1/marked.min.js';
            script.async = true;
            document.head.appendChild(script);
        }
    }
    
    injectStyles() {
        const style = document.createElement('style');
        style.textContent = `
            .maxkb-widget-button {
                position: fixed;
                ${this.config.position.includes('bottom') ? 'bottom: 80px;' : 'top: 20px;'}
                ${this.config.position.includes('right') ? 'right: 20px;' : 'left: 20px;'}
                width: 60px;
                height: 60px;
                border-radius: 50%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
                cursor: pointer;
                z-index: ${this.config.zIndex};
                display: flex;
                align-items: center;
                justify-content: center;
                transition: all 0.3s ease;
                border: none;
                padding: 0;
            }
            
            .maxkb-widget-button:hover {
                transform: scale(1.1);
                box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
            }
            
            .maxkb-widget-button img {
                width: 40px;
                height: 40px;
                border-radius: 50%;
                object-fit: contain;
            }
            
            .maxkb-widget-container {
                position: fixed;
                ${this.config.position.includes('bottom') ? 'bottom: 150px;' : 'top: 90px;'}
                ${this.config.position.includes('right') ? 'right: 20px;' : 'left: 20px;'}
                width: 400px;
                height: 600px;
                background: white;
                border-radius: 16px;
                box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
                z-index: ${this.config.zIndex};
                display: none;
                flex-direction: column;
                overflow: hidden;
                transition: all 0.3s ease;
            }
            
            .maxkb-widget-container.open {
                display: flex;
            }
            
            .maxkb-widget-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 16px 20px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                flex-shrink: 0;
            }
            
            .maxkb-widget-header-left {
                display: flex;
                align-items: center;
                gap: 12px;
            }
            
            .maxkb-widget-logo {
                width: 36px;
                height: 36px;
                border-radius: 50%;
                background: white;
                padding: 4px;
                object-fit: contain;
            }
            
            .maxkb-widget-title {
                font-weight: 600;
                font-size: 16px;
            }
            
            .maxkb-widget-close {
                background: rgba(255, 255, 255, 0.2);
                border: none;
                color: white;
                width: 28px;
                height: 28px;
                border-radius: 50%;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 18px;
                transition: background 0.2s;
            }
            
            .maxkb-widget-close:hover {
                background: rgba(255, 255, 255, 0.3);
            }
            
            .maxkb-widget-messages {
                flex: 1;
                overflow-y: auto;
                padding: 20px;
                background: #f7f8fa;
            }
            
            .maxkb-message {
                display: flex;
                margin-bottom: 16px;
                animation: fadeIn 0.3s ease;
            }
            
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(10px); }
                to { opacity: 1; transform: translateY(0); }
            }
            
            .maxkb-message.user {
                justify-content: flex-end;
            }
            
            .maxkb-message-avatar {
                width: 32px;
                height: 32px;
                border-radius: 50%;
                flex-shrink: 0;
                object-fit: cover;
            }
            
            .maxkb-message.user .maxkb-message-avatar {
                order: 2;
                margin-left: 8px;
            }
            
            .maxkb-message.ai .maxkb-message-avatar {
                margin-right: 8px;
            }
            
            .maxkb-message-bubble {
                max-width: 70%;
                padding: 10px 14px;
                border-radius: 12px;
                word-wrap: break-word;
                font-size: 14px;
                line-height: 1.6;
            }
            
            .maxkb-message.user .maxkb-message-bubble {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            
            .maxkb-message.ai .maxkb-message-bubble {
                background: white;
                color: #333;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }
            
            /* Markdown 样式 */
            .maxkb-message-bubble h1,
            .maxkb-message-bubble h2,
            .maxkb-message-bubble h3,
            .maxkb-message-bubble h4 {
                margin: 12px 0 8px 0;
                font-weight: 600;
                color: #1a1a1a;
                line-height: 1.3;
            }
            
            .maxkb-message-bubble h1 { font-size: 1.4em; }
            .maxkb-message-bubble h2 { font-size: 1.2em; }
            .maxkb-message-bubble h3 { font-size: 1.1em; }
            .maxkb-message-bubble h4 { font-size: 1em; }
            
            .maxkb-message-bubble p {
                margin: 8px 0;
                line-height: 1.6;
            }
            
            .maxkb-message-bubble ul,
            .maxkb-message-bubble ol {
                margin: 8px 0;
                padding-left: 24px;
            }
            
            .maxkb-message-bubble li {
                margin: 4px 0;
                line-height: 1.5;
            }
            
            .maxkb-message-bubble code {
                background: rgba(102, 126, 234, 0.1);
                padding: 2px 6px;
                border-radius: 4px;
                font-family: 'Monaco', 'Courier New', Courier, monospace;
                font-size: 0.9em;
                color: #d63384;
            }
            
            .maxkb-message-bubble pre {
                background: #2d2d2d;
                color: #f8f8f2;
                padding: 12px;
                border-radius: 6px;
                overflow-x: auto;
                margin: 10px 0;
            }
            
            .maxkb-message-bubble pre code {
                background: none;
                padding: 0;
                color: #f8f8f2;
                font-size: 0.85em;
                display: block;
                white-space: pre;
            }
            
            .maxkb-message-bubble blockquote {
                border-left: 4px solid #667eea;
                padding-left: 12px;
                margin: 12px 0;
                color: #666;
                font-style: italic;
            }
            
            .maxkb-message-bubble strong {
                font-weight: 600;
                color: #1a1a1a;
            }
            
            .maxkb-message-bubble em {
                font-style: italic;
            }
            
            .maxkb-message-bubble a {
                color: #667eea;
                text-decoration: none;
            }
            
            .maxkb-message-bubble a:hover {
                text-decoration: underline;
            }
            
            .maxkb-message-bubble hr {
                border: none;
                border-top: 1px solid #e5e7eb;
                margin: 12px 0;
            }
            
            .maxkb-message-bubble table {
                border-collapse: collapse;
                width: 100%;
                margin: 10px 0;
                font-size: 0.9em;
            }
            
            .maxkb-message-bubble th,
            .maxkb-message-bubble td {
                border: 1px solid #e5e7eb;
                padding: 6px 10px;
                text-align: left;
            }
            
            .maxkb-message-bubble th {
                background: #f7f8fa;
                font-weight: 600;
            }
            
            .maxkb-widget-input-area {
                padding: 16px;
                background: white;
                border-top: 1px solid #e5e7eb;
                flex-shrink: 0;
            }
            
            .maxkb-widget-input-row {
                display: flex;
                gap: 8px;
            }
            
            .maxkb-widget-input {
                flex: 1;
                padding: 10px 14px;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                outline: none;
                font-size: 14px;
                transition: border-color 0.2s;
            }
            
            .maxkb-widget-input:focus {
                border-color: #667eea;
            }
            
            .maxkb-widget-send-btn {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                cursor: pointer;
                font-weight: 600;
                transition: transform 0.2s;
                white-space: nowrap;
            }
            
            .maxkb-widget-send-btn:hover:not(:disabled) {
                transform: scale(1.05);
            }
            
            .maxkb-widget-send-btn:disabled {
                opacity: 0.5;
                cursor: not-allowed;
            }
            
            .maxkb-widget-loading {
                display: none;
                margin-top: 8px;
                color: #667eea;
                font-size: 12px;
            }
            
            .maxkb-widget-loading.show {
                display: block;
            }
            
            .maxkb-welcome {
                text-align: center;
                padding: 40px 20px;
                color: #666;
            }
            
            .maxkb-welcome img {
                width: 80px;
                height: 80px;
                border-radius: 50%;
                margin-bottom: 16px;
                object-fit: contain;
            }
            
            .maxkb-welcome h3 {
                margin: 0 0 8px 0;
                color: #333;
                font-size: 18px;
            }
            
            .maxkb-welcome p {
                margin: 0;
                font-size: 14px;
            }
            
            @media (max-width: 768px) {
                .maxkb-widget-container {
                    width: calc(100vw - 40px);
                    height: calc(100vh - 120px);
                }
            }
        `;
        document.head.appendChild(style);
    }
    
    createFloatingButton() {
        const button = document.createElement('button');
        button.className = 'maxkb-widget-button';
        button.innerHTML = `
            <img src="${this.config.logoUrl}" alt="AI助手" />
        `;
        document.body.appendChild(button);
        this.button = button;
    }
    
    createChatWindow() {
        const container = document.createElement('div');
        container.className = 'maxkb-widget-container';
        
        container.innerHTML = `
            <div class="maxkb-widget-header">
                <div class="maxkb-widget-header-left">
                    <img src="${this.config.logoUrl}" alt="Logo" class="maxkb-widget-logo" />
                    <span class="maxkb-widget-title">${this.config.title}</span>
                </div>
                <button class="maxkb-widget-close" title="关闭">×</button>
            </div>
            <div class="maxkb-widget-messages" id="maxkb-messages">
                <div class="maxkb-welcome">
                    <img src="${this.config.logoUrl}" alt="Logo" />
                    <h3>您好！我是${this.config.title}</h3>
                    <p>有什么可以帮助您的吗？</p>
                </div>
            </div>
            <div class="maxkb-widget-input-area">
                <div class="maxkb-widget-input-row">
                    <input 
                        type="text" 
                        class="maxkb-widget-input" 
                        placeholder="输入您的问题..."
                        id="maxkb-input"
                    />
                    <button class="maxkb-widget-send-btn" id="maxkb-send">发送</button>
                </div>
                <div class="maxkb-widget-loading" id="maxkb-loading">
                    <span>AI正在思考...</span>
                </div>
            </div>
        `;
        
        document.body.appendChild(container);
        this.container = container;
        this.closeButton = container.querySelector('.maxkb-widget-close');
        this.messagesContainer = container.querySelector('#maxkb-messages');
        this.input = container.querySelector('#maxkb-input');
        this.sendButton = container.querySelector('#maxkb-send');
        this.loadingIndicator = container.querySelector('#maxkb-loading');
    }
    
    attachEventListeners() {
        this.button.addEventListener('click', () => this.toggleChat());
        this.closeButton.addEventListener('click', () => this.closeChat());
        this.sendButton.addEventListener('click', () => this.sendMessage());
        
        this.input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.isOpen) {
                this.closeChat();
            }
        });
    }
    
    toggleChat() {
        if (this.isOpen) {
            this.closeChat();
        } else {
            this.openChat();
        }
    }
    
    openChat() {
        this.container.classList.add('open');
        this.button.style.display = 'none';
        this.isOpen = true;
        this.input.focus();
    }
    
    closeChat() {
        this.container.classList.remove('open');
        this.button.style.display = 'flex';
        this.isOpen = false;
    }
    
    async sendMessage() {
        const message = this.input.value.trim();
        if (!message) return;
        
        this.addMessage(message, 'user');
        this.input.value = '';
        this.showLoading();
        this.sendButton.disabled = true;
        
        try {
            console.log('📡 发送消息到MaxKB (OpenAI兼容API)...', message);
            
            // 构建消息历史
            const apiMessages = this.messages.map(msg => ({
                role: msg.type === 'user' ? 'user' : 'assistant',
                content: msg.content
            }));
            
            const apiUrl = `${this.config.maxkbUrl}/chat/api/${this.config.applicationId}/chat/completions`;
            
            console.log('🔗 API URL:', apiUrl);
            
            const response = await fetch(apiUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${this.config.apiKey}`
                },
                body: JSON.stringify({
                    model: 'gpt-3.5-turbo',
                    messages: apiMessages,
                    stream: false
                })
            });
            
            console.log('📡 Response status:', response.status);
            
            if (response.ok) {
                const data = await response.json();
                console.log('✅ 收到AI回复:', data);
                
                // 解析OpenAI格式的响应
                const aiMessage = data.choices?.[0]?.message?.content || '抱歉，我无法回答这个问题。';
                this.addMessage(aiMessage, 'ai');
            } else {
                const errorText = await response.text();
                console.error('❌ API请求失败:', response.status, errorText);
                throw new Error(`API请求失败: ${response.status}`);
            }
        } catch (error) {
            console.error('❌ 发送消息失败:', error);
            this.addMessage('抱歉，网络连接出现问题，请稍后再试。', 'ai');
        } finally {
            this.hideLoading();
            this.sendButton.disabled = false;
        }
    }
    
    parseMarkdown(text) {
        // 如果 marked 库已加载，使用它
        if (window.marked) {
            return marked.parse(text);
        }
        
        // 否则使用简单的 Markdown 解析
        return this.simpleMarkdownParse(text);
    }
    
    simpleMarkdownParse(text) {
        // 简单的 Markdown 解析器
        let html = text;
        
        // 转义 HTML
        html = html.replace(/&/g, '&amp;')
                   .replace(/</g, '&lt;')
                   .replace(/>/g, '&gt;');
        
        // 代码块（必须在其他规则之前处理）
        html = html.replace(/```(\w+)?\n([\s\S]*?)```/g, function(match, lang, code) {
            return '<pre><code>' + code.trim() + '</code></pre>';
        });
        
        // 行内代码
        html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
        
        // 标题
        html = html.replace(/^#### (.*$)/gm, '<h4>$1</h4>');
        html = html.replace(/^### (.*$)/gm, '<h3>$1</h3>');
        html = html.replace(/^## (.*$)/gm, '<h2>$1</h2>');
        html = html.replace(/^# (.*$)/gm, '<h1>$1</h1>');
        
        // 粗体
        html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
        
        // 斜体
        html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
        
        // 有序列表
        const olRegex = /(?:^|\n)(\d+\.\s+.+?)(?=\n\n|\n(?!\d+\.)|$)/gs;
        html = html.replace(olRegex, function(match) {
            const items = match.trim().split('\n').map(line => {
                return line.replace(/^\d+\.\s+(.*)/, '<li>$1</li>');
            }).join('');
            return '<ol>' + items + '</ol>';
        });
        
        // 无序列表
        const ulRegex = /(?:^|\n)([-*]\s+.+?)(?=\n\n|\n(?![-*])|\n\d+\.|$)/gs;
        html = html.replace(ulRegex, function(match) {
            const items = match.trim().split('\n').map(line => {
                return line.replace(/^[-*]\s+(.*)/, '<li>$1</li>');
            }).join('');
            return '<ul>' + items + '</ul>';
        });
        
        // 链接
        html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank">$1</a>');
        
        // 分隔线
        html = html.replace(/^---$/gm, '<hr>');
        
        // 换行符转段落
        html = html.split('\n\n').map(para => {
            para = para.trim();
            // 如果已经是HTML标签，不要再包裹<p>
            if (para.match(/^<(h[1-4]|ul|ol|pre|blockquote|hr)/)) {
                return para;
            }
            return para ? '<p>' + para.replace(/\n/g, '<br>') + '</p>' : '';
        }).join('');
        
        return html;
    }
    
    addMessage(content, type) {
        const welcomeMsg = this.messagesContainer.querySelector('.maxkb-welcome');
        if (welcomeMsg) {
            welcomeMsg.remove();
        }
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `maxkb-message ${type}`;
        
        const avatar = document.createElement('img');
        avatar.className = 'maxkb-message-avatar';
        avatar.src = this.config.logoUrl;
        avatar.alt = type === 'user' ? '用户' : 'AI';
        
        const bubble = document.createElement('div');
        bubble.className = 'maxkb-message-bubble';
        
        // 对于 AI 消息，使用 Markdown 渲染
        if (type === 'ai') {
            bubble.innerHTML = this.parseMarkdown(content);
        } else {
            bubble.textContent = content;
        }
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(bubble);
        
        this.messagesContainer.appendChild(messageDiv);
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
        
        this.messages.push({ type, content });
    }
    
    showLoading() {
        this.loadingIndicator.classList.add('show');
    }
    
    hideLoading() {
        this.loadingIndicator.classList.remove('show');
    }
}

// 自动初始化
document.addEventListener('DOMContentLoaded', function() {
    window.maxkbWidget = new MaxKBChatWidget({
        maxkbUrl: 'http://192.168.3.136:7550',
        applicationId: '019a2470-a392-73f2-8f01-2e9fde102310',
        apiKey: 'application-3ab27c22794d5570826f2eac9580e75d',
        logoUrl: '/static/magicpensoft-logo.png',
        title: '神笔AI助手',
        position: 'bottom-right'
    });
    
    console.log('✅ MaxKB聊天窗口已初始化（OpenAI兼容API模式，支持Markdown）');
    console.log('📡 API URL: http://192.168.3.136:7550/chat/api/019a2470-a392-73f2-8f01-2e9fde102310/chat/completions');
});
