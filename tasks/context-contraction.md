# Context Contraction - SoluTech Fast TTS Project

## 프로젝트 개요
- **프로젝트명**: SoluTech Fast TTS (Sherpa-ONNX 기반 한국어 TTS 서버)
- **버전**: v1.0 (Official Release)
- **GitHub 저장소**: https://github.com/paulsunnypark/solu_tts.git
- **엔진**: Sherpa-ONNX (C++ Backend)
- **모델**: VITS-Mimic3-Ko-KSS

---

## 작업 이력 (Changelog)

### [2025-01-XX] Docker 컨테이너화 완료

#### 작업 내용
1. **Docker 이미지 생성**
   - 이미지명: `solu_tts:latest`
   - Base Image: Python 3.11-slim
   - 이미지 크기: 약 1.05GB
   - 빌드 시간: 약 2분 15초

2. **생성된 파일**
   - `Dockerfile`: Docker 이미지 빌드 설정
   - `docker-compose.yml`: Docker Compose 설정 파일
   - `.dockerignore`: 빌드 시 제외할 파일 목록
   - `README_DOCKER.md`: Docker 사용 가이드 문서

3. **이미지 구성 요소**
   - `solu_tts.exe` (Solu_TTS.exe에서 복사, Windows 전용, 참고용)
   - `solu_tts.spec` (Solu_TTS.spec에서 복사)
   - `user_dict.json` (사용자 정의 발음 사전)
   - `config.json` (서버 설정 파일)
   - `sherpa_server.py` (Python 소스 코드, 실제 실행에 사용)
   - `./models/` 전체 디렉토리 (TTS 모델 파일)

4. **Docker 컨테이너 실행**
   - 컨테이너명: `solu_tts`
   - 포트 매핑: `8000:8000`
   - 실행 상태: 정상 동작 확인
   - 접속 URL: http://localhost:8000

5. **해결된 이슈**
   - 초기 컨테이너 실행 시 포트 매핑 누락 문제 해결
   - 포트 매핑을 포함한 올바른 실행 명령어 적용

#### 기술 스택
- **Docker**: 컨테이너화
- **Python**: 3.11-slim
- **FastAPI**: 웹 서버 프레임워크
- **Sherpa-ONNX**: TTS 엔진

#### 배포 환경
- **개발 환경**: Windows 10/11
- **컨테이너 환경**: Linux (Python 3.11-slim)
- **실행 방식**: Python 소스 코드 직접 실행 (`.exe`는 Windows 전용이므로 포함만 함)

---

### [2025-01-XX] GitHub 저장소 이름 변경

#### 작업 내용
- 저장소 이름 변경: `sherpa_tts.git` → `solu_tts.git`
- 로컬 git remote URL 업데이트 완료
- 새로운 저장소 URL: https://github.com/paulsunnypark/solu_tts.git

---

### [2025-01-XX] 사용자 사전 및 서버 기능 개선

#### 작업 내용
1. **user_dict.json 추가**
   - 영어 약어, 기술 용어, 특수문자 등을 한국어 발음으로 변환하는 사전
   - 136개 항목 포함 (AI, GPT, TTS, CPU, GPU 등)

2. **sherpa_server.py 개선**
   - API 통합 검증 강화
   - 빈 입력 처리 개선 (크래시 방지)
   - 로깅 기능 향상

3. **문서 업데이트**
   - `docs/deploy_guide.md`: 배포 가이드 업데이트
   - `docs/manual_spec.md`: 사용자 매뉴얼 및 기능 명세서 업데이트

4. **.gitignore 업데이트**
   - 빌드 산출물 제외 규칙 추가
   - `.exe`, `.spec`, `build/`, `dist/` 제외

#### 커밋 정보
- 커밋 해시: `0d56e40`
- 커밋 메시지: "feat: Add user dictionary and update server with enhanced features"
- 변경 통계: 5개 파일, 524줄 추가, 268줄 삭제

---

### [2025-01-XX] 초기 프로젝트 설정

#### 작업 내용
1. **프로젝트 초기화**
   - Git 저장소 초기화
   - 기본 프로젝트 구조 생성

2. **초기 커밋**
   - 커밋 해시: `9012375`
   - 커밋 메시지: "Initial commit: Sherpa TTS server implementation"
   - 포함 파일: 7개 파일 (656줄)

