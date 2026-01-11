@echo off
chcp 65001 > nul
echo ============================================
echo   HR Talent Matching + GraphTalk 시작
echo ============================================
echo.

:: 프로젝트 루트 디렉토리
set PROJECT_ROOT=%~dp0
cd /d %PROJECT_ROOT%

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
start "HR-Talent-API" cmd /k "cd /d %PROJECT_ROOT% && python main.py"
timeout /t 3 /nobreak > nul
echo      HR Talent Matching API 시작됨
echo.

:: 3. GraphTalk 백엔드 시작 (포트 8001)
echo [4/5] GraphTalk API 시작 중 (포트 8001)...
start "GraphTalk-API" cmd /k "cd /d %PROJECT_ROOT%graphtalk-app\backend && python main.py"
timeout /t 3 /nobreak > nul
echo      GraphTalk API 시작됨
echo.

:: 4. GraphTalk 프론트엔드 시작 (포트 3000)
echo [5/5] GraphTalk 프론트엔드 시작 중 (포트 3000)...
start "GraphTalk-Frontend" cmd /k "cd /d %PROJECT_ROOT%graphtalk-app\frontend && npm run dev"
timeout /t 5 /nobreak > nul
echo      GraphTalk 프론트엔드 시작됨
echo.

echo ============================================
echo   모든 서비스 시작 완료!
echo ============================================
echo.
echo   접속 URL:
echo   - Neo4j Browser:    http://localhost:7474
echo   - HR Talent API:    http://localhost:8000/docs
echo   - GraphTalk API:    http://localhost:8001/docs
echo   - GraphTalk UI:     http://localhost:3000
echo.
echo   종료하려면 각 창을 닫거나 stop_all.bat 실행
echo ============================================
echo.

:: 브라우저에서 GraphTalk 열기
choice /c YN /m "GraphTalk을 브라우저에서 열까요?"
if %errorlevel% equ 1 (
    start http://localhost:3000
)

pause
