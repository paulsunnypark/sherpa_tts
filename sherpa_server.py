"""
[System Info]
Product: SoluTech Fast TTS Server
Engine: Sherpa-ONNX (C++ Backend)
Model: VITS-Mimic3-Ko-KSS
Version: 1.0 (Official Release)

[Feature Updates]
- API Integration Verified: Ensures all API calls undergo normalization.
- Robustness: Handles empty inputs safely (prevents crashes).
- Logging: Enhanced logging for tracking API usage and conversion results.
"""

import os
import json
import time
import uvicorn
import sherpa_onnx
import wave
import warnings
import re
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import io
import numpy as np
from typing import Dict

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

# === [고급 텍스트 정규화 클래스] ===
class TextNormalizer:
    DICT_FILE = "user_dict.json"
    
    NUM_MAP = {
        '0': '영', '1': '일', '2': '이', '3': '삼', '4': '사',
        '5': '오', '6': '육', '7': '칠', '8': '팔', '9': '구'
    }
    UNIT_SMALL = ['', '십', '백', '천']
    UNIT_BIG = ['', '만', '억', '조', '경']

    def __init__(self):
        self.user_dict = self._load_dict()

    def _load_dict(self) -> Dict[str, str]:
        if not os.path.exists(self.DICT_FILE):
            default_data = {"AI": "에이아이", "GPT": "지피티", "TTS": "티티에스"}
            with open(self.DICT_FILE, 'w', encoding='utf-8') as f:
                json.dump(default_data, f, ensure_ascii=False, indent=4)
            return default_data
        try:
            with open(self.DICT_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"[Warning] 사전 로드 실패: {e}")
            return {}

    def save_dict(self):
        try:
            with open(self.DICT_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.user_dict, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"[Error] 사전 저장 실패: {e}")

    def add_word(self, key: str, value: str):
        clean_key = key.strip()
        clean_val = value.strip()
        self.user_dict[clean_key] = clean_val
        self.save_dict()
        return self.user_dict

    def delete_word(self, key: str):
        if key in self.user_dict:
            del self.user_dict[key]
            self.save_dict()
        return self.user_dict

    def _read_number_value(self, num_str):
        num_str = num_str.replace(',', '')
        if not num_str.isdigit(): return num_str
        num = int(num_str)
        if num == 0: return "영"
        
        result = []
        str_num = str(num)
        length = len(str_num)
        for i, digit in enumerate(str_num):
            n = int(digit)
            pos = length - i - 1
            big_unit_pos = pos // 4
            small_unit_pos = pos % 4
            if n > 0:
                if n == 1 and small_unit_pos > 0: pass
                else: result.append(self.NUM_MAP[str(n)])
                result.append(self.UNIT_SMALL[small_unit_pos])
            if small_unit_pos == 0 and big_unit_pos > 0:
                start_idx = i - 3 if i >=3 else 0
                if int(str_num[start_idx:i+1]) > 0:
                    result.append(self.UNIT_BIG[big_unit_pos])
        return "".join(result)

    def _read_digits_only(self, text):
        chars = [self.NUM_MAP.get(c, c) for c in text]
        return " ".join(chars)

    def normalize(self, text: str) -> str:
        # 1. 특수문자 제거
        text = re.sub(r'[\*"]', '', text)
        processed = text

        # 2. 사용자 사전 치환
        sorted_keys = sorted(self.user_dict.keys(), key=len, reverse=True)
        for key in sorted_keys:
            pattern = re.compile(re.escape(key), re.IGNORECASE)
            processed = pattern.sub(self.user_dict[key], processed)

        # 인사말 톤업
        greetings = ["안녕하세요", "반갑습니다", "어서오세요", "환영합니다", "고맙습니다", "감사합니다"]
        for word in greetings:
            processed = re.sub(f"{word}[\\.\\,]?", f"{word}!", processed)

        # 3. 숫자 처리
        # A. 전화번호 (마침표로 끊기 - 공백 포함 유지)
        processed = re.sub(r'\d{2,3}-\d{3,4}-\d{4}', 
                           lambda m: " . ".join([self._read_digits_only(p) for p in m.group().split('-')]), 
                           processed)
        # B. 소수점
        processed = re.sub(r'\d+\.\d+', 
                           lambda m: f"{self._read_number_value(m.group().split('.')[0])}점 {self._read_digits_only(m.group().split('.')[1])}", 
                           processed)
        # C. 일반 숫자
        processed = re.sub(r'\d+(,\d{3})*', lambda m: self._read_number_value(m.group()), processed)

        # 4. 클렌징
        # [수정] 쉼표(,)를 마침표(.)로 변환하되, 공백 없이 딱 붙임
        # processed = processed.replace(",", ".") 
        
        # 마침표 앞뒤 공백 정리는 유지하되, 과도한 공백만 제거
        processed = processed.replace("?", " ? ")
        processed = processed.replace("!", " ! ")
        processed = re.sub(r'\s+', ' ', processed).strip()

        return processed

