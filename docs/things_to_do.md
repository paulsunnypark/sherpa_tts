SoluTech Fast TTS - 향후 개발 과제 및 실행 가이드

본 문서는 SoluTech Fast TTS (v1.0) 시스템의 확장, 품질 개선, 보안 강화 및 배포 효율화를 위한 단계별 실행 계획을 기술합니다.

1. Linux 환경 개발 및 이식 (Porting)

Python 기반의 sherpa_server.py는 크로스 플랫폼을 지원하므로 코드 자체의 수정은 최소화되나, OS 환경 설정과 서비스 등록 절차가 다릅니다.

1.1 개발 절차

환경 준비: Ubuntu 22.04 LTS (권장) 서버 준비.

의존성 설치:

sudo apt-get update && sudo apt-get install -y python3-venv python3-pip libasound2-dev


libasound2-dev: 오디오 출력을 위한 필수 라이브러리.

가상환경 구성:

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


코드 테스트: python3 sherpa_server.py 실행 후 curl 또는 브라우저로 http://localhost:8000 접속 확인.

1.2 서비스 등록 (Systemd)

Windows의 NSSM 대신 Linux의 표준인 Systemd를 사용합니다.

파일 위치: /etc/systemd/system/tts.service

핵심 설정: User, WorkingDirectory, ExecStart 경로를 정확히 지정.

권한 설정: user_dict.json 파일에 대한 쓰기 권한(Write Permission) 부여 필수 (chmod 664).

2. 음성 품질 및 전처리 기능 강화 (Advanced Preprocessing)

Sherpa-ONNX 엔진 자체는 텍스트를 음소로 변환(G2P)하는 기능이 내장되어 있으나, 한국어의 특수성을 반영하기 위해 TextNormalizer 클래스를 고도화해야 합니다.

2.1 문맥 기반 G2P 강화 (동음이의어 처리)

단순 치환을 넘어 문맥을 파악해야 하는 경우입니다.

과제: '사과'(Apple/Apology), '밤'(Night/Chestnut) 등 동음이의어 처리.

방법: 경량 형태소 분석기(예: kiwi, mecab)를 도입하여 품사를 태깅하거나, 문맥 패턴 사전을 구축하여 처리.

예: "사과를 먹다" -> 사과(과일), "사과를 하다" -> 사과(행동)

2.2 고급 숫자 및 단위 변환

날짜/시간: 2025-11-20 -> "이천이십오년 십일월 이십일"

단위: 10kg -> "십 킬로그램", 50m -> "오십 미터"

방법: 정규표현식 패턴을 확장하여 단위별 변환 로직 추가 (re.sub 활용).

2.3 장문 처리 및 호흡 조절 (Sentence Splitting)

과제: 문장이 너무 길면 호흡이 가빠지거나 기계적인 느낌이 강해짐.

방법:

연결 어미(그리고, 그러나, ~해서 등) 뒤에 쉼표(.)나 공백을 삽입하여 강제 휴지기 부여.

문장 길이가 특정 글자 수(예: 50자)를 넘어가면 적절한 위치에서 문장을 분리하여 합성 후 이어 붙이기(Concatenation).

3. 보안 빌드 프로세스 정립 (PyArmor + PyInstaller)

소스 코드 유출 방지를 위해 난독화와 바이너리 패키징을 결합한 자동화 스크립트를 작성합니다.

3.1 빌드 스크립트 작성 (build.bat / build.sh)

매번 명령어를 치는 실수를 방지하기 위해 배치 파일을 생성합니다.

[Windows - build.bat]

@echo off
echo [1/3] Cleaning previous build...
rmdir /s /q dist build
echo [2/3] Obfuscating code with PyArmor...
pyarmor gen -O dist sherpa_server.py
echo [3/3] Building Executable with PyInstaller...
pyinstaller --noconfirm --onefile --console --name "solu_tts" --collect-all "sherpa_onnx" dist/sherpa_server.py
echo [Done] Build complete: dist/solu_tts.exe
pause


[Linux - build.sh]

#!/bin/bash
echo "[1/3] Cleaning..."
rm -rf dist build
echo "[2/3] Obfuscating..."
pyarmor gen -O dist sherpa_server.py
echo "[3/3] Building..."
pyinstaller --noconfirm --onefile --console --name "solu_tts" --collect-all "sherpa_onnx" dist/sherpa_server.py
echo "[Done] Build complete: dist/solu_tts"


4. Docker 컨테이너화 (Containerization)

배포 환경의 일관성을 보장하기 위해 Docker 이미지를 생성합니다.

4.1 Linux 버전 Dockerfile (표준)

가장 널리 쓰이는 배포 방식입니다.

# Base Image: Python 3.10 Slim
FROM python:3.10-slim

# 시스템 의존성 설치
RUN apt-get update && apt-get install -y libasound2 && rm -rf /var/lib/apt/lists/*

# 작업 디렉토리 설정
WORKDIR /app

# 의존성 파일 복사 및 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 소스 코드 및 모델 복사 (보안을 위해 난독화된 코드 사용 권장)
COPY sherpa_server.py .
COPY config.json .
# user_dict.json과 models 폴더는 Volume으로 마운트할 것이므로 여기선 디렉토리만 생성
RUN mkdir models

# 포트 노출
EXPOSE 8000

# 실행 명령
CMD ["python", "sherpa_server.py"]


4.2 Windows 버전 Dockerfile

Windows Server 환경에서 Native Container가 필요한 경우입니다. (일반적으로는 Windows에서도 Linux 컨테이너 사용을 권장)

# Base Image: Python on Windows Server Core
FROM python:3.10-windowsservercore

WORKDIR C:\app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY sherpa_server.py .
COPY config.json .

EXPOSE 8000

CMD ["python", "sherpa_server.py"]


4.3 실행 방법 (Volume Mounting)

데이터의 영속성을 위해 모델과 사전은 호스트의 파일을 참조합니다.

docker run -d -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/user_dict.json:/app/user_dict.json \
  --name solutech-tts \
  solutech-tts:v1.0
