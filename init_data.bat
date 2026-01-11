@echo off
chcp 65001 > nul
echo ============================================
echo   샘플 데이터 초기화
echo ============================================
echo.

set PROJECT_ROOT=%~dp0
cd /d %PROJECT_ROOT%

echo Docker 컨테이너가 실행 중인지 확인합니다...
docker-compose ps | findstr "Up" > nul
if %errorlevel% neq 0 (
    echo [오류] Docker 컨테이너가 실행 중이 아닙니다.
    echo        먼저 start_all.bat을 실행하세요.
    pause
    exit /b 1
)

echo.
echo 데이터 초기화를 시작합니다...
python scripts/init_data.py

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo   데이터 초기화 완료!
    echo ============================================
) else (
    echo.
    echo [오류] 데이터 초기화 실패
)

pause
