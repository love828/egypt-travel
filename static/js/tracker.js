/**
 * Egypt Travel - 浏览时长跟踪器
 * 记录用户在每个页面的停留时间
 */
(function() {
    'use strict';

    // 配置
    const HEARTBEAT_INTERVAL = 15;  // 每15秒发送一次心跳
    const PAGE = document.body.getAttribute('data-page') || 'unknown';

    let sessionId = getCookie('egypt_session_id');
    let totalSeconds = 0;
    let heartbeatTimer = null;
    let isActive = true;
    let visibilityTimer = null;

    // ---- 初始化 ----
    document.addEventListener('DOMContentLoaded', function() {
        if (!sessionId) {
            // 如果没有session_id，通过API获取
            fetch('/api/start_viewing', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({page: PAGE})
            })
            .then(r => r.json())
            .then(data => {
                sessionId = data.session_id;
                setCookie('egypt_session_id', sessionId, 365);
                startTracking();
            })
            .catch(() => { /* 离线时静默失败 */ });
        } else {
            // 已有session_id，直接开始
            fetch('/api/start_viewing', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({page: PAGE})
            }).catch(() => {});
            startTracking();
        }
    });

    // ---- 跟踪逻辑 ----
    function startTracking() {
        // 定期发送心跳
        heartbeatTimer = setInterval(function() {
            if (!isActive) return;
            totalSeconds += HEARTBEAT_INTERVAL;

            fetch('/api/heartbeat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    session_id: sessionId,
                    page: PAGE,
                    seconds: HEARTBEAT_INTERVAL
                })
            }).catch(() => {});
        }, HEARTBEAT_INTERVAL * 1000);

        // 页面可见性变化
        document.addEventListener('visibilitychange', function() {
            isActive = !document.hidden;
        });

        // 页面关闭/离开时发送最终数据
        window.addEventListener('beforeunload', function() {
            if (heartbeatTimer) {
                clearInterval(heartbeatTimer);
            }
            // 同步发送最后的心跳
            var xhr = new XMLHttpRequest();
            xhr.open('POST', '/api/end_viewing', false);
            xhr.setRequestHeader('Content-Type', 'application/json');
            xhr.send(JSON.stringify({
                session_id: sessionId,
                page: PAGE
            }));
        });
    }

    // ---- Cookie 工具 ----
    function getCookie(name) {
        var match = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'));
        return match ? match[2] : null;
    }

    function setCookie(name, value, days) {
        var expires = '';
        if (days) {
            var date = new Date();
            date.setTime(date.getTime() + days * 24 * 60 * 60 * 1000);
            expires = '; expires=' + date.toUTCString();
        }
        document.cookie = name + '=' + (value || '') + expires + '; path=/';
    }

    console.log('Egypt Tracker started - page:', PAGE);
})();
