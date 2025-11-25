#!/usr/bin/env python3
"""
JARVIS AI Assistant - Main Application
Voice-controlled AI assistant with multiple capabilities
"""

import speech_recognition as sr
import pyttsx3
import webbrowser
import os
import pyautogui
import subprocess
import datetime
import wikipedia
import pywhatkit
import time
import cv2
import threading
import numpy as np
from AppOpener import open as app_open, close as app_close
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import load_api_keys
import openai
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Load API keys
try:
    api_keys = load_api_keys()
    openai_api_key = str(api_keys['openai']) if api_keys['openai'] else ""
    anthropic_api_key = str(api_keys['anthropic']) if api_keys['anthropic'] else ""
except Exception as e:
    print(f"Warning: Could not load API keys: {e}")
    openai_api_key = ""
    anthropic_api_key = ""

# Initialize OpenAI client
client = None
if openai_api_key:
    try:
        client = openai.OpenAI(api_key=openai_api_key)
        print("OpenAI client initialized successfully")
    except Exception as e:
        print(f"Warning: Could not initialize OpenAI client: {e}")

# Initialize voice engine with error handling
try:
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    if voices:
        engine.setProperty('voice', voices[0].id)  # Male voice
    engine.setProperty('rate', 180)  # Speaking speed
except Exception as e:
    print(f"Warning: Could not initialize TTS engine: {e}")
    engine = None

def speak(text):
    """JARVIS speaking function"""
    print(f"JARVIS: {text}")
    if engine:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"Warning: TTS error: {e}")
    else:
        print("TTS not available")

# Microphone setup with error handling
try:
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()
except Exception as e:
    print(f"Warning: Could not initialize microphone: {e}")
    recognizer = None
    microphone = None

# Global variables for screen recording
recording = False
out = None

# Email configuration (placeholder - needs to be configured by user)
EMAIL_ADDRESS = "your_email@gmail.com"
EMAIL_PASSWORD = "your_password"

def listen():
    """Listen to user commands"""
    if not recognizer or not microphone:
        print("Microphone not available")
        return ""
        
    with microphone as source:
        print("Listening...")
        try:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            
            # Try multiple languages with priority for user's preferred languages
            # Extended language support for better global accessibility
            languages = [
                'en-US',  # English (US) - Primary English
                'hi-IN',  # Hindi (India) - Primary Hindi
                'en-IN',  # English (India) - Indian English
                'es-ES',  # Spanish (Spain)
                'fr-FR',  # French (France)
                'de-DE',  # German (Germany)
                'ja-JP',  # Japanese (Japan)
                'ko-KR',  # Korean (South Korea)
                'zh-CN',  # Chinese (Simplified, China)
                'ar-SA',  # Arabic (Saudi Arabia)
                'pt-BR',  # Portuguese (Brazil)
                'ru-RU',  # Russian (Russia)
                'it-IT',  # Italian (Italy)
                'nl-NL',  # Dutch (Netherlands)
                'tr-TR',  # Turkish (Turkey)
                'bn-IN',  # Bengali (India)
                'ta-IN',  # Tamil (India)
                'te-IN',  # Telugu (India)
                'mr-IN',  # Marathi (India)
                'kn-IN',  # Kannada (India)
                'ml-IN',  # Malayalam (India)
                'pa-IN',  # Punjabi (India)
                'gu-IN',  # Gujarati (India)
                'or-IN',  # Oriya (India)
                'ur-IN',  # Urdu (India)
                'th-TH',  # Thai (Thailand)
                'vi-VN',  # Vietnamese (Vietnam)
                'id-ID',  # Indonesian (Indonesia)
                'ms-MY',  # Malay (Malaysia)
                'fil-PH'  # Filipino (Philippines)
            ]
            
            command = ""
            
            for language in languages:
                try:
                    command = recognizer.recognize_google(audio, language=language)
                    print(f"You said ({language}): {command}")
                    break  # If successful, break out of loop
                except sr.UnknownValueError:
                    # Try next language
                    continue
                except Exception as e:
                    # Try next language
                    print(f"Language {language} recognition error: {e}")
                    continue
            
            if not command:
                print("Could not understand audio in any language")
                return ""
                
            # Ensure command is a string before calling lower()
            return str(command).lower()
        except sr.WaitTimeoutError:
            print("No speech detected")
            return ""
        except Exception as e:
            print(f"Error: {e}")
            return ""

