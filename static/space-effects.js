// 宇宙主题 - 星星和流星效果（性能优化版）

(function() {
    'use strict';
    
    // 性能优化配置
    const PERF_CONFIG = {
        maxStars: 80,              // 最大星星数量（从200+减少到80）
        shootingStarInterval: 6000, // 流星间隔增加到6秒
        useCSSStars: true,          // 优先使用CSS背景星星
        reducedAnimations: false     // 是否使用简化动画
    };
    
    // 创建星星容器
    function createStarsContainer() {
        const container = document.createElement('div');
        container.id = 'stars-container';
        container.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:0;';
        document.body.insertBefore(container, document.body.firstChild);
        return container;
    }
    
    // 生成星星（大幅减少数量）
    function createStars(container, count) {
        const fragment = document.createDocumentFragment();
        
        for (let i = 0; i < count; i++) {
            const star = document.createElement('div');
            star.className = 'star star-twinkle';
            
            // 随机位置
            const left = Math.random() * 100;
            const top = Math.random() * 100;
            
            // 随机大小（2-5px，更明显）
            const size = Math.random() > 0.9 ? 5 : (Math.random() > 0.7 ? 3.5 : 2);
            
            // 随机闪烁时长和延迟
            const duration = 2 + Math.random() * 3;
            const delay = Math.random() * 5;
            
            star.style.cssText = `
                left: ${left}%;
                top: ${top}%;
                width: ${size}px;
                height: ${size}px;
                --duration: ${duration}s;
                --delay: ${delay}s;
            `;
            
            fragment.appendChild(star);
        }
        
        container.appendChild(fragment);
    }
    
    // 创建流星（简化版）
    function createShootingStar() {
        const shootingStar = document.createElement('div');
        shootingStar.className = 'shooting-star';
        
        // 随机方向
        const direction = Math.random() > 0.5 ? 'right-to-left' : 'left-to-right';
        
        let left, top, x, y, angle;
        
        if (direction === 'right-to-left') {
            // 从右上到左下
            left = 70 + Math.random() * 30;
            top = Math.random() * 30;
            const distance = 400 + Math.random() * 400;
            angle = 40 + Math.random() * 20;
            const angleRad = (angle * Math.PI) / 180;
            x = -distance * Math.cos(angleRad);
            y = distance * Math.sin(angleRad);
            // 尾巴指向右上（运动的反方向）
            angle = 180 - angle;  // 修正：指向右上
        } else {
            // 从左上到右下
            left = Math.random() * 30;
            top = Math.random() * 30;
            const distance = 400 + Math.random() * 400;
            angle = 40 + Math.random() * 20;
            const angleRad = (angle * Math.PI) / 180;
            x = distance * Math.cos(angleRad);
            y = distance * Math.sin(angleRad);
            // 尾巴指向左上（运动的反方向）
            angle = -(180 - angle);  // 修正：指向左上
        }
        
        const duration = 2.5 + Math.random() * 1.5;
        
        shootingStar.style.cssText = `
            left: ${left}%;
            top: ${top}%;
            --x: ${x}px;
            --y: ${y}px;
            --duration: ${duration}s;
            --trail-angle: ${angle}deg;
        `;
        
        document.body.appendChild(shootingStar);
        
        // 使用requestAnimationFrame优化动画
        requestAnimationFrame(() => {
            shootingStar.classList.add('shooting-star-active');
        });
        
        // 自动清理
        setTimeout(() => {
            shootingStar.remove();
        }, duration * 1000 + 100);
    }
    
    // 定期创建流星（降低频率）
    function startShootingStars() {
        function scheduleNext() {
            const interval = PERF_CONFIG.shootingStarInterval + Math.random() * 4000;
            setTimeout(() => {
                createShootingStar();
                scheduleNext();
            }, interval);
        }
        scheduleNext();
    }
    
    // 初始化
    function init() {
        console.log('🌌 宇宙主题（性能优化版）加载中...');
        
        // 创建容器
        const container = createStarsContainer();
        
        // 大幅减少星星数量（固定数量，不依赖屏幕大小）
        const starCount = PERF_CONFIG.maxStars;
        
        // 创建少量星星
        createStars(container, starCount);
        
        // 延迟启动流星
        setTimeout(() => {
            startShootingStars();
        }, 3000);
        
        console.log(`✨ 宇宙主题已加载 - 星星数量: ${starCount}（已优化）`);
    }
    
    function scheduleInit() {
        if ('requestIdleCallback' in window) {
            requestIdleCallback(init);
        } else {
            setTimeout(init, 500);
        }
    }

    // 页面加载完成后延迟初始化，避免阻塞首屏渲染
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', scheduleInit);
    } else {
        scheduleInit();
    }

    // 移除窗口resize监听器（避免重复生成星星）
    // 如果需要响应式，可以使用防抖限制
    let resizeTimer;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(function() {
            console.log('🔄 窗口大小改变，星星位置已调整');
            // 不重新生成星星，只是记录日志
        }, 1000);
    });
    
})();
