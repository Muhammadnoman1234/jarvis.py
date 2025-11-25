#!/usr/bin/env python3
"""
JARVIS AI Assistant - No Audio Version
A simplified version that doesn't require PyAudio for systems where it's difficult to install
"""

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
from config import load_api_keys, OPENAI_API_KEY, ANTHROPIC_API_KEY
import openai
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Load API keys
api_keys = load_api_keys()

# Initialize OpenAI client
client = None
if OPENAI_API_KEY:
    client = openai.OpenAI(api_key=OPENAI_API_KEY)

# Initialize voice engine
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)  # Male voice
engine.setProperty('rate', 180)  # Speaking speed

# Global variables for screen recording
recording = False
out = None

# Email configuration (placeholder - needs to be configured by user)
EMAIL_ADDRESS = "mn2441258@gmauil.com"
EMAIL_PASSWORD = "Noman12345678@!#$%"

def speak(text):
    """JARVIS speaking function"""
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

def get_command():
    """Get command from user input instead of voice"""
    command = input("Enter your command: ")
    try:
        # Try to convert to string and call lower()
        return str(command).lower()
    except Exception:
        # Fallback for any other type
        return str(command).lower()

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
    """Open any application"""
    try:
        print(f"Attempting to open {app_name}...")
        app_open(app_name, match_closest=True)
        speak(f"Opening {app_name}")
        print(f"Successfully sent command to open {app_name}")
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
        # Commented out for safety - uncomment only when needed
        # os.system("shutdown /s /t 1")
    elif "restart" in command or "restart karo" in command:
        speak("Restarting computer")
        # Commented out for safety - uncomment only when needed
        # os.system("shutdown /r /t 1")
    elif "sleep" in command or "sleep mode" in command:
        speak("Putting computer to sleep")
        # Commented out for safety - uncomment only when needed
        # os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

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
            # Auto-fill password using pyautogui (this is a simplified approach)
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
            # Define the codec and create VideoWriter object
            fourcc = cv2.VideoWriter.fourcc(*'XVID')
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screen_record_{timestamp}.avi"
            out = cv2.VideoWriter(filename, fourcc, 20.0, (1920, 1080))
            
            # Check if VideoWriter was created successfully
            if out is None or not out.isOpened():
                speak("Failed to initialize video writer. Cannot start screen recording.")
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
                    if out is not None:
                        out.write(frame)
                    else:
                        recording = False
                        break
                # Check if out is still valid before releasing
                if out is not None:
                    out.release()
            
            # Start recording in a separate thread
            thread = threading.Thread(target=record_screen)
            thread.start()
        except Exception as e:
            speak(f"Could not start screen recording. Error: {e}")
            # Ensure recording is stopped if there was an error
            recording = False
    else:
        speak("Screen recording is already in progress")

def stop_screen_recording():
    """Stop screen recording"""
    global recording, out
    if recording:
        recording = False
        # Check if out is valid before releasing
        if out is not None:
            out.release()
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
def ask_chatgpt_no_audio(question):
    """Ask a question to ChatGPT in no-audio mode"""
    try:
        if not OPENAI_API_KEY:
            speak("OpenAI API key is not configured. Please add your API key to the .env file.")
            return
        
        # Create a chat completion
        response = openai.chat.completions.create(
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
        if not ANTHROPIC_API_KEY:
            speak("Anthropic API key is not configured. Please add your API key to the .env file.")
            return
        
        url = "https://api.anthropic.com/v1/messages"
        
        headers = {
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
            "x-api-key": ANTHROPIC_API_KEY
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
    greet()
    
    while True:
        command = get_command()
        
        if not command:
            continue
            
        # Wake word check
        if "jarvis" in command:
            speak("Yes sir, how can I help you?")
            # Remove "jarvis" from the command and process the rest
            command = command.replace("jarvis", "").strip()
            if not command:  # If command was just "jarvis", get next command
                command = get_command()
            
        # Check for exit commands
        if "goodbye" in command or "exit" in command or "bye" in command:
            speak("Goodbye sir! Have a great day!")
            break
            
        # Application Control
        elif "whatsapp" in command and ("kholo" in command or "open" in command):
            open_application("whatsapp")
        elif "chrome" in command and ("kholo" in command or "open" in command):
            open_application("chrome")
        elif "youtube" in command and ("chalao" in command or "play" in command):
            speak("What would you like to watch on YouTube?")
            video = get_command()
            if video:
                play_youtube_video(video)
        elif "gmail" in command and ("check" in command or "kholo" in command):
            webbrowser.open("https://mail.google.com")
            speak("Opening Gmail")
        elif "music" in command and ("bajao" in command or "play" in command):
            speak("What music would you like to play?")
            music = get_command()
            if music:
                play_youtube_video(music)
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
                speak("Please enter the meeting ID")
                meeting_id = input("Meeting ID: ")
                if meeting_id:
                    speak("Please enter the password, if any")
                    password = input("Password (optional): ")
                    join_zoom_meeting(meeting_id, password if password else None)
            elif "schedule" in command:
                schedule_zoom_meeting()
        
        # Computer Control Commands
        elif "computer" in command:
            if "on karo" in command:
                speak("Computer is already on sir!")
            elif "band karo" in command or "shutdown" in command:
                speak("Are you sure you want to shut down the computer? (yes/no)")
                confirmation = get_command()
                if "yes" in confirmation or "haan" in confirmation:
                    control_computer("shutdown")
            elif "restart karo" in command:
                speak("Are you sure you want to restart the computer? (yes/no)")
                confirmation = get_command()
                if "yes" in confirmation or "haan" in confirmation:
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
            speak("What should be the name of the folder?")
            folder_name = get_command()
            if folder_name:
                create_folder(folder_name)
        elif "file kholo" in command:
            speak("Which file would you like to open?")
            file_name = get_command()
            if file_name:
                open_file(file_name)
        elif "file copy karo" in command:
            speak("Which file would you like to copy?")
            source = get_command()
            if source:
                speak("Where would you like to copy it?")
                destination = get_command()
                if destination:
                    copy_file(source, destination)
        elif "delete karo" in command:
            speak("Which file would you like to delete?")
            file_name = get_command()
            if file_name:
                speak(f"Are you sure you want to delete {file_name}? (yes/no)")
                confirmation = get_command()
                if "yes" in confirmation or "haan" in confirmation:
                    delete_file(file_name)
        
        # Web Automation Commands
        elif "search" in command:
            speak("What would you like to search for?")
            query = get_command()
            if query:
                search_google(query)
        elif "wikipedia" in command:
            speak("What would you like to know about?")
            query = get_command()
            if query:
                search_wikipedia(query)
        elif "send email" in command:
            speak("Who is the recipient?")
            recipient = get_command()
            if recipient:
                speak("What is the subject?")
                subject = get_command()
                if subject:
                    speak("What is the message?")
                    body = get_command()
                    if body:
                        send_email(recipient, subject, body)
        
        # AI Interaction Commands
        elif "ask jarvis" in command or "jarvis what" in command or "jarvis how" in command:
            # Extract the question part
            if "ask jarvis" in command:
                question = command.replace("ask jarvis", "").strip()
            else:
                question = command.replace("jarvis", "").strip()
            
            if question:
                speak(f"Asking ChatGPT: {question}")
                ask_chatgpt_no_audio(question)
            else:
                speak("What would you like to ask?")
                question = get_command()
                if question:
                    ask_chatgpt_no_audio(question)
        
        # Default response
        else:
            speak("I'm sorry, I didn't understand that command. Please try again.")

if __name__ == "__main__":
    jarvis_main()