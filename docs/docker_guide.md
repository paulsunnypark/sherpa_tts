# SoluTech Fast TTS - Docker 배포 가이드

## 개요

본 문서는 SoluTech Fast TTS 시스템을 Docker를 사용하여 배포하는 방법을 상세히 안내합니다.

## 사전 준비 사항

- Docker Desktop 또는 Docker Engine 설치
- 프로젝트 루트 디렉토리에 다음 파일들이 있어야 함:
  - `Dockerfile`
  - `docker-compose.yml` (선택사항)
  - `sherpa_server.py`
  - `config.json`
  - `user_dict.json`
  - `requirements.txt`
  - `models/` 디렉토리 (전체)

## Docker 이미지 빌드

### 기본 빌드

```bash
docker build -t solu_tts .
```

### 빌드 옵션

- `-t solu_tts`: 이미지 이름을 `solu_tts`로 지정
- `.`: 현재 디렉토리를 빌드 컨텍스트로 사용

### 빌드 시간

- 초기 빌드: 약 2-3분 (의존성 다운로드 포함)
- 재빌드: 약 1-2분 (캐시 활용 시)

### 이미지 크기

- 기본 이미지 크기: 약 1.05GB
- Python 3.11-slim 기반
- 모델 파일 포함

## Docker 컨테이너 실행

### 방법 1: docker run 사용

#### 기본 실행

```bash
docker run -d --name solu_tts -p 8000:8000 solu_tts
```

#### 볼륨 마운트 포함 실행

```bash
docker run -d \
  --name solu_tts \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models:ro \
  -v $(pwd)/config.json:/app/config.json:rw \
  -v $(pwd)/user_dict.json:/app/user_dict.json:rw \
  solu_tts
```

**볼륨 마운트 설명:**
- `./models:/app/models:ro`: 모델 디렉토리를 읽기 전용으로 마운트
- `./config.json:/app/config.json:rw`: 설정 파일을 읽기/쓰기로 마운트
- `./user_dict.json:/app/user_dict.json:rw`: 사용자 사전을 읽기/쓰기로 마운트

### 방법 2: docker-compose 사용

#### docker-compose.yml 파일 사용

```bash
docker-compose up -d
```

#### 백그라운드 실행 중지

```bash
docker-compose down
```

## 컨테이너 관리

### 컨테이너 상태 확인

```bash
docker ps
```

### 컨테이너 로그 확인

```bash
docker logs solu_tts
```

### 실시간 로그 확인

```bash
docker logs -f solu_tts
```

### 컨테이너 중지

```bash
docker stop solu_tts
```

### 컨테이너 시작

```bash
docker start solu_tts
```

### 컨테이너 재시작

```bash
docker restart solu_tts
```

### 컨테이너 제거

```bash
docker rm solu_tts
```

### 컨테이너 중지 및 제거 (한 번에)

```bash
docker stop solu_tts && docker rm solu_tts
```

## 접속 및 테스트

### 웹 인터페이스 접속

브라우저에서 다음 주소로 접속:

```
http://localhost:8000
```

### API 테스트

#### cURL 사용

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"text": "안녕하세요, 테스트입니다."}' \
  --output output.wav
```

#### Python 사용

```python
import requests

url = "http://localhost:8000/generate"
data = {"text": "안녕하세요, 테스트입니다."}

response = requests.post(url, json=data)
with open("output.wav", "wb") as f:
    f.write(response.content)
```

## Docker 이미지 구성

### 포함된 파일

- `solu_tts.exe`: Windows 실행 파일 (참고용, Linux에서는 실행 불가)
- `solu_tts.spec`: PyInstaller 스펙 파일
- `user_dict.json`: 사용자 정의 발음 사전
- `config.json`: 서버 설정 파일
- `sherpa_server.py`: Python 소스 코드 (실제 실행에 사용)
- `./models/`: 전체 모델 디렉토리

### 실행 방식

- Linux 컨테이너에서는 `.exe` 파일을 실행할 수 없으므로 Python 소스 코드(`sherpa_server.py`)를 직접 실행합니다.
- `.exe` 파일은 참고용으로만 포함됩니다.

## 환경 변수

### PYTHONUNBUFFERED

- 기본값: `1`
- 목적: Python 출력 버퍼링 비활성화 (로그 실시간 확인)

## 포트 설정

### 기본 포트

- 컨테이너 내부: `8000`
- 호스트 매핑: `8000:8000`

### 포트 변경

호스트 포트를 변경하려면:

```bash
docker run -d --name solu_tts -p 8080:8000 solu_tts
```

이 경우 `http://localhost:8080`으로 접속해야 합니다.

## 볼륨 마운트 전략

### 읽기 전용 볼륨 (Read-Only)

모델 파일과 같이 변경이 없는 파일:

```bash
-v $(pwd)/models:/app/models:ro
```

### 읽기/쓰기 볼륨 (Read-Write)

런타임에 수정 가능한 파일:

```bash
-v $(pwd)/config.json:/app/config.json:rw
-v $(pwd)/user_dict.json:/app/user_dict.json:rw
```

## 트러블슈팅

### 문제 1: 컨테이너가 즉시 종료됨

**원인**: 모델 파일 경로 오류 또는 설정 파일 문제

**해결 방법**:
```bash
docker logs solu_tts
```
로그를 확인하여 정확한 오류 메시지를 확인하세요.

### 문제 2: 포트에 접속할 수 없음

**원인**: 포트 매핑 누락

**해결 방법**:
```bash
docker ps
```
포트 매핑이 `0.0.0.0:8000->8000/tcp` 형태로 표시되는지 확인하세요.

### 문제 3: 모델 파일을 찾을 수 없음

**원인**: 모델 디렉토리 경로 오류

**해결 방법**:
- `config.json`에서 `model_dir` 경로 확인
- 컨테이너 내부 경로는 `/app/models`를 사용해야 함

### 문제 4: user_dict.json 쓰기 권한 오류

**원인**: 볼륨 마운트 권한 문제

**해결 방법**:
- 볼륨 마운트 시 `:rw` 옵션 사용
- 호스트 파일 권한 확인

## 프로덕션 배포 고려사항

### 1. 이미지 최적화

- 멀티 스테이지 빌드 사용
- 불필요한 파일 제거
- 레이어 캐싱 최적화

### 2. 보안

- 최소 권한 원칙 적용
- 비루트 사용자로 실행
- 시크릿 관리 (환경 변수 또는 Docker Secrets)

### 3. 모니터링

- 로그 수집 (ELK, Fluentd 등)
- 헬스체크 설정
- 메트릭 수집 (Prometheus 등)

### 4. 고가용성

- Docker Swarm 또는 Kubernetes 사용
- 로드 밸런서 구성
- 자동 재시작 설정

## 참고 자료

- [Docker 공식 문서](https://docs.docker.com/)
- [Docker Compose 공식 문서](https://docs.docker.com/compose/)
- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [Sherpa-ONNX 공식 문서](https://github.com/k2-fsa/sherpa-onnx)

## 추가 리소스

- `README_DOCKER.md`: 간단한 Docker 사용 가이드
- `docs/deploy_guide.md`: 전체 배포 가이드 (Windows, Linux, Docker 포함)
- `docs/manual_spec.md`: 사용자 매뉴얼 및 기능 명세서

