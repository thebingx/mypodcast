import requests
import json
import os
import sys
from dotenv import load_dotenv

load_dotenv()

# --- 1. CONFIGURATION ---
VOICE_ID_XIA_XIAORAN = os.getenv("VOICE_ID_XIA_XIAORAN") 
VOICE_ID_ZHOU_ZHIHENG = os.getenv("VOICE_ID_ZHOU_ZHIHENG")
GROUP_ID = os.getenv("GROUP_ID")
API_KEY = os.getenv("API_KEY")
URL = f"https://api.minimaxi.com/v1/t2a_v2?GroupId={GROUP_ID}"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def read_script(file_path):
    new_dialogue = []
    try:
        # encoding='utf-8' is critical for reading Chinese characters correctly
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line: continue
                
                # Logic to identify the speaker
                if line.startswith("夏："):
                    text = line.replace("夏：", "").strip()
                    new_dialogue.append({"speaker": "夏晓然", "voice_id": VOICE_ID_XIA_XIAORAN, "text": text})
                elif line.startswith("周："):
                    text = line.replace("周：", "").strip()
                    new_dialogue.append({"speaker": "周知衡", "voice_id": VOICE_ID_ZHOU_ZHIHENG, "text": text})
        
        return new_dialogue
    except FileNotFoundError:
        print(f"Error: '{file_path}' not found.")
        sys.exit()

def main():
    # 2. Extract dialogue from script.txt
    print("Reading script.txt...")
    extracted_dialogue = read_script("script.txt")

    if not extracted_dialogue:
        print("No dialogue found in script.txt. Ensure lines start with '夏：' or '周：'.")
        return

    # 4. Show extracted dialogue
    print("\n--- EXTRACTED DIALOGUE ---")
    for i, line in enumerate(extracted_dialogue):
        print(f"{i+1}. [{line['speaker']}]: {line['text']}")
    print("--------------------------\n")

    # 5. Ask for confirmation
    confirm = input("Does the data above look correct? (yes/no): ").strip().lower()
    if confirm not in ['yes', 'y']:
        print("Program stopped by user.")
        return

    # Proceed to API calls
    combined_audio = b""
    os.makedirs("api_responses", exist_ok=True)

    for i, line in enumerate(extracted_dialogue):
        print(f"Calling API for line {i+1}...")
        payload = {
            "model": "speech-01-hd",
            "text": line["text"],
            "voice_setting": {"voice_id": line["voice_id"]},
            "audio_setting": {"sample_rate": 32000, "bitrate": 128000, "format": "mp3", "channel": 1}
        }

        response = requests.post(URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            res_json = response.json()
            # Save the raw JSON to disk as requested
            with open(f"api_responses/line_{i+1}.json", "w", encoding="utf-8") as jf:
                json.dump(res_json, jf, ensure_ascii=False, indent=4)
            
            # Decode hex audio
            hex_audio = res_json.get("data", {}).get("audio")
            if hex_audio:
                combined_audio += bytes.fromhex(hex_audio)
        else:
            print(f"Error on line {i+1}: {response.text}")

    # Save final audio
    if combined_audio:
        with open("final_conversation.mp3", "wb") as f:
            f.write(combined_audio)
        print("\nSuccess! Combined audio saved as 'final_conversation.mp3'.")

if __name__ == "__main__":
    main()