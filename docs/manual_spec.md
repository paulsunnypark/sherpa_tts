SoluTech Fast TTS - 사용자 매뉴얼 및 기능 명세서

개요

SoluTech Fast TTS는 Sherpa-ONNX 엔진을 기반으로 한 초경량, 고성능 한국어 음성 합성(TTS) 시스템입니다.
**v1.0 (Official Release)**에서는 영어 및 숫자를 포함한 문장을 한국어 발음으로 자동 변환하는 전처리 기능과 이를 관리하는 사용자 정의 사전이 기본 탑재되었습니다.

사용자 매뉴얼

2.1 실행 방법

실행: solu_tts.exe (컴파일 후) 또는 python sherpa_server.py를 실행합니다.
접속: 웹 브라우저를 열고 http://localhost:8000 (또는 서버 IP)에 접속합니다.

2.2 튜닝 콘솔 사용법

[탭 1: 음성 생성]

텍스트 입력: 변환하고 싶은 문장을 입력합니다. 영어 약어(예: AI)나 숫자(예: 123)가 포함되어도 자동으로 처리됩니다.

변환 미리보기: '변환 미리보기' 버튼을 누르면 시스템이 영어와 숫자를 어떻게 한글로 바꾸는지 미리 확인할 수 있습니다. (예: "AI 시대" -> "에이아이 시대")

음성 생성: 버튼을 누르면 즉시 음성이 생성되어 재생됩니다.

[탭 2: 사용자 사전 관리]

기능: 특정 영어 단어나 고유명사를 원하는 한국어 발음으로 등록합니다.

단어 추가:

'단어' 칸에 원문(예: GPT)을 입력합니다.

'발음' 칸에 읽히길 원하는 한글(예: 지피티)을 입력합니다.

'추가' 버튼을 누릅니다. (이미 존재하는 단어일 경우 경고 메시지가 표시됩니다.)

목록 및 삭제: 하단 목록에서 등록된 단어를 확인하고 삭제할 수 있습니다.

기능 명세서 (Technical Specifications)

3.1 기술 스택

Core Engine: Sherpa-ONNX (C++ Backend)

AI Model: VITS Architecture (Mimic3 KSS Dataset)

Server: FastAPI (Python)

Preprocessing: Custom Text Normalizer (Regex & User Dict based)

3.2 음질 개선 로직

User Defined Dictionary: user_dict.json 파일을 통해 사용자가 정의한 단어 매핑을 우선 적용합니다. 대소문자를 구분하지 않으며, 긴 단어가 먼저 매칭됩니다.

Number Normalization: 입력된 숫자를 한국어 발음으로 자동 변환합니다. (예: 10 -> 일영 -> 일공 등 단순 치환)

Pause Handling: 문장 부호 주변에 공백을 재배치하여 자연스러운 호흡을 유도합니다.

3.3 API 연동 (Headless)

모든 API 요청은 자동으로 전처리(사전 치환 -> 숫자 변환) 과정을 거칩니다.

Endpoint: POST /generate
Request: { "text": "GPT-4 모델", "speed": 1.0 }
Internal Process: "GPT-4 모델" -> (사전참조) -> "지피티-4 모델" -> (숫자처리) -> "지피티-사 모델" -> 합성
Response: audio/wav binary

[신규] 사전 관리 API:

GET /dict: 전체 사전 조회

POST /dict: 단어 추가 ({"key": "Word", "value": "Pronunciation"})

DELETE /dict/{key}: 단어 삭제

라이선스 고지

엔진 (Engine): Sherpa-ONNX는 Apache-2.0 라이선스를 따르며 상업적 이용이 가능합니다.

모델 (Model): VITS-Mimic3-Ko-KSS (CC-BY-NC-SA 또는 해당 원작자 라이선스 확인 필요)