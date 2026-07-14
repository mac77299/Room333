#!/bin/bash
# UTF-8 설정
export LANG=ko_KR.UTF-8

echo "==================================================="
echo "👁️ ROOM 333: ANTIGRAVITY HORROR ESCAPE"
echo "==================================================="
echo ""

# 1. 파이썬 설치 확인
echo "[1/3] 파이썬(Python) 설치 여부를 확인하는 중..."
if ! command -v python3 &> /dev/null
then
    echo "[오류] 컴퓨터에 python3가 설치되어 있지 않습니다."
    echo "https://www.python.org/ 에서 파이썬을 설치한 후 다시 실행해주세요."
    echo ""
    read -p "엔터 키를 누르면 종료됩니다..."
    exit 1
fi

# 2. pygame 설치 확인
echo "[2/3] 필요한 라이브러리(pygame)를 확인 및 설치하는 중..."
if ! python3 -c "import pygame" &> /dev/null
then
    echo "pygame 라이브러리가 설치되어 있지 않아 설치를 진행합니다..."
    pip3 install pygame
    if [ $? -ne 0 ]; then
        echo "[오류] 라이브러리 설치에 실패했습니다. 인터넷 연결 및 권한을 확인해주세요."
        read -p "엔터 키를 누르면 종료됩니다..."
        exit 1
    fi
else
    echo "pygame 라이브러리가 이미 설치되어 있습니다."
fi

# 3. 게임 실행
echo "[3/3] 게임을 시작합니다..."
echo ""
python3 room333.py
if [ $? -ne 0 ]; then
    echo ""
    echo "[안내] 게임이 비정상 종료되었습니다. 위 에러 메시지를 확인해주세요."
    read -p "엔터 키를 누르면 종료됩니다..."
fi
