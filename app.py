from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import json
import os
import shutil
from datetime import datetime
from typing import List, Dict
import base64
from dotenv import load_dotenv
import shutil # Ensure this is imported
import requests
import time
from natsort import natsorted

load_dotenv()

# --- 1. CONFIGURATION ---
VOICE_ID_XIA_XIAORAN = os.getenv("VOICE_ID_XIA_XIAORAN") 
VOICE_ID_ZHOU_ZHIHENG = os.getenv("VOICE_ID_ZHOU_ZHIHENG")
GROUP_ID = os.getenv("GROUP_ID")
API_KEY = os.getenv("API_KEY")
MINIMAX_API_URL = f"https://api.minimaxi.com/v1/t2a_v2?GroupId={GROUP_ID}"

app = FastAPI()

# MINIMAX API response
def minimax_api(text: str, voice_id: str) -> Dict:

    # 1. Simulate the FULL raw response from the real Minimax API
    # raw_api_response = {
    #     "data": {
    #         "audio": "249889787132636217867881457318270132413256478913624813926478132678136249871362478913248783098321571656147819247124736217863487123647891236478123647891236478123647891236478123647891236478",
    #         "status": 2,
    #         "ced": ""
    #     },
    #     "extra_info": {
    #         "audio_length": 19692,
    #         "audio_sample_rate": 32000,
    #         "audio_size": 316788,
    #         "bitrate": 128000,
    #         "word_count": len(text),
    #         "invisible_character_ratio": 0,
    #         "usage_characters": len(text),
    #         "audio_format": "mp3",
    #         "audio_channel": 1
    #     },
    #     "trace_id": "12345",
    #     "base_resp": {
    #         "status_code": 0,
    #         "status_msg": "success"
    #     }
    # }

    # time.sleep(2)  # Simulate network delay

    # Real Code:
    headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
    }   

    payload = {
        "model": "speech-2.6-turbo",
        "text": text,
        "voice_setting": {"voice_id": voice_id},
        "audio_setting": {"sample_rate": 32000, "bitrate": 128000, "format": "mp3", "channel": 1}
    }

    raw_api_response = requests.post(MINIMAX_API_URL, headers=headers, json=payload).json()

    # 2. Reformat the raw data into your desired output format
    formatted_output = {
        "data": {
            "audio": raw_api_response["data"]["audio"],
            "text": text,
            "voice_id": voice_id,
            "word_count": raw_api_response["extra_info"]["word_count"]
        }
    }

    return formatted_output

class DialogueLine(BaseModel):
    line_id: int  # Add this!
    speaker: str
    voice_id: str
    text: str

class GenerationRequest(BaseModel):
    lines: List[DialogueLine]
    session_id: str

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="Only .txt files are allowed")
    
    content = await file.read()
    text = content.decode('utf-8')
    
    dialogue = []
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue
        if line.startswith("夏："):
            text_content = line.replace("夏：", "").strip()
            dialogue.append({"speaker": "夏晓然", "voice_id": VOICE_ID_XIA_XIAORAN, "text": text_content})
        elif line.startswith("周："):
            text_content = line.replace("周：", "").strip()
            dialogue.append({"speaker": "周知衡", "voice_id": VOICE_ID_ZHOU_ZHIHENG, "text": text_content})
    
    return {"dialogue": dialogue}

@app.post("/generate")
async def generate(request: GenerationRequest):
    session_id = request.session_id
    data_dir = f"data/{session_id}"
    os.makedirs(data_dir, exist_ok=True)
    
    results = []
    for line in request.lines:
        # API call
        response = minimax_api(line.text, line.voice_id)

        # Always use the line_id provided by the frontend
        # This prevents the "Line 1" overwriting issue
        line_number = line.line_id 
        
        # Save to JSON
        json_path = f"{data_dir}/line_{line_number}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(response, f, ensure_ascii=False, indent=4)
        
        results.append({
            "line_id": line_number,
            "audio_hex": response["data"]["audio"],
        })
    
    return {"results": results}

