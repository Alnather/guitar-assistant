# main.py

import sys
import json
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
from audio.voice_control import VoiceControl

app = QApplication(sys.argv)
main_window = MainWindow()
main_window.show()



    

def handle_voice_command(command):
    print(f"Executing: {command}")
    possible_intents={
        "Switch Section":{"section":"string"},
        "Play/Pause Video":{},
        "Change Playback Speed":{"speed":"float"},
        "Change Volume":{"volume":"integer"},
        "Move to Specific Time":{"time":"string"},
        "Move Forward/Backward":{"direction":"string","time":"string"},
        "Create New Session":{"name":"string"},
        "Load Session":{"name":"string"},
        "Add Marker":{"start_time":"string","end_time":"string"},
        "Select Marker Section":{"name":"string"},
        "Add Note to Marker":{"note":"string"},
        "Change Practice Mode Settings":{"mode": "string","loop_speed": "integer","loop_times": "integer"},
        "Start/Stop Practice Mode":{},
    }
    
    try:
        command = json.loads(command)
        intent = command["intent"]
        if intent in possible_intents:
            print(f"Intent: {intent}")
            print(f"Parameters: {command['parameters']}")
            if intent == "Switch Section":
                main_window.switch_section(command["parameters"]["section"])
            elif intent == "Play/Pause Video":
                main_window.toggle_play_pause()
            elif intent == "Change Playback Speed":
                main_window.change_playback_speed(command["parameters"]["speed"])
            elif intent == "Change Volume":
                main_window.change_volume(command["parameters"]["volume"])
                
            elif intent == "Move to Specific Time":
                main_window.move_to_time(command["parameters"]["time"])
                
            elif intent == "Move Forward/Backward":
                main_window.move_forward_backward(command["parameters"]["direction"],command["parameters"]["time"])
            
            elif intent == "Create New Session":
                main_window.create_new_session(command["parameters"]["session_name"])
                
            elif intent == "Load Session":
                main_window.load_session(command["parameters"]["name"])
            
            
                
        else:
            print("Intent not recognized.")
    except Exception as e:
        print(f"Error: {e}")


def main():

    # voice_control = VoiceControl(wake_word="assistant")
    # voice_control.start_listening(handle_voice_command)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
