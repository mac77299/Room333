@echo off
chcp 65001 > nul
echo ===================================================
2026-07-14 👁️ ROOM 333: ANTIGRAVITY HORROR ESCAPE
===================================================
echo.
echo [1/3] 파이썬(Python) 설치 여부를 확인하는 중...
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [오류] 컴퓨터에 파이썬이 설치되어 있지 않습니다.
    echo https://www.python.org/ 에서 파이썬을 설치한 후 다시 실행해주세요.
    echo (설치 시 'Add Python to PATH' 옵션을 반드시 체크해주세요.)
    echo.
    pause
    exit /b
)

echo [2/3] 필요한 라이브러리(pygame)를 확인 및 설치하는 중...
python -c "import pygame" >nul 2>nul
if %errorlevel% neq 0 (
    echo pygame 라이브러리가 설치되어 있지 않아 설치를 진행합니다...
    pip install pygame
    if %errorlevel% neq 0 (
        echo [오류] 라이브러리 설치에 실패했습니다. 인터넷 연결을 확인해주세요.
        pause
        exit /b
    )
) else (
    echo pygame 라이브러리가 이미 설치되어 있습니다.
)

echo [3/3] 게임을 시작합니다...
echo.
python room333.py
if %errorlevel% neq 0 (
    echo.
    echo [안내] 게임이 비정상 종료되었습니다. 위 에러 메시지를 확인해주세요.
    pause
)