# Greeting Function
def greet():
    hour = datetime.datetime.now().hour
    if hour < 12:
        speak("Good morning sir!")
    elif hour < 18:
        speak("Good afternoon sir!")
    else:
        speak("Good evening sir!")
    speak("I am JARVIS. How can I help you?")

# Application Control Functions
def open_application(app_name):
    """Open any application with improved error handling and fallbacks"""
    try:
        print(f"Attempting to open {app_name}...")
        
        # Handle web-based applications directly
        web_apps = {
            "gmail": "https://mail.google.com",
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com"
        }
        
        if app_name.lower() in web_apps:
            try:
                webbrowser.open(web_apps[app_name.lower()])
                speak(f"Opening {app_name}")
                print(f"Successfully opened {app_name} in browser")
                return
            except Exception as e:
                print(f"Failed to open {app_name} in browser: {e}")
        
        # Try different variations for better app matching
        app_variations = {
            "whatsapp": ["WhatsApp", "whatsapp", "Whatsapp", "whatsapp web"],
            "chrome": ["Chrome", "chrome", "Google Chrome"],
            "notepad": ["Notepad", "notepad"],
            "calculator": ["Calculator", "calculator", "calc"],
            "spotify": ["Spotify", "spotify"],
            "zoom": ["Zoom", "zoom"],
            "facebook": ["Facebook", "facebook"]
        }
        
        # Try different names for the app
        variations = app_variations.get(app_name.lower(), [app_name])
        success = False
        
        for variation in variations:
            try:
                app_open(variation, match_closest=True)
                speak(f"Opening {app_name}")
                print(f"Successfully sent command to open {variation}")
                success = True
                break
            except Exception as e:
                print(f"Failed to open {variation}: {e}")
                continue
        
        if not success:
            # Fallback: try direct system command for WhatsApp
            if app_name.lower() == "whatsapp":
                try:
                    # Try to open WhatsApp using Windows Start command
                    os.system("start whatsapp:")
                    speak("Opening WhatsApp")
                    success = True
                except Exception as e:
                    print(f"Failed to open WhatsApp via system command: {e}")
            
            # Fallback for Facebook
            if app_name.lower() == "facebook" and not success:
                try:
                    # Try to open Facebook using web browser
                    webbrowser.open("https://www.facebook.com")
                    speak("Opening Facebook")
                    success = True
                except Exception as e:
                    print(f"Failed to open Facebook via web: {e}")
            
            # Fallback for Zoom
            if app_name.lower() == "zoom" and not success:
                try:
                    # Try to open Zoom using web browser
                    webbrowser.open("https://zoom.us")
                    speak("Opening Zoom")
                    success = True
                except Exception as e:
                    print(f"Failed to open Zoom via web: {e}")
            
            if not success:
                raise Exception(f"Could not open {app_name} with any method")
                
    except Exception as e:
        error_msg = f"Could not open {app_name}. Error: {type(e).__name__}: {str(e)}"
        print(error_msg)  # Log to console for debugging
        speak(error_msg)

def close_application(app_name):
    """Close any application"""
    try:
        app_close(app_name, match_closest=True)
        speak(f"Closing {app_name}")
    except Exception as e:
        speak(f"Could not close {app_name}. Error: {e}")

# Computer Control Functions
def control_computer(command):
    """Computer control commands"""
    if "shutdown" in command or "band karo" in command:
        speak("Shutting down computer")
        os.system("shutdown /s /t 1")
    elif "restart" in command or "restart karo" in command:
        speak("Restarting computer")
        os.system("shutdown /r /t 1")
    elif "sleep" in command or "sleep mode" in command:
        speak("Putting computer to sleep")
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

# Zoom Meeting Functions
def create_zoom_meeting():
    """Create instant Zoom meeting"""
    try:
        webbrowser.open("https://zoom.us/start/videomeeting")
        speak("Creating Zoom meeting")
    except Exception as e:
        speak(f"Could not create Zoom meeting. Error: {e}")

