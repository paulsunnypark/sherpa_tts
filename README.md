🎙️ SoluTech Fast TTS (v1.0)

Sherpa-ONNX 기반의 초경량, 고성능 한국어 음성 합성(TTS) 서버 > High-Performance Korean TTS Server for On-premise Environments

SoluTech Fast TTS는 CPU 환경에서도 실시간 처리가 가능한 고성능 음성 합성 솔루션입니다.

영어, 숫자, 특수문자가 포함된 텍스트를 한국어 문맥에 맞게 자동으로 변환(Normalization)하며, 사용자 정의 사전을 통해 고유명사 발음을 정교하게 제어할 수 있습니다.

✨ 핵심 기능 (Key Features)

🚀 초고속 생성 (Ultra-Fast Inference): Sherpa-ONNX C++ 백엔드를 사용하여 CPU만으로도 실시간(RTF < 1.0) 합성이 가능합니다.

🇰🇷 스마트 텍스트 정규화 (Smart Normalization):

숫자 변환: 금액(원), 전화번호(010-...), 소수점, 일반 숫자를 문맥에 맞게 한국어로 변환합니다.

영어 처리: 문장에 포함된 영어 약어(AI, API 등)를 한국어 발음으로 자동 치환합니다.

자연스러운 호흡: 전화번호 끊어 읽기, 인사말 톤업(!), 문장 부호 처리를 통해 자연스러운 억양을 구현합니다.

📚 사용자 정의 사전 (User Dictionary):

user_dict.json을 통해 특정 단어의 발음을 사용자가 직접 정의하고 영구 저장할 수 있습니다.

웹 UI 및 REST API를 통해 실시간으로 사전 데이터를 추가/삭제할 수 있습니다.

🔒 보안 배포 (Secure Deployment):

PyArmor(난독화)와 PyInstaller를 적용하여 소스 코드 유출 없이 안전한 실행 파일(solu_tts.exe) 형태로 배포됩니다.

🌐 웹 UI & API 지원:

직관적인 대시보드에서 음성 생성 및 사전 관리가 가능합니다.

표준 REST API를 제공하여 타 시스템(Java, Python, Node.js 등)과 쉽게 연동됩니다.

🛠️ 설치 및 실행 (Installation)

본 프로젝트는 소스 코드 실행(Python)과 단일 실행 파일(EXE) 방식을 모두 지원합니다.

1. 실행 파일로 실행 (Windows 배포용)

별도의 Python 설치 없이 바로 실행 가능합니다.

배포된 SoluTech_TTS 폴더를 준비합니다.

config.json과 models 폴더가 실행 파일과 같은 위치에 있는지 확인합니다.

**solu_tts.exe**를 실행합니다.

브라우저에서 http://localhost:8000으로 접속합니다.

2. 소스 코드로 실행 (개발용)

요구 사항: Python 3.10 이상

# 1. 저장소 클론
git clone [https://github.com/your-repo/solutech-tts.git](https://github.com/your-repo/solutech-tts.git)
cd solutech-tts

# 2. 가상환경 생성 및 의존성 설치
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. 서버 실행
python sherpa_server.py


📖 사용 가이드 (Usage)

1. 웹 대시보드 (Web UI)

서버 실행 후 http://localhost:8000에 접속하면 두 가지 탭을 사용할 수 있습니다.

음성 생성 탭: 텍스트를 입력하고 속도를 조절하여 즉시 음성을 들어볼 수 있습니다. '변환 확인' 버튼으로 전처리 결과(G2P)를 미리 볼 수 있습니다.

사전 설정 탭: GPT -> 지피티와 같이 특정 단어의 발음을 등록하거나 삭제할 수 있습니다.

2. API 연동 (For Developers)

외부 시스템에서 TTS를 호출하기 위한 REST API 명세입니다.

Endpoint: POST /generate
Content-Type: application/json

Request Body:

{
    "text": "안녕하세요. SoluTech API 테스트입니다. 가격은 12,500원입니다.",
    "speed": 1.0
}


Response:

audio/wav (Binary Stream)

성공 시 200 OK, 실패 시 4xx/5xx 에러 코드 반환.

Python 호출 예제:

import requests

res = requests.post(
    "http://localhost:8000/generate",
    json={"text": "API 연동 테스트", "speed": 1.0},
    stream=True
)
with open("output.wav", "wb") as f:
    f.write(res.content)


📂 디렉토리 구조 (Structure)

SoluTech_TTS/
├── solu_tts.exe         # 실행 파일 (또는 sherpa_server.py)
├── config.json          # 서버 설정 (포트, 모델 경로 등)
├── user_dict.json       # 사용자 정의 사전 (자동 생성/갱신됨)
├── models/              # AI 모델 및 토큰 데이터 (필수)
│   └── vits-mimic3.../
├── docs/                # 프로젝트 문서
│   ├── manual_spec.md   # 상세 기능 명세서
│   └── deploy_guide.md  # 배포 및 빌드 가이드
└── requirements.txt     # Python 의존성 목록


⚙️ 설정 (Configuration)

config.json 파일을 통해 서버 설정을 변경할 수 있습니다.

{
    "host": "0.0.0.0",          // 접속 허용 IP (0.0.0.0은 전체 허용)
    "port": 8000,               // 서버 포트
    "model_dir": "./models/...", // 모델 경로
    "allow_origins": ["*"]      // CORS 허용 도메인
}


🗺️ 로드맵 (Roadmap)

[x] v1.0: 핵심 TTS 엔진, 텍스트 정규화, 사용자 사전, 보안 빌드 적용

[ ] v1.1: Linux 서비스 데몬(Systemd) 지원 공식화

[ ] v1.2: 동음이의어 처리를 위한 경량 형태소 분석기 도입

[ ] v2.0: Docker 컨테이너 공식 배포

📄 라이선스 (License)

Engine: Sherpa-ONNX (Apache-2.0)

Model: VITS-Mimic3-Ko-KSS (CC-BY-NC-SA)

Source Code: Private / Proprietary (SoluTech)

Contact: dev@solutech.com
