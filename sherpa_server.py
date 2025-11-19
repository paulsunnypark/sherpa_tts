"""
[System Info]
Product: SoluTech Fast TTS Server
Engine: Sherpa-ONNX (C++ Backend)
Model: VITS-Mimic3-Ko-KSS (User Provided Files)
Version: 2.1.0 (Quality Improved & Defaults Updated)

[Feature Updates]
- Default text changed to "음성생성을 원하시는 문장을 입력해 주세요."
- Default speed set to 1.0 (Recommended)
- Improved audio quality via pause handling
"""

import os
import json
import time
import uvicorn
import sherpa_onnx
import wave
import warnings
import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import io
import numpy as np
import re
from fastapi.responses import Response

# 경고 무시
warnings.filterwarnings("ignore")

# === [설정 관리] ===
class ConfigManager:
    DEFAULT_CONFIG = {
        "host": "0.0.0.0",
        "port": 8000,
        "model_dir": "./models/vits-mimic3-ko_KO-kss_low", 
        "allow_origins": ["*"]
    }
    CONFIG_FILE = "config.json"

    @classmethod
    def load_config(cls):
        if not os.path.exists(cls.CONFIG_FILE):
            with open(cls.CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(cls.DEFAULT_CONFIG, f, indent=4)
            return cls.DEFAULT_CONFIG
        try:
            with open(cls.CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return cls.DEFAULT_CONFIG

CONF = ConfigManager.load_config()
MODEL_DIR = CONF["model_dir"]

# === [앱 초기화] ===
app = FastAPI(title="SoluTech Fast TTS", version="2.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CONF["allow_origins"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# === [TTS 엔진 클래스] ===
class SherpaEngine:
    def __init__(self):
        print(f"[System] 모델 디렉토리 로딩: {os.path.abspath(MODEL_DIR)}")
        
        if not os.path.exists(MODEL_DIR):
            raise FileNotFoundError(f"폴더를 찾을 수 없습니다: {MODEL_DIR}")

        self.paths = {
            "model": os.path.join(MODEL_DIR, "ko_KO-kss_low.onnx"),
            "tokens": os.path.join(MODEL_DIR, "tokens.txt"),
            "data_dir": os.path.join(MODEL_DIR, "espeak-ng-data")
        }

        self._check_integrity()
        self.tts = self._load_engine()

    def _check_integrity(self):
        missing = []
        if not os.path.exists(self.paths["model"]): missing.append(f"모델 파일 없음")
        if not os.path.exists(self.paths["tokens"]): missing.append(f"토큰 파일 없음")
        if not os.path.exists(self.paths["data_dir"]): missing.append(f"espeak 데이터 폴더 없음")
        
        if missing:
            raise FileNotFoundError(f"필수 파일 누락: {', '.join(missing)}")
        
        print("[System] 파일 무결성 확인 완료.")

    def _load_engine(self):
        print("[System] Sherpa-ONNX 엔진(C++) 초기화 중...")
        
        try:
            config = sherpa_onnx.OfflineTtsConfig(
                model=sherpa_onnx.OfflineTtsModelConfig(
                    vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                        model=self.paths["model"],
                        lexicon="",
                        tokens=self.paths["tokens"],
                        data_dir=self.paths["data_dir"],
                        # [음질 튜닝] 변동성을 줄여 안정적인 톤 유지
                        noise_scale=0.667,
                        noise_scale_w=0.8,
                        length_scale=1.0 
                    ),
                    provider="cpu", 
                    num_threads=1, 
                    debug=False
                )
            )
            engine = sherpa_onnx.OfflineTts(config)
            print("[System] 엔진 준비 완료 (Ready on CPU)")
            return engine
        except Exception as e:
            print(f"[Critical Error] 엔진 로드 실패: {e}")
            raise e

    def preprocess_text(self, text):
        """
        [음질 개선 전처리]
        1. 영어가 포함되면 제거하거나 안내 멘트로 대체 (현재는 제거)
        2. 마침표, 쉼표 뒤에 공백을 추가하여 자연스러운 호흡 유도
        """
        # 영문 제거 (한글, 숫자, 기본 문장부호만 허용)
        # text = re.sub(r"[a-zA-Z]", "", text) 
        
        # 문장 부호 뒤에 쉼표를 하나 더 추가하여 휴지기(Pause)를 강제로 늘림
        # 이렇게 하면 문장이 끝날 때 급하게 끊기지 않고 여운이 남음
        text = text.replace(".", " . ")
        text = text.replace(",", " , ")
        text = text.replace("?", " ? ")
        text = text.replace("!", " ! ")
        
        return text

    def generate(self, text, speed=1.0, sid=0):
        # 텍스트 전처리 적용
        processed_text = self.preprocess_text(text)
        
        # 오디오 생성
        audio = self.tts.generate(processed_text, sid=sid, speed=speed)
        
        samples = audio.samples
        sample_rate = audio.sample_rate
        
        if not isinstance(samples, np.ndarray):
            samples = np.array(samples)
            
        max_val = np.max(np.abs(samples))
        if max_val > 1.0:
            samples = samples / max_val
            
        audio_data = (samples * 32767).astype(np.int16)
        
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(sample_rate)
            f.writeframes(audio_data.tobytes())
            
        return buffer.getvalue()

try:
    engine = SherpaEngine()
except Exception as e:
    print(f"[Fatal] 서버 시작 불가: {e}")
    engine = None

# === [API 정의] ===
class TTSRequest(BaseModel):
    text: str
    speed: float = 1.0 

@app.post("/generate")
def generate_audio(request: TTSRequest):
    if engine is None:
        raise HTTPException(status_code=503, detail="TTS 엔진 초기화 실패")
    try:
        wav_bytes = engine.generate(request.text, speed=request.speed, sid=0)
        return StreamingResponse(
            io.BytesIO(wav_bytes), 
            media_type="audio/wav",
            headers={"Content-Disposition": "attachment; filename=output.wav"}
        )
    except Exception as e:
        print(f"[Generation Error] {e}")
        raise HTTPException(status_code=500, detail=str(e))
# [추가] 파비콘 요청 무시 (로그 오류 방지)
@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)

@app.get("/", response_class=HTMLResponse)
def dashboard():
    # 기본 텍스트 설정
    default_text = "음성생성을 원하시는 문장을 입력해 주세요."
    
    return f"""
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <title>SoluTech Fast TTS</title>
        <style>
            body {{ font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, Roboto, sans-serif; max-width: 700px; margin: 20px auto; padding: 20px; background: #f0f2f5; color: #333; }}
            .box {{ background: white; padding: 30px; border-radius: 16px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); }}
            h2 {{ color: #1a73e8; border-bottom: 2px solid #e8eaed; padding-bottom: 15px; margin-bottom: 20px; font-weight: 700; letter-spacing: -0.5px; }}
            textarea {{ width: 100%; height: 120px; padding: 15px; border: 1px solid #dadce0; border-radius: 12px; font-size: 16px; resize: vertical; outline: none; transition: border 0.2s; }}
            textarea:focus {{ border-color: #1a73e8; box-shadow: 0 0 0 2px rgba(26,115,232,0.2); }}
            
            .control-panel {{ background: #f8f9fa; padding: 20px; border-radius: 12px; margin-top: 20px; border: 1px solid #e8eaed; }}
            .control-group {{ display: flex; align-items: center; margin-bottom: 15px; }}
            .control-group:last-child {{ margin-bottom: 0; }}
            label {{ width: 100px; font-weight: 600; color: #5f6368; }}
            input[type=range] {{ flex: 1; margin: 0 15px; cursor: pointer; accent-color: #1a73e8; }}
            .val {{ width: 40px; text-align: right; font-weight: bold; color: #1a73e8; }}
            
            .presets {{ display: flex; gap: 8px; margin-bottom: 15px; justify-content: center; }}
            .preset-btn {{ background: white; border: 1px solid #dadce0; color: #5f6368; padding: 8px 16px; border-radius: 20px; cursor: pointer; font-size: 0.9em; font-weight: 600; transition: all 0.2s; }}
            .preset-btn:hover {{ background: #f1f3f4; color: #202124; }}
            .preset-btn.active {{ background: #e8f0fe; color: #1a73e8; border-color: #1a73e8; }}

            button#gen-btn {{ background: #1a73e8; color: white; border: none; padding: 14px 0; border-radius: 12px; cursor: pointer; width: 100%; margin-top: 25px; font-weight: bold; font-size: 16px; transition: background 0.2s, transform 0.1s; box-shadow: 0 4px 6px rgba(26,115,232,0.2); }}
            button#gen-btn:hover {{ background: #1557b0; }}
            button#gen-btn:active {{ transform: scale(0.98); }}
            button#gen-btn:disabled {{ background: #dadce0; cursor: not-allowed; box-shadow: none; }}
            
            .status {{ margin-top: 15px; font-size: 0.9em; color: #5f6368; text-align: center; min-height: 20px; }}
            .badge {{ background: #34a853; color: white; padding: 4px 8px; border-radius: 6px; font-size: 0.6em; vertical-align: middle; margin-left: 8px; letter-spacing: 0.5px; }}
        </style>
    </head>
    <body>
        <div class="box">
            <h2>🎙️ SoluTech Fast TTS <span class="badge">TUNING CONSOLE</span></h2>
            
            <textarea id="text" placeholder="변환할 텍스트를 입력하세요...">{default_text}</textarea>
            
            <div class="control-panel">
                <div class="presets">
                    <button class="preset-btn" onclick="setPreset('calm')">차분함 (0.8)</button>
                    <button class="preset-btn" onclick="setPreset('normal')">기본 속도 (1.0 추천)</button>
                    <button class="preset-btn" onclick="setPreset('fast')">빠른 안내 (1.2)</button>
                </div>
                
                <div class="control-group">
                    <label>말하기 속도</label>
                    <input type="range" id="speed" min="0.5" max="1.5" step="0.1" value="1.0" oninput="updateVal(this.value)">
                    <span id="val-speed" class="val">1.0</span>
                </div>
            </div>
            
            <button onclick="generate()" id="gen-btn">🔊 음성 생성 및 재생</button>
            
            <div class="status" id="status">시스템 준비 완료</div>
            <audio id="player" controls style="width:100%; margin-top:20px; display:none"></audio>
        </div>
        <script>
            function updateVal(val) {{
                document.getElementById('val-speed').innerText = val;
            }}

            function setPreset(type) {{
                document.querySelectorAll('.preset-btn').forEach(btn => btn.classList.remove('active'));
                event.target.classList.add('active');

                if (type === 'calm') {{
                    document.getElementById('speed').value = 0.8;
                    updateVal(0.8);
                }} else if (type === 'normal') {{
                    document.getElementById('speed').value = 1.0;
                    updateVal(1.0);
                }} else if (type === 'fast') {{
                    document.getElementById('speed').value = 1.2;
                    updateVal(1.2);
                }}
            }}

            async function generate() {{
                const text = document.getElementById('text').value;
                const speed = parseFloat(document.getElementById('speed').value);
                const btn = document.getElementById('gen-btn');
                const status = document.getElementById('status');
                const player = document.getElementById('player');
                
                if(!text) return alert("텍스트를 입력하세요.");
                
                btn.disabled = true;
                btn.innerText = "생성 중...";
                status.innerText = "서버에서 음성 합성 중...";
                
                try {{
                    const startTime = performance.now();
                    const res = await fetch('/generate', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ text, speed }})
                    }});
                    
                    if (!res.ok) throw new Error((await res.json()).detail || "오류 발생");
                    
                    const blob = await res.blob();
                    player.src = URL.createObjectURL(blob);
                    player.style.display = 'block';
                    player.play();
                    
                    const endTime = performance.now();
                    const duration = (endTime - startTime).toFixed(0);
                    status.innerText = `완료 (${{duration}}ms)`;
                    btn.innerText = "🔊 음성 생성 및 재생";
                }} catch (e) {{
                    alert("에러: " + e.message);
                    status.innerText = "실패: " + e.message;
                    btn.innerText = "다시 시도";
                }} finally {{
                    btn.disabled = false;
                }}
            }}
            
            // 초기 활성화 (기본 속도)
            window.onload = () => {{
                const btns = document.querySelectorAll('.preset-btn');
                if(btns.length > 1) btns[1].classList.add('active');
            }};
        </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    print(f"=== SoluTech Fast TTS Server Started ===")
    print(f" * Model Path: {os.path.abspath(MODEL_DIR)}")
    uvicorn.run(app, host=CONF["host"], port=CONF["port"])