---

## 현재 상태 (Current State)

### 프로젝트 구조
```
sherpa-tts/
├── Dockerfile              # Docker 이미지 빌드 설정
├── docker-compose.yml      # Docker Compose 설정
├── .dockerignore          # Docker 빌드 제외 파일 목록
├── README_DOCKER.md       # Docker 사용 가이드
├── sherpa_server.py       # 메인 서버 코드 (466줄)
├── config.json            # 서버 설정
├── user_dict.json         # 사용자 정의 발음 사전 (136개 항목)
├── requirements.txt       # Python 의존성
├── Solu_TTS.exe           # Windows 실행 파일 (PyInstaller 빌드)
├── Solu_TTS.spec          # PyInstaller 스펙 파일
├── models/                # TTS 모델 디렉토리
│   ├── ko_KO-kss_low.onnx
│   ├── ko_KO-kss_low.onnx.json
│   └── espeak-ng-data/    # 다국어 발음 데이터
├── docs/                  # 문서 디렉토리
│   ├── deploy_guide.md
│   ├── manual_spec.md
│   └── things_to_do.md
└── tasks/                 # 작업 관리 디렉토리
    └── context-contraction.md  # 본 문서
```

### Docker 이미지 정보
- **이미지명**: `solu_tts:latest`
- **이미지 ID**: `d19d6d485490`
- **크기**: 1.05GB
- **상태**: 빌드 완료, 실행 중

### 실행 중인 컨테이너
- **컨테이너명**: `solu_tts`
- **상태**: Running
- **포트**: `0.0.0.0:8000->8000/tcp`
- **접속 URL**: http://localhost:8000

### 주요 기능
1. **텍스트 정규화 (Text Normalization)**
   - 영어 약어 → 한국어 발음 변환
   - 숫자 → 한글 숫자 변환
   - 사용자 정의 사전 지원

2. **TTS API**
   - RESTful API 제공
   - 웹 인터페이스 제공
   - 실시간 음성 생성

3. **사용자 사전 관리**
   - 웹 인터페이스를 통한 사전 추가/삭제
   - JSON 파일 기반 영구 저장

---

## 다음 단계 (Next Steps)

### 단기 계획
1. Docker 이미지 최적화 (크기 감소)
2. Docker Hub 또는 Private Registry에 이미지 푸시
3. 프로덕션 환경 배포 가이드 작성

### 중기 계획
1. Linux 환경 네이티브 빌드 및 테스트
2. 음성 품질 개선 (문맥 기반 G2P, 고급 숫자 변환)
3. 보안 빌드 프로세스 정립 (PyArmor + PyInstaller)

### 장기 계획
1. 멀티 스피커 지원
2. 실시간 스트리밍 TTS
3. 클라우드 배포 자동화

---

## 참고 사항

### 기술 스택
- **Backend**: Python 3.11, FastAPI, Uvicorn
- **TTS Engine**: Sherpa-ONNX (C++ Backend)
- **Model**: VITS-Mimic3-Ko-KSS
- **Containerization**: Docker, Docker Compose

### 의존성
- sherpa-onnx>=1.10.0
- fastapi>=0.100.0
- uvicorn>=0.22.0
- numpy>=1.21.0
- pydantic>=2.0.0

### 제외된 디렉토리/파일
- `guide/` (프로젝트 가이드, Git 제외)
- `build/`, `dist/` (빌드 산출물)
- `*.exe`, `*.spec` (빌드 파일)
- `venv/`, `sherpa-venv/` (가상환경)
- `models/` (대용량 모델 파일, Git 제외)

---

## 변경 이력 요약

| 날짜 | 작업 내용 | 커밋 해시 | 상태 |
|------|----------|-----------|------|
| 2025-01-XX | Docker 컨테이너화 완료 | - | 완료 |
| 2025-01-XX | GitHub 저장소 이름 변경 | - | 완료 |
| 2025-01-XX | 사용자 사전 및 서버 개선 | 0d56e40 | 완료 |
| 2025-01-XX | 초기 프로젝트 설정 | 9012375 | 완료 |

---

*본 문서는 프로젝트의 상태 및 변경 로그를 기록하는 SSOT(Single Source of Truth)입니다.*
*변경 사항 발생 시 append 방식으로 업데이트합니다.*

