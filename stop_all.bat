@echo off
chcp 65001 > nul
echo ============================================
echo   HR Talent Matching + GraphTalk 종료
echo ============================================
echo.

:: 프로젝트 루트 디렉토리
set PROJECT_ROOT=%~dp0
cd /d %PROJECT_ROOT%

:: Node.js 프로세스 종료 (GraphTalk 프론트엔드)
echo [1/3] GraphTalk 프론트엔드 종료 중...
taskkill /f /im node.exe 2>nul
echo      프론트엔드 종료됨
echo.

:: Python 프로세스 종료 (백엔드 API들)
echo [2/3] API 서버 종료 중...
taskkill /f /fi "WINDOWTITLE eq HR-Talent-API*" 2>nul
taskkill /f /fi "WINDOWTITLE eq GraphTalk-API*" 2>nul
echo      API 서버 종료됨
echo.

:: Docker 컨테이너 종료
echo [3/3] Docker 컨테이너 종료 중...
docker-compose down
echo      Docker 컨테이너 종료됨
echo.

echo ============================================
echo   모든 서비스 종료 완료
echo ============================================
pause
