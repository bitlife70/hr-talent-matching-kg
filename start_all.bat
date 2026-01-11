@echo off
chcp 65001 > nul
setlocal EnableDelayedExpansion

echo ============================================
echo   HR Talent Matching + GraphTalk 시작
echo ============================================
echo.

:: 프로젝트 루트 디렉토리
set PROJECT_ROOT=%~dp0
cd /d %PROJECT_ROOT%

:: PID 파일 디렉토리
if not exist "%PROJECT_ROOT%.pids" mkdir "%PROJECT_ROOT%.pids"

:: 1. Docker 컨테이너 시작 (Neo4j, PostgreSQL)
echo [1/5] Docker 컨테이너 시작 중...
docker-compose up -d
if %errorlevel% neq 0 (
    echo [오류] Docker 시작 실패. Docker Desktop이 실행 중인지 확인하세요.
    pause
    exit /b 1
)
echo      Docker 컨테이너 시작 완료
echo.

:: Docker 컨테이너가 완전히 시작될 때까지 대기
echo [2/5] 데이터베이스 준비 대기 중 (15초)...
timeout /t 15 /nobreak > nul
echo      데이터베이스 준비 완료
echo.

:: 2. HR Talent Matching 백엔드 시작 (포트 8000)
echo [3/5] HR Talent Matching API 시작 중 (포트 8000)...
start /b "" cmd /c "cd /d %PROJECT_ROOT% && python main.py > .pids\hr_api.log 2>&1 & echo !errorlevel!"
timeout /t 3 /nobreak > nul
:: 포트 8000 확인
netstat -ano | findstr ":8000.*LISTENING" > nul
if %errorlevel% equ 0 (
    echo      HR Talent Matching API 시작됨 [포트 8000]
) else (
    echo      [경고] HR Talent Matching API 시작 대기 중...
)
echo.

:: 3. GraphTalk 백엔드 시작 (포트 8001)
echo [4/5] GraphTalk API 시작 중 (포트 8001)...
start /b "" cmd /c "cd /d %PROJECT_ROOT%graphtalk-app\backend && python main.py > ..\..\..pids\graphtalk_api.log 2>&1"
timeout /t 3 /nobreak > nul
:: 포트 8001 확인
netstat -ano | findstr ":8001.*LISTENING" > nul
if %errorlevel% equ 0 (
    echo      GraphTalk API 시작됨 [포트 8001]
) else (
    echo      [경고] GraphTalk API 시작 대기 중...
)
echo.

:: 4. GraphTalk 프론트엔드 시작 (포트 3000)
echo [5/5] GraphTalk 프론트엔드 시작 중 (포트 3000)...
start /b "" cmd /c "cd /d %PROJECT_ROOT%graphtalk-app\frontend && npm run dev > ..\..\..pids\frontend.log 2>&1"
timeout /t 8 /nobreak > nul
:: 포트 3000 또는 3001, 3002 확인 (포트 충돌 시 다른 포트 사용)
set FRONTEND_PORT=
for %%p in (3000 3001 3002) do (
    netstat -ano | findstr ":%%p.*LISTENING" > nul
    if !errorlevel! equ 0 (
        set FRONTEND_PORT=%%p
        goto :found_port
    )
)
:found_port
if defined FRONTEND_PORT (
    echo      GraphTalk 프론트엔드 시작됨 [포트 %FRONTEND_PORT%]
) else (
    echo      [경고] GraphTalk 프론트엔드 시작 대기 중...
    set FRONTEND_PORT=3000
)
echo.

echo ============================================
echo   모든 서비스 시작 완료!
echo ============================================
echo.
echo   접속 URL:
echo   - Neo4j Browser:    http://localhost:7474
echo   - HR Talent API:    http://localhost:8000/docs
echo   - GraphTalk API:    http://localhost:8001/docs
echo   - GraphTalk UI:     http://localhost:%FRONTEND_PORT%
echo.
echo   종료하려면 stop_all.bat 실행
echo ============================================
echo.

:: 브라우저에서 GraphTalk 열기
choice /c YN /m "GraphTalk을 브라우저에서 열까요?"
if %errorlevel% equ 1 (
    start http://localhost:%FRONTEND_PORT%
)

endlocal
pause
