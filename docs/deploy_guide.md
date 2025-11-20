SoluTech Fast TTS - 설치 및 배포 가이드 (Windows & Linux)

개요

본 문서는 SoluTech Fast TTS 시스템을 Window 및 Linux 환경에 설치하고 배포하는 방법을 안내합니다.
v1.0 기준, 컴파일 도구로 호환성이 높은 PyInstaller를 사용하는 것을 권장합니다.

사전 준비 사항 (Prerequisites)

배포 전에 다음 항목들이 준비되어 있는지 확인하십시오.

실행 파일: solu_tts.exe (Windows) 또는 solu_tts (Linux)

설정 파일: config.json

데이터 파일: user_dict.json (사용자 사전 데이터)

모델 데이터: models 폴더 전체 (실행 파일과 같은 위치에 있어야 함)

<!-- end list -->

Windows 환경 설치 및 배포

3.1 실행 파일 빌드 (PyInstaller 사용)

Python 환경이 설치된 개발 PC에서 다음 명령어로 실행 파일을 생성합니다.

패키지 설치:

pip install pyinstaller


빌드 실행:
sherpa-onnx 라이브러리의 모든 리소스를 포함하고 파일명을 solu_tts.exe로 지정하기 위해 아래 명령어를 사용합니다.

pyinstaller --noconfirm --onefile --console --name "solu_tts" --collect-all "sherpa_onnx" sherpa_server.py


빌드가 완료되면 dist 폴더 안에 solu_tts.exe가 생성됩니다.

3.2 폴더 구성 및 배포

원하는 위치(예: C:\SoluTech_TTS)에 폴더를 만들고, 실행 파일과 데이터 파일들을 함께 배치합니다.

[필수 폴더 구조]

C:\SoluTech_TTS\
├── solu_tts.exe             <-- 빌드된 실행 파일
├── config.json              <-- 포트 및 모델 경로 설정
├── user_dict.json           <-- 사용자 사전 (없으면 자동 생성됨)
└── models\                  <-- AI 모델 폴더 (exe 내부에 포함하지 않음)
    └── vits-mimic3-ko_KO-kss_low\ ...


주의: 모델 파일(models/)과 설정 파일(config.json, user_dict.json)은 사용자가 수정하거나 교체해야 하므로 EXE 파일 안에 포함시키지 않고 외부에 둡니다.

3.3 서비스 등록 (선택 사항)

서버 재부팅 시 자동 실행되도록 하려면 NSSM을 사용합니다.

nssm install SoluTechTTS "C:\SoluTech_TTS\solu_tts.exe"
nssm set SoluTechTTS AppDirectory "C:\SoluTech_TTS"
nssm start SoluTechTTS


Linux 환경 설치 및 배포

4.1 빌드 및 실행 권한

Linux 환경에서도 PyInstaller를 사용하여 바이너리를 생성할 수 있습니다.

# 빌드 (리눅스용 실행파일 생성)
pyinstaller --noconfirm --onefile --console --name "solu_tts" --collect-all "sherpa_onnx" sherpa_server.py

# 배포 폴더 생성 및 파일 이동
sudo mkdir -p /opt/solutech_tts
sudo mv dist/solu_tts /opt/solutech_tts/
sudo cp config.json /opt/solutech_tts/
sudo cp -r models /opt/solutech_tts/

# 권한 설정 (중요: user_dict.json 쓰기 권한 필요)
sudo chmod +x /opt/solutech_tts/solu_tts
sudo chown -R $USER:$USER /opt/solutech_tts


4.2 Systemd 서비스 등록

/etc/systemd/system/tts.service 파일을 생성하여 관리하는 것을 권장합니다.

[Unit]
Description=SoluTech Fast TTS Server
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/solutech_tts
ExecStart=/opt/solutech_tts/solu_tts
Restart=always

[Install]
WantedBy=multi-user.target


트러블슈팅

Q: 실행 시 'VCRUNTIME140.dll' 오류가 발생합니다. (Windows)
A: 배포 대상 PC에 'Microsoft Visual C++ Redistributable' 패키지가 설치되어 있어야 합니다.

Q: 실행 직후 창이 바로 꺼집니다.
A: config.json이나 models 폴더가 실행 파일과 같은 위치에 있는지 확인하세요. CMD 창을 열어서 실행 파일을 직접 실행하면 정확한 에러 메시지를 볼 수 있습니다.

Q: 백신 프로그램이 바이러스로 오진합니다.
A: PyInstaller로 만든 EXE는 서명이 없으면 가끔 오진될 수 있습니다. 백신 예외 처리를 하거나, models 폴더 제외하고 코드만 빌드했는지 확인하세요.

Docker 환경 설치 및 배포

5.1 Docker 이미지 빌드

프로젝트 루트 디렉토리에서 다음 명령어를 실행합니다:

docker build -t solu_tts .

빌드가 완료되면 `solu_tts:latest` 이미지가 생성됩니다.

5.2 Docker 컨테이너 실행

방법 1: docker run 사용

docker run -d \
  --name solu_tts \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models:ro \
  -v $(pwd)/config.json:/app/config.json:rw \
  -v $(pwd)/user_dict.json:/app/user_dict.json:rw \
  solu_tts

방법 2: docker-compose 사용

docker-compose up -d

5.3 Docker 이미지 구성

Docker 이미지에는 다음 파일들이 포함됩니다:

- `solu_tts.exe` (Windows 실행 파일, 참고용)
- `solu_tts.spec` (PyInstaller 스펙 파일)
- `user_dict.json` (사용자 사전)
- `config.json` (서버 설정)
- `sherpa_server.py` (Python 소스 코드, 실제 실행에 사용)
- `./models/` (전체 모델 디렉토리)

주의사항:

- `.exe` 파일은 Windows 전용이므로 Linux 컨테이너에서는 실행되지 않습니다.
- 컨테이너 내부에서는 Python 소스 코드(`sherpa_server.py`)를 사용하여 서버가 실행됩니다.
- 모델 파일은 읽기 전용 볼륨으로 마운트되어 있으며, 필요시 업데이트할 수 있습니다.
- `config.json`과 `user_dict.json`은 쓰기 가능한 볼륨으로 마운트되어 런타임에 수정 가능합니다.

5.4 접속 및 확인

컨테이너 실행 후 다음 주소로 접속할 수 있습니다:

- 웹 인터페이스: http://localhost:8000
- API 엔드포인트: http://localhost:8000/generate

로그 확인:

docker logs solu_tts

컨테이너 중지 및 제거:

docker stop solu_tts
docker rm solu_tts

또는 docker-compose 사용 시:

docker-compose down

5.5 Docker 트러블슈팅

Q: 컨테이너가 실행되지 않습니다.
A: `docker logs solu_tts` 명령어로 로그를 확인하세요. 모델 파일 경로나 설정 파일 문제일 수 있습니다.

Q: 포트 8000에 접속할 수 없습니다.
A: `docker ps` 명령어로 포트 매핑이 제대로 되었는지 확인하세요. `0.0.0.0:8000->8000/tcp` 형태로 표시되어야 합니다.

Q: 모델 파일을 업데이트하고 싶습니다.
A: 호스트의 `models/` 디렉토리를 수정한 후 컨테이너를 재시작하세요. 볼륨 마운트를 사용하면 자동으로 반영됩니다.