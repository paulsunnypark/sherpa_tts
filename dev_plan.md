pip install fastapi uvicorn piper-tts

#### 2단계: 실행
코드가 있는 폴더에서 아래 명령어를 실행합니다.
```bash
python piper_server.py

#### 3단계: 사용 방법

**A. 일반 사용자 (GUI 사용)**
1.  웹 브라우저(Chrome, Edge 등)를 켭니다.
2.  주소창에 `http://localhost:8000`을 입력합니다.
3.  화면에서 화자를 선택하고 텍스트를 입력한 뒤 버튼을 누르면 **즉시 음성이 생성되어 재생**됩니다.

**B. 개발자 (다른 프로그램에서 연동)**
이 시스템은 **REST API**를 제공하므로, 어떤 프로그래밍 언어에서든 쉽게 호출할 수 있습니다.

* **API 주소:** `http://localhost:8000/generate`
* **Method:** `POST`
* **사용 예시 (Python):**
    ```python
    import requests

    url = "http://localhost:8000/generate"
    data = {"text": "외부 프로그램에서 보낸 텍스트입니다.", "speaker_id": "male"}
    
    # 요청 보내고 오디오 파일 받기
    response = requests.post(url, json=data)
    
    with open("result.wav", "wb") as f:
        f.write(response.content)
    
* **사용 예시 (cURL - 리눅스 터미널):**
    ```bash
    curl -X POST "http://localhost:8000/generate" \
         -H "Content-Type: application/json" \
         -d '{"text": "터미널에서 생성했습니다.", "speaker_id": "female"}' \
         --output output.wav
    
### 3. 배포를 위한 컴파일 (보안 강화)

이전에 논의한 **Nuitka**를 사용하여 이 서버 전체를 하나의 실행 파일(`.exe` 또는 리눅스 바이너리)로 만들 수 있습니다. 이렇게 하면 소스코드가 보호되고 설치가 필요 없는 완벽한 **구축형 패키지**가 됩니다.

```bash
# 컴파일 명령어 (오래 걸릴 수 있음)
python -m nuitka --standalone --onefile --include-package-data=uvicorn --include-package-data=piper_phonemize piper_server.py

이 시스템은 귀하의 내부망 서버에 올려두면, 사내의 모든 컴퓨터나 키오스크, 전화 시스템에서 IP 주소만으로 접근하여 TTS 기능을 사용할 수 있는 **중앙 집중형 TTS 서버** 역할을 수행합니다.