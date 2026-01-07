import os
from pydub import AudioSegment
from static_ffmpeg import add_paths

# Add static-ffmpeg to PATH so pydub can find it
add_paths()

def combine_audio():
    print("Loading audio files...")
    intro = AudioSegment.from_mp3("intro.mp3")
    conv = AudioSegment.from_mp3("final_conversation.mp3")
    outro = AudioSegment.from_mp3("outro.mp3")

    overlap_ms = 3000  # 3 seconds

    print(f"Intro duration: {len(intro)}ms")
    print(f"Conversation duration: {len(conv)}ms")
    print(f"Outro duration: {len(outro)}ms")

    # 1. Combine intro and conversation
    # The last 5s of intro overlaps with first 5s of conv
    # Logic: 
    # Take intro except the last 5s
    # Take the last 5s of intro and first 5s of conv, overlay them
    # Take conv except the first 5s
    
    intro_start = intro[:-overlap_ms]
    intro_overlap = intro[-overlap_ms:]
    
    conv_start_overlap = conv[:overlap_ms]
    conv_middle = conv[overlap_ms:-overlap_ms]
    conv_end_overlap = conv[-overlap_ms:]
    
    outro_start_overlap = outro[:overlap_ms]
    outro_remainder = outro[overlap_ms:]

    print("Creating overlaps...")
    # Overlay intro_overlap with conv_start_overlap
    # "at same volume" - overlay handles this well. 
    # We might want to ensure they aren't too loud/distorted, but pydub manages head-room fairly well internally until export.
    overlap1 = intro_overlap.overlay(conv_start_overlap)
    
    # Overlay conv_end_overlap with outro_start_overlap
    overlap2 = conv_end_overlap.overlay(outro_start_overlap)

    print("Merging segments...")
    final_audio = intro_start + overlap1 + conv_middle + overlap2 + outro_remainder

    print("Exporting final audio...")
    final_audio.export("combined_final.mp3", format="mp3")
    print("Success! 'combined_final.mp3' created.")

if __name__ == "__main__":
    combine_audio()