@app.get("/play/{session_id}/{line_id}")
async def play_audio(session_id: str, line_id: int):
    json_path = f"data/{session_id}/line_{line_id}.json"
    if not os.path.exists(json_path):
        raise HTTPException(status_code=404, detail="Audio not found")
    
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    hex_audio = data["data"]["audio"]
    audio_bytes = bytes.fromhex(hex_audio)
    
    # create MP3 file
    mp3_path = f"data/{session_id}/line_{line_id}.mp3"
    with open(mp3_path, "wb") as f:
        f.write(audio_bytes)
    
    return FileResponse(mp3_path, media_type="audio/mpeg")

@app.get("/export/{session_id}")
async def export_audio(session_id: str):
    data_dir = f"data/{session_id}"
    if not os.path.exists(data_dir):
        raise HTTPException(status_code=404, detail="Session not found")
    
    combined_audio = b""
    
    # Use natsorted to handle numerical ordering (line_1, line_2, line_10)
    # We filter for .json files first to ensure we only sort the data files
    json_files = [f for f in os.listdir(data_dir) if f.endswith('.json')]
    sorted_files = natsorted(json_files)

    for file in sorted_files:
        file_path = os.path.join(data_dir, file)
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                # Extract the hex audio string
                hex_audio = data["data"]["audio"]
                # Convert hex to binary bytes and append
                combined_audio += bytes.fromhex(hex_audio)
            except (KeyError, json.JSONDecodeError) as e:
                # Optional: handle malformed JSON files
                continue
    
    # Save combined file
    output_path = f"data/{session_id}/combined.mp3"
    with open(output_path, "wb") as f:
        f.write(combined_audio)
    
    return FileResponse(
        output_path, 
        media_type="audio/mpeg", 
        filename="final_conversation.mp3"
    )

@app.get("/projects")
async def list_projects():
    if not os.path.exists("data"):
        return {"projects": []}
    
    projects = []
    # Get items and sort them naturally before processing
    # This ensures even the loop processes them in order
    items = natsorted(os.listdir("data"))
    
    for item in items:
        project_path = f"data/{item}"
        if os.path.isdir(project_path):
            # Count JSON files (lines)
            json_files = [f for f in os.listdir(project_path) if f.endswith('.json')]
            projects.append({
                "session_id": item,
                "line_count": len(json_files),
                "created": item.replace('T', ' ').replace('-', ':')[:19]  # Format timestamp
            })
    
    # Apply natural sorting to the list of dictionaries
    # reverse=True keeps your "newest first" logic
    projects = natsorted(projects, key=lambda x: x["session_id"], reverse=True)
    
    return {"projects": projects}

@app.get("/project/{session_id}")
async def load_project(session_id: str):
    project_path = f"data/{session_id}"
    if not os.path.exists(project_path):
        raise HTTPException(status_code=404, detail="Project not found")
    
    dialogue = []
    
    # Use natsorted here to ensure line_2 comes before line_10
    files = [f for f in os.listdir(project_path) if f.endswith('.json')]
    sorted_files = natsorted(files)

    for file in sorted_files:
        with open(f"{project_path}/{file}", "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                
                # Get data from the JSON structure
                audio_data = data.get("data", {})
                voice_id = audio_data.get("voice_id")
                text = audio_data.get("text", "")
                
                # Compare against your ID variables
                if voice_id == VOICE_ID_XIA_XIAORAN:
                    speaker = "夏晓然"
                elif voice_id == VOICE_ID_ZHOU_ZHIHENG:
                    speaker = "周知衡"
                else:
                    speaker = "Unknown"
                
                dialogue.append({
                    "speaker": speaker,
                    "voice_id": voice_id,
                    "text": text,
                    "generated": True
                })
            except json.JSONDecodeError:
                continue
    
    return {"dialogue": dialogue, "session_id": session_id}

@app.delete("/project/{session_id}")
async def delete_project(session_id: str):
    project_path = f"data/{session_id}"
    if not os.path.exists(project_path):
        raise HTTPException(status_code=404, detail="Project not found")
    
    try:
        shutil.rmtree(project_path)
        return {"message": "Project deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# Mount static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)