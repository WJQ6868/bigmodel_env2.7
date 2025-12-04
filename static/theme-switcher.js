// 主题切换器 - 修复版

(function() {
    'use strict';
    
    // 从localStorage获取保存的主题，默认为紫色
    const savedTheme = localStorage.getItem('bigmodel-theme') || 'original';
    
    // 创建主题切换按钮 - 已移除，现在使用导航栏中的按钮
    // function createThemeSwitcher() { ... }
    
    // 应用主题
    function applyTheme(theme, skipReload = false) {
        const spaceThemeLink = document.querySelector('link[href*="space-theme.css"]');
        const starsContainer = document.getElementById('stars-container');
        
        if (theme === 'space') {
            // 启用宇宙主题
            document.body.classList.add('space-theme');
            if (spaceThemeLink) {
                spaceThemeLink.disabled = false;
            }
        } else {
            // 启用原始主题
            document.body.classList.remove('space-theme');
            if (spaceThemeLink) {
                spaceThemeLink.disabled = true;
            }
            
            // 移除星星容器
            if (starsContainer) {
                starsContainer.remove();
            }
            
            // 移除所有流星
            document.querySelectorAll('.shooting-star').forEach(star => star.remove());
        }
        
        // 保存主题选择
        localStorage.setItem('bigmodel-theme', theme);
        
        // 更新按钮样式和图标
        updateButton(theme);
        
        console.log('🎨 主题已切换到:', theme);
    }
    
    // 更新按钮图标
    function updateButton(theme) {
        const btn = document.getElementById('themeBtn');
        if (!btn) return;
        
        const icon = btn.querySelector('i');
        if (!icon) return;
        
        if (theme === 'space') {
            icon.className = 'fas fa-moon';
            btn.title = '切换到原始主题';
        } else {
            icon.className = 'fas fa-sun';
            btn.title = '切换到宇宙主题';
        }
    }
    
    // 切换主题
    function toggleTheme() {
        const currentTheme = localStorage.getItem('bigmodel-theme') || 'original';
        const newTheme = currentTheme === 'space' ? 'original' : 'space';
        
        // 保存新主题
        localStorage.setItem('bigmodel-theme', newTheme);
        
        // 刷新页面以应用新主题
        location.reload();
    }
    
    // 初始化
    function init() {
        // 不再创建新按钮，使用导航栏中已有的按钮
        const btn = document.getElementById('themeBtn');
        if (btn) {
            // 应用保存的主题
            applyTheme(savedTheme, true);
            
            // 添加点击事件
            btn.addEventListener('click', toggleTheme);
            
            console.log('🎨 主题切换器已加载 - 当前主题:', savedTheme);
        } else {
            // 如果找不到按钮，延迟重试（等待DOM加载）
            setTimeout(init, 100);
        }
    }
    
    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
    
    // 确保按钮在页面加载后也能显示
    window.addEventListener('load', function() {
        setTimeout(init, 100);
    });
    
})();
