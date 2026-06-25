@echo off
title ALRSAT 公网服务
echo ============================================
echo   ALRSAT AI物流企业风险自评工具
echo   公网部署启动中...
echo ============================================
echo.
echo [1/2] 启动本地 HTTP 服务 (端口 5000)...
start "ALRSAT_Server" cmd /c "cd /d %~dp0 && python -m http.server 5000"
echo       等待服务就绪...
timeout /t 3 /nobreak >nul

echo [2/2] 启动 Cloudflare 隧道...
start "Cloudflare_Tunnel" cmd /k "C:\Users\asus\cloudflared.exe tunnel --url http://localhost:5000"
echo.
echo ============================================
echo   请在 Cloudflare_Tunnel 窗口中查看公网链接
echo   格式: https://xxx.trycloudflare.com
echo ============================================
echo.
echo ⚠️ 不要关闭本窗口和另外两个黑窗口
pause
