@echo off
chcp 65001 > nul
setlocal EnableDelayedExpansion

echo ============================================
echo   HR Talent Matching + GraphTalk 종료
echo ============================================
echo.

:: 프로젝트 루트 디렉토리
set PROJECT_ROOT=%~dp0
cd /d %PROJECT_ROOT%

:: 1. 포트 8000 프로세스 종료 (HR Talent API)
echo [1/4] HR Talent API 종료 중 (포트 8000)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000.*LISTENING"') do (
    taskkill /f /pid %%a 2>nul
    echo      PID %%a 종료됨
)
echo      HR Talent API 종료 완료
echo.

:: 2. 포트 8001 프로세스 종료 (GraphTalk API)
echo [2/4] GraphTalk API 종료 중 (포트 8001)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8001.*LISTENING"') do (
    taskkill /f /pid %%a 2>nul
    echo      PID %%a 종료됨
)
echo      GraphTalk API 종료 완료
echo.

:: 3. 포트 3000-3002 프로세스 종료 (GraphTalk 프론트엔드)
echo [3/4] GraphTalk 프론트엔드 종료 중 (포트 3000-3002)...
for %%p in (3000 3001 3002) do (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%%p.*LISTENING" 2^>nul') do (
        taskkill /f /pid %%a 2>nul
        echo      포트 %%p - PID %%a 종료됨
    )
)
echo      GraphTalk 프론트엔드 종료 완료
echo.

:: 4. Docker 컨테이너 종료 (선택)
echo [4/4] Docker 컨테이너...
choice /c YN /m "Docker 컨테이너도 종료할까요? (데이터 유지됨)"
if %errorlevel% equ 1 (
    echo      Docker 컨테이너 종료 중...
    docker-compose down
    echo      Docker 컨테이너 종료 완료
) else (
    echo      Docker 컨테이너 유지됨
)
echo.

:: 로그 파일 정리
if exist "%PROJECT_ROOT%.pids" (
    del /q "%PROJECT_ROOT%.pids\*.log" 2>nul
)

echo ============================================
echo   모든 서비스 종료 완료
echo ============================================
echo.

endlocal
pause