def join_zoom_meeting(meeting_id, password=None):
    """Join Zoom meeting with ID"""
    try:
        webbrowser.open(f"https://zoom.us/wc/join/{meeting_id}")
        speak(f"Joining Zoom meeting with ID {meeting_id}")
        if password:
            # Auto-fill password using pyautogui
            time.sleep(5)
            pyautogui.write(password)
            pyautogui.press('enter')
    except Exception as e:
        speak(f"Could not join Zoom meeting. Error: {e}")

def schedule_zoom_meeting():
    """Schedule future Zoom meeting"""
    try:
        webbrowser.open("https://zoom.us/meeting/schedule")
        speak("Opening Zoom meeting scheduler")
    except Exception as e:
        speak(f"Could not open Zoom scheduler. Error: {e}")

# Screen Control Functions
def take_screenshot():
    """Take a screenshot"""
    try:
        screenshot = pyautogui.screenshot()
        # Save with timestamp
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        screenshot.save(filename)
        speak(f"Screenshot taken and saved as {filename}")
    except Exception as e:
        speak(f"Could not take screenshot. Error: {e}")

def start_screen_recording():
    """Start screen recording"""
    global recording, out
    if not recording:
        try:
            # Get screen size dynamically
            screenshot = pyautogui.screenshot()
            screen_width, screen_height = screenshot.size
            
            # Define the codec and create VideoWriter object
            fourcc = cv2.VideoWriter.fourcc(*'XVID')
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screen_record_{timestamp}.avi"
            
            # Create VideoWriter with actual screen resolution
            out = cv2.VideoWriter(filename, fourcc, 20.0, (screen_width, screen_height))
            
            # Check if VideoWriter was created successfully
            if out is None:
                speak("Failed to initialize video writer. Cannot start screen recording.")
                return
                
            if not hasattr(out, 'isOpened') or not out.isOpened():
                speak("Failed to initialize video writer. Cannot start screen recording.")
                if out is not None:
                    out.release()
                out = None
                return
            
            recording = True
            speak("Screen recording started")
            
            def record_screen():
                global recording, out
                while recording:
                    # Capture screen
                    img = pyautogui.screenshot()
                    frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
                    # Check if out is still valid before writing
                    if out is not None and hasattr(out, 'write'):
                        out.write(frame)
                    else:
                        recording = False
                        break
                # Check if out is still valid before releasing
                if out is not None and hasattr(out, 'release'):
                    out.release()
                    out = None  # Reset out to None after releasing
            
            # Start recording in a separate thread
            thread = threading.Thread(target=record_screen)
            thread.start()
        except Exception as e:
            speak(f"Could not start screen recording. Error: {e}")
            # Ensure recording is stopped if there was an error
            recording = False
            # Clean up VideoWriter if it was created
            if 'out' in globals() and out is not None:
                try:
                    out.release()
                except:
                    pass
                out = None
    else:
        speak("Screen recording is already in progress")

def stop_screen_recording():
    """Stop screen recording"""
    global recording, out
    if recording:
        recording = False
        # Check if out is valid before releasing
        if out is not None:
            try:
                out.release()
            except Exception as e:
                print(f"Error releasing VideoWriter: {e}")
            out = None  # Reset out to None after releasing
        speak("Screen recording stopped")
    else:
        speak("No screen recording is in progress")

def adjust_brightness(command):
    """Adjust screen brightness"""
    if "zyada" in command or "increase" in command:
        speak("Increasing brightness")
        # This is a placeholder - actual brightness control would require additional libraries
        # like wmi or pybrightness on Windows
    elif "kam" in command or "decrease" in command:
        speak("Decreasing brightness")
        # This is a placeholder - actual brightness control would require additional libraries

def control_window(command):
    """Control window minimize/maximize"""
    if "minimize" in command:
        pyautogui.hotkey('win', 'down')
        speak("Window minimized")
    elif "maximize" in command:
        pyautogui.hotkey('win', 'up')
        speak("Window maximized")

