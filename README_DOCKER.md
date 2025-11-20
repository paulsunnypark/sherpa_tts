# SoluTech Fast TTS - Docker 배포 가이드

## Docker 이미지 빌드

프로젝트 루트 디렉토리에서 다음 명령어를 실행합니다:

```bash
docker build -t solu_tts .
```

## Docker 컨테이너 실행

### 방법 1: docker run 사용

```bash
docker run -d \
  --name solu_tts \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models:ro \
  -v $(pwd)/config.json:/app/config.json:rw \
  -v $(pwd)/user_dict.json:/app/user_dict.json:rw \
  solu_tts
```

### 방법 2: docker-compose 사용

```bash
docker-compose up -d
```

## 포함된 파일

Docker 이미지에는 다음 파일들이 포함됩니다:

- `solu_tts.exe` (Windows 실행 파일, 참고용)
- `solu_tts.spec` (PyInstaller 스펙 파일)
- `user_dict.json` (사용자 사전)
- `config.json` (서버 설정)
- `sherpa_server.py` (Python 소스 코드, 실제 실행에 사용)
- `./models/` (전체 모델 디렉토리)

## 주의사항

- `.exe` 파일은 Windows 전용이므로 Linux 컨테이너에서는 실행되지 않습니다.
- 컨테이너 내부에서는 Python 소스 코드(`sherpa_server.py`)를 사용하여 서버가 실행됩니다.
- 모델 파일은 읽기 전용 볼륨으로 마운트되어 있으며, 필요시 업데이트할 수 있습니다.
- `config.json`과 `user_dict.json`은 쓰기 가능한 볼륨으로 마운트되어 런타임에 수정 가능합니다.

## 접속

컨테이너 실행 후 다음 주소로 접속할 수 있습니다:

- 웹 인터페이스: http://localhost:8000
- API 엔드포인트: http://localhost:8000/generate

## 로그 확인

```bash
docker logs solu_tts
```

## 컨테이너 중지 및 제거

```bash
docker stop solu_tts
docker rm solu_tts
```

또는 docker-compose 사용 시:

```bash
docker-compose down
```