# === [앱 초기화] ===
app = FastAPI(title="SoluTech Fast TTS", version="1.0")
normalizer = TextNormalizer()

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
        self.tts = self._load_engine()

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
                        noise_scale=0.667,
                        noise_scale_w=0.8,
                        length_scale=1.0 
                    ),
                    provider="cpu", num_threads=1, debug=False
                )
            )
            engine = sherpa_onnx.OfflineTts(config)
            print("[System] 엔진 준비 완료")
            return engine
        except Exception as e:
            print(f"[Critical Error] 엔진 로드 실패: {e}")
            raise e

    def generate(self, text, speed=1.0, sid=0):
        final_text = normalizer.normalize(text)
        
        if not final_text.strip():
            print(f"[Warning] 빈 텍스트 입력됨. (원본: '{text}')")
            final_text = "." 

        print(f"[Log] TTS 요청 처리: '{text}' -> '{final_text}' (속도: {speed})")

        audio = self.tts.generate(final_text, sid=sid, speed=speed)
        samples = audio.samples
        sample_rate = audio.sample_rate
        
        if not isinstance(samples, np.ndarray): samples = np.array(samples)
        max_val = np.max(np.abs(samples))
        if max_val > 1.0: samples = samples / max_val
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

# === [API 및 UI 정의] ===
class TTSRequest(BaseModel):
    text: str
    speed: float = 1.0 

class DictItem(BaseModel):
    key: str
    value: str

@app.post("/generate")
async def generate_audio(request: TTSRequest):
    if engine is None: raise HTTPException(503, "엔진 미구동")
    
    if not request.text or not request.text.strip():
        raise HTTPException(400, "텍스트가 입력되지 않았습니다.")

    try:
        wav_bytes = engine.generate(request.text, speed=request.speed)
        return StreamingResponse(
            io.BytesIO(wav_bytes), 
            media_type="audio/wav",
            headers={"Content-Disposition": "attachment; filename=output.wav"}
        )
    except Exception as e:
        print(f"[API Error] {str(e)}")
        raise HTTPException(500, f"음성 생성 중 오류 발생: {str(e)}")

@app.get("/dict")
def get_dictionary():
    return normalizer.user_dict

@app.post("/dict")
def add_dictionary_item(item: DictItem):
    normalizer.add_word(item.key, item.value)
    return {"status": "success", "dictionary": normalizer.user_dict}

@app.delete("/dict/{key}")
def delete_dictionary_item(key: str):
    normalizer.delete_word(key)
    return {"status": "success", "dictionary": normalizer.user_dict}

@app.post("/preview-text")
def preview_normalization(request: TTSRequest):
    converted = normalizer.normalize(request.text)
    return {"original": request.text, "converted": converted}

@app.get("/favicon.ico", include_in_schema=False)
async def favicon(): return Response(status_code=204)

