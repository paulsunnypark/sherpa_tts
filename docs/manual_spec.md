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

3.3 API 연동 가이드 (Developer Guide)

타 시스템(Java, Python, Node.js 등)에서 이 TTS 서버를 호출하여 음성을 생성하는 방법입니다. 모든 요청은 서버의 전처리 엔진(숫자/영어 변환)을 자동으로 통과합니다.

A. 기본 정보

Endpoint: POST /generate

Content-Type: application/json

Response Type: audio/wav (Binary Stream)

B. 요청 파라미터 (JSON Body)
| 필드명 | 타입 | 필수 | 설명 | 예시 |
| :--- | :--- | :--- | :--- | :--- |
| text | String | Y | 변환할 텍스트 (영어/숫자 혼용 가능) | "API 테스트 123" |
| speed | Float | N | 발화 속도 (기본값 1.0) | 1.2 (빠름), 0.8 (느림) |

C. 호출 예제 (Python)

import requests

url = "http://localhost:8000/generate"
payload = {
    "text": "안녕하세요. Solutech API 연동 테스트입니다. 가격은 5,000원입니다.",
    "speed": 1.0
}

# 요청 전송 (stream=True 권장)
response = requests.post(url, json=payload, stream=True)

if response.status_code == 200:
    with open("output.wav", "wb") as f:
        for chunk in response.iter_content(chunk_size=1024):
            f.write(chunk)
    print("생성 완료: output.wav")
else:
    print(f"에러 발생: {response.text}")


D. 호출 예제 (cURL)

curl -X POST "http://localhost:8000/generate" \
     -H "Content-Type: application/json" \
     -d '{"text": "시스템 경고! CPU 사용률이 90%입니다.", "speed": 1.2}' \
     --output warning.wav


[신규] 사전 관리 API:

GET /dict: 전체 사전 조회

POST /dict: 단어 추가 ({"key": "Word", "value": "Pronunciation"})

DELETE /dict/{key}: 단어 삭제

라이선스 고지

엔진 (Engine): Sherpa-ONNX는 Apache-2.0 라이선스를 따르며 상업적 이용이 가능합니다.

모델 (Model): VITS-Mimic3-Ko-KSS (CC-BY-NC-SA 또는 해당 원작자 라이선스 확인 필요)