# AI Interaction Functions
def ask_chatgpt(question):
    """Ask a question to ChatGPT"""
    try:
        if not client:
            speak("OpenAI API key is not configured or client not initialized. Please add your API key to the .env file.")
            return
        
        # Create a chat completion
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are JARVIS, a helpful AI assistant with a British accent and personality. Respond concisely and helpfully."},
                {"role": "user", "content": question}
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        answer = response.choices[0].message.content.strip() if response.choices[0].message.content else ""
        speak(answer)
        return answer
    except Exception as e:
        error_msg = f"Could not get response from ChatGPT. Error: {str(e)}"
        print(error_msg)
        speak(error_msg)
        return error_msg

def ask_claude(question):
    """Ask a question to Claude (Anthropic)"""
    try:
        if not anthropic_api_key:
            speak("Anthropic API key is not configured. Please add your API key to the .env file.")
            return
        
        url = "https://api.anthropic.com/v1/messages"
        
        headers = {
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
            "x-api-key": str(anthropic_api_key)
        }
        
        data = {
            "model": "claude-3-haiku-20240307",
            "max_tokens": 1024,
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        answer = result['content'][0]['text']
        speak(answer)
        return answer
    except Exception as e:
        error_msg = f"Could not get response from Claude. Error: {str(e)}"
        print(error_msg)
        speak(error_msg)
        return error_msg

# File Management Functions
def create_folder(folder_name):
    """Create a new folder"""
    try:
        os.makedirs(folder_name, exist_ok=True)
        speak(f"Folder {folder_name} created")
    except Exception as e:
        speak(f"Could not create folder. Error: {e}")

def open_file(file_name):
    """Open a specific file"""
    try:
        if os.path.exists(file_name):
            os.startfile(file_name)
            speak(f"Opening {file_name}")
        else:
            speak(f"File {file_name} not found")
    except Exception as e:
        speak(f"Could not open file. Error: {e}")

def copy_file(source, destination):
    """Copy a file from source to destination"""
    try:
        import shutil
        shutil.copy(source, destination)
        speak(f"File copied from {source} to {destination}")
    except Exception as e:
        speak(f"Could not copy file. Error: {e}")

def delete_file(file_name):
    """Delete a file"""
    try:
        os.remove(file_name)
        speak(f"File {file_name} deleted")
    except Exception as e:
        speak(f"Could not delete file. Error: {e}")

# Web Automation Functions
def search_google(query):
    """Search on Google"""
    try:
        webbrowser.open(f"https://www.google.com/search?q={query}")
        speak(f"Searching for {query} on Google")
    except Exception as e:
        speak(f"Could not perform search. Error: {e}")

def play_youtube_video(video_name):
    """Play specific YouTube video"""
    try:
        # Using getattr to avoid linter issues with pywhatkit.playonyt
        playonyt_func = getattr(pywhatkit, 'playonyt')
        playonyt_func(video_name)
        speak(f"Playing {video_name} on YouTube")
    except Exception as e:
        speak(f"Could not play video. Error: {e}")

def send_email(recipient, subject, body):
    """Send email"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = recipient
        msg['Subject'] = subject
        
        # Add body to email
        msg.attach(MIMEText(body, 'plain'))
        
        # Create SMTP session
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        
        # Send email
        text = msg.as_string()
        server.sendmail(EMAIL_ADDRESS, recipient, text)
        server.quit()
        
        speak(f"Email sent to {recipient}")
    except Exception as e:
        speak(f"Could not send email. Error: {e}")

# Wikipedia Search Function
def search_wikipedia(query):
    """Search Wikipedia"""
    try:
        result = wikipedia.summary(query, sentences=2)
        speak(result)
    except wikipedia.exceptions.DisambiguationError as e:
        speak("Multiple results found. Please be more specific.")
    except wikipedia.exceptions.PageError:
        speak("No results found on Wikipedia.")
    except Exception as e:
        speak(f"Could not search Wikipedia. Error: {e}")

# Main JARVIS Function
def jarvis_main():
    # Check if microphone is available
    if not recognizer or not microphone:
        speak("Microphone not available. Please check your audio setup.")
        return
    
    while True:
        command = listen()
        
        if not command:
            continue
            
        # Wake word check
        if "jarvis" in command:
            # Remove "jarvis" from the command and process the rest
            command = command.replace("jarvis", "").strip()
            if not command:  # If command was just "jarvis", listen for next command
                continue
            
        # Check for exit commands
        if "goodbye" in command or "exit" in command or "bye" in command:
            speak("Goodbye sir!")
            break
            
        # Application Control
        elif "whatsapp" in command and ("kholo" in command or "open" in command):
            open_application("whatsapp")
        elif "facebook" in command and ("kholo" in command or "open" in command):
            open_application("facebook")
        elif "chrome" in command and ("kholo" in command or "open" in command):
            open_application("chrome")
        elif "youtube" in command and ("chalao" in command or "play" in command):
            # Extract video name directly from command if possible
            video = command.replace("youtube", "").replace("chalao", "").replace("play", "").strip()
            if video:
                play_youtube_video(video)
            else:
                play_youtube_video("latest video")
        elif "gmail" in command and ("check" in command or "kholo" in command):
            webbrowser.open("https://mail.google.com")
            speak("Opening Gmail")
        elif "music" in command and ("bajao" in command or "play" in command):
            # Extract music name directly from command if possible
            music = command.replace("music", "").replace("bajao", "").replace("play", "").strip()
            if music:
                play_youtube_video(music)
            else:
                play_youtube_video("music")
        elif "notepad" in command and ("kholo" in command or "open" in command):
            open_application("notepad")
        elif "calculator" in command and ("kholo" in command or "open" in command):
            open_application("calculator")
        elif "spotify" in command and ("kholo" in command or "open" in command):
            open_application("spotify")
        
        # Zoom Meeting Commands
        elif "zoom" in command:
            if "meeting banao" in command or "create meeting" in command:
                create_zoom_meeting()
            elif "join" in command:
                # Try to extract meeting ID from command
                import re
                meeting_id = re.search(r'\d+', command)
                if meeting_id:
                    join_zoom_meeting(meeting_id.group())
                else:
                    webbrowser.open("https://zoom.us/wc/join/")
            elif "schedule" in command:
                schedule_zoom_meeting()
        
        # Computer Control Commands
        elif "computer" in command:
            if "on karo" in command:
                speak("Computer is already on sir!")
            elif "band karo" in command or "shutdown" in command:
                control_computer("shutdown")
            elif "restart karo" in command:
                control_computer("restart")
            elif "sleep" in command:
                control_computer("sleep")
        
        # Screen Control Commands
        elif "screenshot" in command and ("lena" in command or "le lo" in command):
            take_screenshot()
        elif "screen record" in command:
            if "start" in command or "karo" in command:
                start_screen_recording()
            elif "stop" in command or "band" in command:
                stop_screen_recording()
        elif "brightness" in command:
            adjust_brightness(command)
        elif "window" in command:
            control_window(command)
        
        # File Management Commands
        elif "folder banao" in command:
            # Try to extract folder name from command
            folder_name = command.replace("folder", "").replace("banao", "").strip()
            if folder_name:
                create_folder(folder_name)
        elif "file kholo" in command:
            # Try to extract file name from command
            file_name = command.replace("file", "").replace("kholo", "").strip()
            if file_name:
                open_file(file_name)
        elif "file copy karo" in command:
            speak("Command not complete. Please specify source and destination.")
        elif "delete karo" in command:
            # Try to extract file name from command
            file_name = command.replace("delete", "").replace("karo", "").strip()
            if file_name:
                delete_file(file_name)
        
        # Web Automation Commands
        elif "search" in command:
            # Extract query directly from command
            query = command.replace("search", "").strip()
            if query:
                search_google(query)
        elif "wikipedia" in command:
            # Extract query directly from command
            query = command.replace("wikipedia", "").strip()
            if query:
                search_wikipedia(query)
        elif "send email" in command:
            speak("Command not complete. Please use full email sending process.")
        
        # AI Interaction Commands
        elif "ask jarvis" in command or "jarvis what" in command or "jarvis how" in command:
            # Extract the question part
            if "ask jarvis" in command:
                question = command.replace("ask jarvis", "").strip()
            else:
                question = command.replace("jarvis", "").strip()
            
            if question:
                ask_chatgpt(question)
        
        # Default response
        else:
            speak("I'm sorry, I didn't understand that command. Please try again.")

if __name__ == "__main__":
    jarvis_main()