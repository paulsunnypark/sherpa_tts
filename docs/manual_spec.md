SoluTech Fast TTS - 사용자 매뉴얼 및 기능 명세서

1. 개요

SoluTech Fast TTS는 Sherpa-ONNX 엔진을 기반으로 한 초경량, 고성능 한국어 음성 합성(TTS) 시스템입니다. CPU 환경에서도 실시간 처리가 가능하며, 구축형(On-premise) 환경에 최적화되어 있습니다.

2. 사용자 매뉴얼

2.1 실행 방법

실행: sherpa_server.exe (컴파일 후) 또는 python sherpa_server.py를 실행합니다.

접속: 웹 브라우저를 열고 http://localhost:8000 (또는 서버 IP)에 접속합니다.

2.2 튜닝 콘솔 사용법

텍스트 입력: 변환하고 싶은 한국어 문장을 입력합니다.

기본 문구: "음성생성을 원하시는 문장을 입력해 주세요."

주의: 영문이 포함된 문장은 음성 합성이 불가능하거나 오류가 발생할 수 있습니다. 한글로 입력해주세요. (예: "Hello" -> "헬로")

프리셋 선택:

차분함 (0.8): 속도를 늦춰 안정적인 안내방송 톤을 만듭니다.

기본 속도 (1.0 추천): 가장 자연스럽고 듣기 좋은 표준 속도입니다.

빠른 안내 (1.2): 긴급 안내 등에 적합한 빠른 속도입니다.

생성 및 재생: 버튼을 누르면 즉시 음성이 생성되어 재생됩니다.

3. 기능 명세서 (Technical Specifications)

3.1 기술 스택

Core Engine: Sherpa-ONNX (C++ Backend)

AI Model: VITS Architecture (Mimic3 KSS Dataset)

Server: FastAPI (Python)

3.2 음질 개선 로직 (v2.1.0)

Pause Handling: 문장 부호(., ,, ?, !) 뒤에 강제로 휴지기(Pause)를 삽입하여, 문장 간의 호흡을 자연스럽게 처리합니다.

Text Preprocessing: 입력 텍스트의 특수문자를 처리하여 발음 오류를 방지합니다.

3.3 API 연동 (Headless)

Endpoint: POST /generate

Request: { "text": "안녕하세요", "speed": 1.0 }

Response: audio/wav binary

4. 라이선스 고지

엔진 (Engine): Sherpa-ONNX는 Apache-2.0 라이선스를 따르며 상업적 이용이 가능합니다.

모델 (Model): VITS-Mimic3-Ko-KSS (CC-BY-NC-SA 또는 해당 원작자 라이선스 확인 필요)