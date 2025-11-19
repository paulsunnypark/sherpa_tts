SoluTech Fast TTS - 설치 및 배포 가이드 (Windows & Linux)

1. 개요

본 문서는 SoluTech Fast TTS 시스템을 Window 및 Linux 환경에 설치하고 배포하는 방법을 단계별로 안내합니다. 이 시스템은 Sherpa-ONNX 엔진을 기반으로 하며, 별도의 복잡한 설정 없이 단일 실행 파일과 모델 폴더만으로 구동됩니다.

2. 사전 준비 사항 (Prerequisites)

배포 전에 다음 항목들이 준비되어 있는지 확인하십시오.

실행 파일: SoluTech_TTS_Server.exe (Windows) 또는 SoluTech_TTS_Server (Linux, 확장자 없음)

Nuitka로 컴파일된 파일입니다.

설정 파일: config.json

모델 데이터: models 폴더 전체

내부 구조: models/vits-mimic3-ko_KO-kss_low/ (안에 onnx, tokens.txt, espeak-ng-data 포함)

3. Windows 환경 설치 및 배포

3.1 폴더 구성

원하는 위치(예: C:\SoluTech_TTS)에 폴더를 만들고 준비된 파일들을 복사합니다.

C:\SoluTech_TTS\
├── SoluTech_TTS_Server.exe
├── config.json
└── models\
    └── vits-mimic3-ko_KO-kss_low\
        ├── ko_KO-kss_low.onnx
        ├── tokens.txt
        └── espeak-ng-data\ ...


3.2 실행 방법

탐색기 실행: 해당 폴더로 이동하여 SoluTech_TTS_Server.exe를 더블 클릭합니다.

콘솔 확인: 검은색 창이 뜨고 [System] 엔진 준비 완료 메시지가 나오면 성공입니다.

접속: 브라우저에서 http://localhost:8000으로 접속합니다.

3.3 서비스 등록 (백그라운드 실행)

서버 재부팅 시 자동 실행되도록 하려면 NSSM (Non-Sucking Service Manager)을 사용하는 것이 가장 편리합니다.

NSSM 다운로드: nssm.cc에서 다운로드 후 압축 해제.

서비스 설치 명령어 (관리자 권한 CMD):

nssm install SoluTechTTS "C:\SoluTech_TTS\SoluTech_TTS_Server.exe"
nssm set SoluTechTTS AppDirectory "C:\SoluTech_TTS"
nssm set SoluTechTTS Description "SoluTech Fast TTS Server Service"
nssm start SoluTechTTS


관리: services.msc에서 'SoluTech Fast TTS Server Service'를 찾아 관리할 수 있습니다.

4. Linux 환경 설치 및 배포

4.1 폴더 구성

서버(예: /opt/solutech_tts)에 디렉토리를 생성하고 파일을 업로드합니다.

sudo mkdir -p /opt/solutech_tts
# 파일 복사 후 권한 설정
sudo chmod +x /opt/solutech_tts/SoluTech_TTS_Server


구조는 Windows와 동일하게 models 폴더가 실행 파일 옆에 있어야 합니다.

4.2 실행 방법 (테스트)

cd /opt/solutech_tts
./SoluTech_TTS_Server


4.3 Systemd 서비스 등록 (권장)

서버 부팅 시 자동 실행 및 백그라운드 관리를 위해 Systemd 서비스를 생성합니다.

서비스 파일 생성:

sudo nano /etc/systemd/system/tts.service


내용 입력:

[Unit]
Description=SoluTech Fast TTS Server
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/solutech_tts
ExecStart=/opt/solutech_tts/fast_tts
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target


서비스 시작 및 등록:

sudo systemctl daemon-reload
sudo systemctl enable tts
sudo systemctl start tts


상태 확인:

sudo systemctl status tts


5. 방화벽 설정 (공통)

외부에서 접속하려면 사용하는 포트(기본 8000)를 개방해야 합니다.

Windows: 제어판 > 방화벽 > 고급 설정 > 인바운드 규칙 > 새 규칙 > 포트 > TCP 8000 허용.

Linux (UFW): sudo ufw allow 8000/tcp

Linux (Firewalld):

sudo firewall-cmd --permanent --add-port=8000/tcp
sudo firewall-cmd --reload


6. 문제 해결 (Troubleshooting)

Q: 실행 시 'DLL not found' 또는 라이브러리 오류가 발생합니다.

A: Nuitka 컴파일 시 --include-package-data=sherpa_onnx 옵션이 누락되었을 수 있습니다. 재컴파일 하거나, Python 환경에서 pip install -r requirements.txt 후 스크립트로 실행하세요.

Q: 'Model file not found' 오류가 뜹니다.

A: config.json의 model_dir 경로가 실제 폴더 위치와 일치하는지 확인하세요. 상대 경로(./models/...)는 실행 파일 위치 기준입니다.

Q: 외부에서 접속이 안 됩니다.

A: config.json에서 "host": "0.0.0.0"으로 설정되어 있는지, 그리고 서버 방화벽에서 8000 포트가 열려있는지 확인하세요