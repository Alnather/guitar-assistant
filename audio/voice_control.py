import threading
import os
import speech_recognition as sr
from openai import OpenAI

# Initialize OpenAI client with API key from environment variable
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class VoiceControl:
    def __init__(self, wake_word="mark"):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.wake_word = wake_word.lower()
        self.active = False

    def start_listening(self, command_callback):
        self.active = True
        threading.Thread(target=self.listen_for_commands, args=(command_callback,), daemon=True).start()


    def chatgpt_assistant(self, command, command_callback):
        try:
            thread_id = os.getenv("OPENAI_THREAD_ID")
            assistant_id = os.getenv("OPENAI_ASSISTANT_ID")
            
            print(f"Sending To ChatGPT. Command: {command}")
            thread_message = client.beta.threads.messages.create(
                thread_id,
                role="user",
                content=command,
            )
            run = client.beta.threads.runs.create(
                thread_id=thread_id,
                assistant_id=assistant_id
            )

            self.get_thread_messages(command_callback)

        except Exception as e:
            print(f"Error: {e}")
    def get_thread_messages(self, command_callback):
        thread_id = os.getenv("OPENAI_THREAD_ID")
        thread_messages = client.beta.threads.messages.list(thread_id)
        role = thread_messages.data[0].role
        
        if role == "user":
            # Call get thread messages again
            self.get_thread_messages(command_callback)
        else:
            try:
                print("Assistant Response: ")
                command_json = thread_messages.data[0].content[0].text.value
                command_callback(command_json)
            except Exception as e:
                print(thread_messages.data[0])
                print(f"Error: {e}")
                self.get_thread_messages(command_callback)



    def listen_for_commands(self, command_callback):
        print("Voice Control: Listening...")
        while self.active:
            try:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source)
                    print("Voice Control: Waiting for command...")
                    audio = self.recognizer.listen(source)

                # Recognize speech
                text = self.recognizer.recognize_google(audio).lower()
                print(f"Voice Control: Heard '{text}'")

                # Check if the command has  the assistant name
                if self.wake_word in text:
                    print("Voice Control: Command detected!")
                    command = text.replace(self.wake_word, "", 1).strip()  # Remove wake word
                    self.chatgpt_assistant(command,command_callback)
            except sr.UnknownValueError:
                pass  # Ignore unintelligible speech
            except sr.RequestError as e:
                print(f"Voice Control: API error: {e}")

    def stop(self):
        self.active = False
