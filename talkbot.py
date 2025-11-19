# talkbot.py
"""
TALKBOT - Simple desktop voice assistant demo
Features:
 - Listen for voice commands
 - Tell time/date
 - Open websites (YouTube, Google)
 - Search the web (opens browser)
 - Wikipedia quick summary
 - Open basic system apps (notepad/calculator on Windows)
 - Speak responses with pyttsx3

Run: python talkbot.py
"""

import speech_recognition as sr
import pyttsx3
import webbrowser
import datetime
import wikipedia
import platform
import os
import subprocess
import sys

# -------------- Configuration ----------------
ENGINE_RATE = 150
WIKI_SENTENCES = 2

# Mapping of simple app names to commands/paths (customize these)
APP_COMMANDS = {
    "notepad": {
        "Windows": lambda: subprocess.Popen(["notepad.exe"]),
        "Linux": lambda: subprocess.Popen(["gedit"])  # change if not present
    },
    "calculator": {
        "Windows": lambda: subprocess.Popen(["calc.exe"]),
        "Linux": lambda: subprocess.Popen(["gnome-calculator"])
    }
}

# -------------- Text to speech ----------------
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', ENGINE_RATE)

def speak(text):
    print("TALKBOT:", text)
    tts_engine.say(text)
    tts_engine.runAndWait()

# -------------- Speech to text ----------------
recognizer = sr.Recognizer()

def listen_from_mic(timeout=5, phrase_time_limit=6):
    """
    Listen from microphone and return recognized string.
    Returns None if nothing understood.
    """
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.6)
        print("Listening...")
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            print("Recognizing...")
            text = recognizer.recognize_google(audio)
            print("You said:", text)
            return text.lower()
        except sr.WaitTimeoutError:
            print("No speech detected (timeout).")
            return None
        except sr.UnknownValueError:
            print("Sorry, I could not understand audio.")
            return None
        except sr.RequestError as e:
            print("Could not request results; check your internet connection. Error:", e)
            return None

# -------------- Command processing ----------------
def tell_time():
    now = datetime.datetime.now()
    time_str = now.strftime("%I:%M %p")
    speak(f"The current time is {time_str}")

def tell_date():
    now = datetime.datetime.now()
    date_str = now.strftime("%A, %B %d, %Y")
    speak(f"Today is {date_str}")

def open_website(url):
    speak(f"Opening {url}")
    webbrowser.open(url)

def search_google(query):
    speak(f"Searching Google for {query}")
    webbrowser.open(f"https://www.google.com/search?q={query}")

def search_youtube(query):
    speak(f"Searching YouTube for {query}")
    webbrowser.open(f"https://www.youtube.com/results?search_query={query}")

def wiki_lookup(query):
    try:
        summary = wikipedia.summary(query, sentences=WIKI_SENTENCES)
        speak(summary)
    except wikipedia.exceptions.DisambiguationError as e:
        speak("Your query is ambiguous. Here are some options. I'll open Wikipedia page for the first one.")
        first = e.options[0]
        url = "https://en.wikipedia.org/wiki/" + first.replace(" ", "_")
        open_website(url)
    except Exception as e:
        speak("Sorry, I couldn't find that on Wikipedia.")
        print("Wikipedia error:", e)

def open_app(app_name):
    os_name = platform.system()
    handlers = APP_COMMANDS.get(app_name)
    if handlers:
        handler = handlers.get(os_name)
        if handler:
            try:
                handler()
                speak(f"Opening {app_name}")
            except Exception as e:
                speak(f"Failed to open {app_name}.")
                print("App start error:", e)
        else:
            speak(f"No configured command to open {app_name} on {os_name}")
    else:
        speak(f"I don't know how to open {app_name} yet.")

def process_command(command):
    if command is None:
        return

    # Basic greetings
    if "hello" in command or "hi" in command:
        speak("Hello! How can I help you?")
        return

    if "time" in command:
        tell_time(); return
    if "date" in command:
        tell_date(); return

    # Open websites
    if "open youtube" in command:
        open_website("https://www.youtube.com"); return
    if "open google" in command:
        open_website("https://www.google.com"); return
    if "open facebook" in command:
        open_website("https://www.facebook.com"); return

    # Search commands
    if command.startswith("search youtube for"):
        q = command.replace("search youtube for", "").strip()
        if q:
            search_youtube(q)
        else:
            speak("What should I search for on YouTube?")
        return

    if command.startswith("search for") or command.startswith("search google for"):
        q = command.replace("search for", "").replace("search google for", "").strip()
        if q:
            search_google(q)
        else:
            speak("What should I search for?")
        return

    # Wikipedia
    if command.startswith("who is") or command.startswith("what is") or "wikipedia" in command:
        q = command.replace("who is", "").replace("what is", "").replace("wikipedia", "").strip()
        if q:
            wiki_lookup(q)
        else:
            speak("Who or what should I look up on Wikipedia?")
        return

    # Open application (simple)
    if "open notepad" in command or "open text editor" in command:
        open_app("notepad"); return
    if "open calculator" in command:
        open_app("calculator"); return

    # Exit
    if "exit" in command or "quit" in command or "stop" in command:
        speak("Goodbye!")
        sys.exit(0)

    # Fallback: treat as web search
    speak("I will search the web for that.")
    search_google(command)

# -------------- Main loop ----------------
def main():
    speak("TALKBOT initialized. Say 'hello' to start or 'exit' to quit.")
    while True:
        text = listen_from_mic()
        process_command(text)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Exiting...")
        speak("Shutting down. Goodbye!")