@app.get("/", response_class=HTMLResponse)
def dashboard():
    default_text = '안녕하세요. 반갑습니다. "Solutech"입니다.'
    return f"""
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <title>SoluTech Fast TTS v1.0</title>
        <style>
            body {{ font-family: 'Pretendard', sans-serif; max-width: 800px; margin: 20px auto; padding: 20px; background: #f0f2f5; color: #333; }}
            .box {{ background: white; padding: 30px; border-radius: 16px; box-shadow: 0 10px 25px rgba(0,0,0,0.05); }}
            h2 {{ color: #1a73e8; border-bottom: 2px solid #e8eaed; padding-bottom: 15px; margin-bottom: 20px; font-weight: 700; }}
            .tab-nav {{ display: flex; gap: 10px; margin-bottom: 20px; border-bottom: 1px solid #dadce0; }}
            .tab-btn {{ padding: 10px 20px; cursor: pointer; border: none; background: none; font-size: 16px; font-weight: 600; color: #5f6368; border-bottom: 3px solid transparent; }}
            .tab-btn.active {{ color: #1a73e8; border-bottom-color: #1a73e8; }}
            .tab-content {{ display: none; }}
            .tab-content.active {{ display: block; }}
            textarea {{ width: 100%; height: 120px; padding: 15px; border: 1px solid #dadce0; border-radius: 12px; font-size: 16px; resize: vertical; outline: none; box-sizing: border-box; }}
            textarea:focus {{ border-color: #1a73e8; box-shadow: 0 0 0 2px rgba(26,115,232,0.2); }}
            .control-panel {{ background: #f8f9fa; padding: 20px; border-radius: 12px; margin-top: 20px; border: 1px solid #e8eaed; }}
            .presets {{ display: flex; gap: 8px; margin-bottom: 15px; justify-content: center; }}
            .preset-btn {{ background: white; border: 1px solid #dadce0; color: #5f6368; padding: 8px 16px; border-radius: 20px; cursor: pointer; transition: all 0.2s; }}
            .preset-btn.active {{ background: #e8f0fe; color: #1a73e8; border-color: #1a73e8; font-weight: bold; }}
            button.primary-btn {{ background: #1a73e8; color: white; border: none; padding: 14px 0; border-radius: 12px; cursor: pointer; width: 100%; margin-top: 20px; font-weight: bold; font-size: 16px; box-shadow: 0 4px 6px rgba(26,115,232,0.2); }}
            button.primary-btn:hover {{ background: #1557b0; }}
            button.primary-btn:disabled {{ background: #dadce0; cursor: not-allowed; }}
            .dict-input-group {{ display: flex; gap: 10px; margin-bottom: 15px; }}
            .dict-input-group input {{ flex: 1; padding: 10px; border: 1px solid #dadce0; border-radius: 8px; }}
            .dict-list {{ max-height: 300px; overflow-y: auto; border: 1px solid #e8eaed; border-radius: 8px; }}
            .dict-item {{ display: flex; justify-content: space-between; padding: 12px; border-bottom: 1px solid #f1f3f4; align-items: center; }}
            .del-btn {{ background: #ff5252; color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer; font-size: 12px; }}
            .preview-box {{ background: #e8f0fe; padding: 15px; border-radius: 8px; margin-top: 10px; color: #174ea6; font-size: 0.95em; display: none; line-height: 1.5; }}
            .badge {{ background: #34a853; color: white; padding: 4px 8px; border-radius: 6px; font-size: 0.6em; vertical-align: middle; margin-left: 8px; }}
        </style>
    </head>
    <body>
        <div class="box">
            <h2>🎙️ SoluTech Fast TTS <span class="badge">v1.0</span></h2>
            <div class="tab-nav">
                <button class="tab-btn active" onclick="switchTab('tts')">음성 생성</button>
                <button class="tab-btn" onclick="switchTab('dict')">사전 설정</button>
            </div>
            <div id="tts" class="tab-content active">
                <textarea id="text" placeholder="텍스트 입력">{default_text}</textarea>
                <div id="preview-result" class="preview-box"></div>
                <div class="control-panel">
                    <div class="presets">
                        <button class="preset-btn" onclick="setPreset('calm')">차분함 (0.8)</button>
                        <button class="preset-btn active" onclick="setPreset('normal')">기본 (1.0)</button>
                        <button class="preset-btn" onclick="setPreset('fast')">빠름 (1.2)</button>
                    </div>
                    <input type="hidden" id="speed" value="1.0">
                    <div style="text-align:center; font-size:0.9em; color:#666; margin-top:5px;">
                        * 인사말은 활기차게(!), 전화번호는 끊어서(.) 발음합니다.
                    </div>
                </div>
                <div style="display:flex; gap:10px;">
                    <button class="primary-btn" style="flex:1; background:#5f6368;" onclick="previewText()">변환 확인</button>
                    <button class="primary-btn" style="flex:2;" onclick="generate()" id="gen-btn">🔊 음성 생성</button>
                </div>
                <audio id="player" controls style="width:100%; margin-top:20px; display:none"></audio>
            </div>
            <div id="dict" class="tab-content">
                <div class="dict-input-group">
                    <input type="text" id="dict-key" placeholder="단어 (예: Solutech)">
                    <input type="text" id="dict-val" placeholder="발음 (예: 솔루테크)">
                    <button class="primary-btn" style="margin:0; width:80px;" onclick="addDictItem()">저장</button>
                </div>
                <div class="dict-list" id="dict-list"></div>
            </div>
        </div>
        <script>
            function switchTab(tabId) {{
                document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
                document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
                document.getElementById(tabId).classList.add('active');
                event.target.classList.add('active');
                if(tabId === 'dict') loadDict();
            }}
            function setPreset(type) {{
                document.querySelectorAll('.preset-btn').forEach(btn => btn.classList.remove('active'));
                event.target.classList.add('active');
                const map = {{ 'calm': 0.8, 'normal': 1.0, 'fast': 1.2 }};
                document.getElementById('speed').value = map[type];
            }}
            async function previewText() {{
                const text = document.getElementById('text').value;
                if(!text) return;
                try {{
                    const res = await fetch('/preview-text', {{
                        method: 'POST', headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ text }})
                    }});
                    const data = await res.json();
                    const box = document.getElementById('preview-result');
                    box.style.display = 'block';
                    box.innerHTML = `<strong>[변환 결과]</strong><br>${{data.converted}}`;
                }} catch(e) {{ alert("변환 실패"); }}
            }}
            async function generate() {{
                const text = document.getElementById('text').value;
                const speed = parseFloat(document.getElementById('speed').value);
                const btn = document.getElementById('gen-btn');
                const player = document.getElementById('player');
                if(!text) return alert("텍스트를 입력하세요.");
                btn.disabled = true; btn.innerText = "생성 중...";
                try {{
                    const res = await fetch('/generate', {{
                        method: 'POST', headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ text, speed }})
                    }});
                    if (!res.ok) throw new Error("생성 실패");
                    const blob = await res.blob();
                    player.src = URL.createObjectURL(blob);
                    player.style.display = 'block';
                    player.play();
                    btn.innerText = "🔊 음성 생성";
                }} catch (e) {{
                    alert("오류: " + e.message);
                    btn.innerText = "다시 시도";
                }} finally {{ btn.disabled = false; }}
            }}
            async function loadDict() {{
                const res = await fetch('/dict');
                const data = await res.json();
                const list = document.getElementById('dict-list');
                list.innerHTML = '';
                if(Object.keys(data).length === 0) {{
                    list.innerHTML = '<div style="padding:15px; text-align:center; color:#999;">등록된 단어가 없습니다.</div>';
                    return;
                }}
                for (const [key, val] of Object.entries(data)) {{
                    const div = document.createElement('div');
                    div.className = 'dict-item';
                    div.innerHTML = `<span><b>${{key}}</b> &rarr; ${{val}}</span> <button class="del-btn" onclick="delDict('${{key}}')">삭제</button>`;
                    list.appendChild(div);
                }}
            }}
            async function addDictItem() {{
                const key = document.getElementById('dict-key').value.trim();
                const val = document.getElementById('dict-val').value.trim();
                if(!key || !val) return alert("단어와 발음을 모두 입력하세요.");
                await fetch('/dict', {{
                    method: 'POST', headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ key, value: val }})
                }});
                document.getElementById('dict-key').value = '';
                document.getElementById('dict-val').value = '';
                loadDict();
            }}
            async function delDict(key) {{
                if(!confirm(`삭제하시겠습니까?`)) return;
                await fetch(`/dict/${{key}}`, {{ method: 'DELETE' }});
                loadDict();
            }}
        </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    print(f"=== SoluTech Fast TTS Server v1.0 Started ===")
    print(f" * Dictionary: {os.path.abspath(TextNormalizer.DICT_FILE)}")
    uvicorn.run(app, host=CONF["host"], port=CONF["port"])