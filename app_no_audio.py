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
from typing import Callable, Any, Optional  # Added for type hinting
from AppOpener import open as app_open, close as app_close
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import load_api_keys
import openai
from dotenv import load_dotenv
import json
import urllib.parse
import re

# Explicitly type the app_open function to resolve Pyright warnings
app_open: Callable[..., None]
app_close: Callable[..., None]

# Import the language configuration
from language_config import get_speech_languages, set_tts_language, get_language_config

# Load environment variables
load_dotenv()

# Load API keys
try:
    api_keys = load_api_keys()
    # Use lowercase variable names to avoid redefining constants
    openai_api_key = api_keys['openai'] if isinstance(api_keys['openai'], str) else ""
    anthropic_api_key = api_keys['anthropic'] if isinstance(api_keys['anthropic'], str) else ""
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
        print("Please check your OPENAI_API_KEY in the .env file")
        print("Get a valid API key from: https://platform.openai.com/")
else:
    print("OpenAI API key not found in .env file")
    print("To use chatbot features, please add your API key to .env file")
    print("Get a key from: https://platform.openai.com/")

# Extended language support for both speech recognition and TTS
LANGUAGE_CONFIG = {
    # Speech recognition language codes
    'speech_languages': [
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
        'fil-PH',  # Filipino (Philippines)
        'en-GB',  # English (United Kingdom)
        'en-AU',  # English (Australia)
        'en-CA',  # English (Canada)
        'es-US',  # Spanish (United States)
        'fr-CA',  # French (Canada)
        'pt-PT',  # Portuguese (Portugal)
        'zh-TW',  # Chinese (Traditional, Taiwan)
        'ar-EG',  # Arabic (Egypt)
        'sv-SE',  # Swedish (Sweden)
        'da-DK',  # Danish (Denmark)
        'no-NO',  # Norwegian (Norway)
        'fi-FI',  # Finnish (Finland)
        'pl-PL',  # Polish (Poland)
        'ne-NP',  # Nepali (Nepal)
        'si-LK',  # Sinhala (Sri Lanka)
        'my-MM',  # Burmese (Myanmar)
        'km-KH',  # Khmer (Cambodia)
        'lo-LA',  # Lao (Laos)
        'mn-MN',  # Mongolian (Mongolia)
        'ka-GE',  # Georgian (Georgia)
        'am-ET',  # Amharic (Ethiopia)
        'sw-KE',  # Swahili (Kenya)
        'zu-ZA',  # Zulu (South Africa)
        'af-ZA',  # Afrikaans (South Africa)
        'xh-ZA',  # Xhosa (South Africa)
        'ro-RO',  # Romanian (Romania)
        'hu-HU',  # Hungarian (Hungary)
        'cs-CZ',  # Czech (Czech Republic)
        'el-GR',  # Greek (Greece)
        'he-IL',  # Hebrew (Israel)
        'uk-UA',  # Ukrainian (Ukraine)
        'bg-BG',  # Bulgarian (Bulgaria)
        'hr-HR',  # Croatian (Croatia)
        'sr-RS',  # Serbian (Serbia)
        'sk-SK',  # Slovak (Slovakia)
        'sl-SI',  # Slovenian (Slovenia)
        'lt-LT',  # Lithuanian (Lithuania)
        'lv-LV',  # Latvian (Latvia)
        'et-EE',  # Estonian (Estonia)
        'is-IS',  # Icelandic (Iceland)
        'mt-MT',  # Maltese (Malta)
        'cy-GB',  # Welsh (United Kingdom)
        'ga-IE',  # Irish (Ireland)
        'sq-AL',  # Albanian (Albania)
        'mk-MK',  # Macedonian (North Macedonia)
        'bs-BA',  # Bosnian (Bosnia and Herzegovina)
        'hy-AM',  # Armenian (Armenia)
        'az-AZ',  # Azerbaijani (Azerbaijan)
        'ka-GE',  # Georgian (Georgia)
        'kk-KZ',  # Kazakh (Kazakhstan)
        'uz-UZ',  # Uzbek (Uzbekistan)
        'tk-TM',  # Turkmen (Turkmenistan)
        'ky-KG',  # Kyrgyz (Kyrgyzstan)
        'tg-TJ',  # Tajik (Tajikistan)
        'ps-AF',  # Pashto (Afghanistan)
        'fa-IR',  # Persian (Iran)
        'ku-TR',  # Kurdish (Turkey)
        'sd-PK',  # Sindhi (Pakistan)
        'dv-MV',  # Divehi (Maldives)
        'ti-ET',  # Tigrinya (Ethiopia)
        'so-SO',  # Somali (Somalia)
        'om-ET',  # Oromo (Ethiopia)
        'ha-NG',  # Hausa (Nigeria)
        'yo-NG',  # Yoruba (Nigeria)
        'ig-NG',  # Igbo (Nigeria)
        'mg-MG',  # Malagasy (Madagascar)
        'st-ZA',  # Southern Sotho (South Africa)
        'tn-ZA',  # Tswana (South Africa)
        'ts-ZA',  # Tsonga (South Africa)
        'ss-ZA',  # Swati (South Africa)
        've-ZA',  # Venda (South Africa)
        'nr-ZA',  # Southern Ndebele (South Africa)
        'ak-GH',  # Akan (Ghana)
        'bm-ML',  # Bambara (Mali)
        'ff-SN',  # Fulah (Senegal)
        'ln-CD',  # Lingala (Congo)
        'kg-CG',  # Kongo (Congo)
        'ki-KE',  # Kikuyu (Kenya)
        'lu-CD',  # Luba-Katanga (Congo)
        'lg-UG',  # Ganda (Uganda)
        'ny-MW',  # Chichewa (Malawi)
        'nd-ZW',  # North Ndebele (Zimbabwe)
        'sn-ZW',  # Shona (Zimbabwe)
        'rw-RW',  # Kinyarwanda (Rwanda)
        'to-TO',  # Tonga (Tonga)
        'sm-WS',  # Samoan (Samoa)
        'mi-NZ',  # Maori (New Zealand)
        'fj-FJ',  # Fijian (Fiji)
        'ty-PF',  # Tahitian (French Polynesia)
        'na-NR',  # Nauru (Nauru)
        'mh-MH',  # Marshallese (Marshall Islands)
        'kl-GL',  # Kalaallisut (Greenland)
        'iu-CA',  # Inuktitut (Canada)
        'cr-CA',  # Cree (Canada)
        'oj-CA',  # Ojibwa (Canada)
        'wo-SN',  # Wolof (Senegal)
        'bm-ML',  # Bambara (Mali)
        'ff-SN',  # Fulah (Senegal)
        'ln-CD',  # Lingala (Congo)
        'kg-CG',  # Kongo (Congo)
        'ki-KE',  # Kikuyu (Kenya)
        'lu-CD',  # Luba-Katanga (Congo)
        'lg-UG',  # Ganda (Uganda)
        'ny-MW',  # Chichewa (Malawi)
        'nd-ZW',  # North Ndebele (Zimbabwe)
        'sn-ZW',  # Shona (Zimbabwe)
        'rw-RW',  # Kinyarwanda (Rwanda)
        'to-TO',  # Tonga (Tonga)
        'sm-WS',  # Samoan (Samoa)
        'mi-NZ',  # Maori (New Zealand)
        'fj-FJ',  # Fijian (Fiji)
        'ty-PF',  # Tahitian (French Polynesia)
        'na-NR',  # Nauru (Nauru)
        'mh-MH',  # Marshallese (Marshall Islands)
        'kl-GL',  # Kalaallisut (Greenland)
        'iu-CA',  # Inuktitut (Canada)
        'cr-CA',  # Cree (Canada)
        'oj-CA',  # Ojibwa (Canada)
        'wo-SN',  # Wolof (Senegal)
    ],
    
    # TTS language mappings (voice selection for different languages)
    'tts_languages': {
        'en': 'English',
        'hi': 'Hindi',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'ja': 'Japanese',
        'ko': 'Korean',
        'zh': 'Chinese',
        'ar': 'Arabic',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'it': 'Italian',
        'nl': 'Dutch',
        'tr': 'Turkish',
        'bn': 'Bengali',
        'ta': 'Tamil',
        'te': 'Telugu',
        'mr': 'Marathi',
        'kn': 'Kannada',
        'ml': 'Malayalam',
        'pa': 'Punjabi',
        'gu': 'Gujarati',
        'or': 'Oriya',
        'ur': 'Urdu',
        'th': 'Thai',
        'vi': 'Vietnamese',
        'id': 'Indonesian',
        'ms': 'Malay',
        'fil': 'Filipino',
        'sv': 'Swedish',
        'da': 'Danish',
        'no': 'Norwegian',
        'fi': 'Finnish',
        'pl': 'Polish',
        'ro': 'Romanian',
        'hu': 'Hungarian',
        'cs': 'Czech',
        'el': 'Greek',
        'he': 'Hebrew',
        'uk': 'Ukrainian'
    }
}

# Global variables for screen recording
recording = False
out = None

# Global variables for image display
image_window_open = False
image_display_thread = None

# Email configuration (placeholder - needs to be configured by user)
EMAIL_ADDRESS = "your_email@gmail.com"
EMAIL_PASSWORD = "your_password"

# Initialize voice engine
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

def display_image(image_path):
    """Display an image in a separate window"""
    global image_window_open
    
    try:
        # Check if file exists
        if not os.path.exists(image_path):
            print(f"Image file not found: {image_path}")
            return False
            
        # Read the image
        image = cv2.imread(image_path)
        if image is None:
            print(f"Could not read image: {image_path}")
            return False
            
        # Display the image
        cv2.imshow('JARVIS Image Display', image)
        image_window_open = True
        
        # Wait for a key press or 5 seconds, whichever comes first
        cv2.waitKey(5000)  # Display for 5 seconds
        if image_window_open:
            cv2.destroyWindow('JARVIS Image Display')
            image_window_open = False
            
        return True
    except Exception as e:
        print(f"Error displaying image: {e}")
        if image_window_open:
            cv2.destroyWindow('JARVIS Image Display')
            image_window_open = False
        return False

def show_jarvis_image():
    """Show a default JARVIS image when activated"""
    # Create a simple image with text
    try:
        # Create a black image
        img = np.zeros((400, 600, 3), dtype=np.uint8)
        
        # Add JARVIS text
        cv2.putText(img, 'JARVIS AI ASSISTANT', (50, 100), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(img, 'Activated and Ready', (100, 200), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(img, 'Listening for Commands...', (80, 300), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Display the image
        cv2.imshow('JARVIS Activated', img)
        
        # Wait for 3 seconds
        cv2.waitKey(3000)
        cv2.destroyWindow('JARVIS Activated')
        return True
    except Exception as e:
        print(f"Could not show JARVIS image: {e}")
        return False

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
    # Show JARVIS activation image
    show_jarvis_image()

# Enhanced Application Control Functions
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
        # Uncommented for full functionality
        os.system("shutdown /s /t 1")
    elif "restart" in command or "restart karo" in command:
        speak("Restarting computer")
        # Uncommented for full functionality
        os.system("shutdown /r /t 1")
    elif "sleep" in command or "sleep mode" in command:
        speak("Putting computer to sleep")
        # Uncommented for full functionality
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
def check_ollama_models():
    """Check if Ollama models are available"""
    try:
        import requests
        from config import OLLAMA_API_URL
        response = requests.get(f"{OLLAMA_API_URL}/api/tags")
        if response.status_code == 200:
            models = response.json().get('models', [])
            return [model['name'] for model in models]
    except Exception as e:
        print(f"Error checking Ollama models: {e}")
    return []

def ask_chatgpt_no_audio(question):
    """Ask a question to ChatGPT in no-audio mode"""
    try:
        if not client:
            speak("OpenAI API key is not configured or client not initialized. Please add your API key to the .env file.")
            print("To get an API key, visit: https://platform.openai.com/")
            print("Make sure to add it to your .env file as: OPENAI_API_KEY=your_key_here")
            # Fallback to Ollama when OpenAI is not configured
            return ask_ollama(question)
        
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
        if "401" in str(e):
            print("This usually means your API key is invalid.")
            print("Please get a new API key from: https://platform.openai.com/")
            print("Then update your .env file with the correct key.")
        elif "429" in str(e) or "insufficient_quota" in str(e):
            print("You have exceeded your OpenAI API quota. Switching to local Ollama model as fallback.")
            speak("OpenAI quota exceeded. Switching to local AI model.")
            # Check available Ollama models
            available_models = check_ollama_models()
            print(f"Available Ollama models: {available_models}")
            
            # Try different models in order of preference
            models_to_try = ["llama3.2", "llama3", "llama2"]
            for model in models_to_try:
                if model in available_models or not available_models:
                    # If no models listed, try anyway (model might be pulled on demand)
                    ollama_result = ask_ollama(question, model=model)
                    if "Could not get response from Ollama" not in ollama_result:
                        return ollama_result
            
            # If all Ollama attempts fail, provide a clear message
            speak("I'm sorry, I cannot connect to any AI service at the moment. Please check your OpenAI account or Ollama installation.")
            return "No AI service available"
        speak("Sorry, I'm having trouble connecting to ChatGPT. Please check your API key configuration.")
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
            "x-api-key": anthropic_api_key
        }
        
        data = {
            "model": "claude-3-hauka-20240307",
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

def ask_ollama(question, model="llama2"):
    """Ask a question to Ollama"""
    try:
        # Import here to avoid issues if requests is not available
        import requests
        import json
        
        # Get Ollama configuration
        from config import OLLAMA_API_URL
        
        # Ollama API endpoint for chat
        url = f"{OLLAMA_API_URL}/api/chat"
        
        # Prepare the data for Ollama
        data = {
            "model": model,  # Use provided model or default to llama2
            "messages": [
                {"role": "system", "content": "You are JARVIS, a helpful AI assistant with a British accent and personality. Respond concisely and helpfully."},
                {"role": "user", "content": question}
            ],
            "stream": False
        }
        
        # Make the request to Ollama
        response = requests.post(url, json=data)
        response.raise_for_status()
        
        # Parse the response
        result = response.json()
        answer = result['message']['content'].strip() if 'message' in result and 'content' in result['message'] else ""
        
        speak(answer)
        return answer
    except Exception as e:
        error_msg = f"Could not get response from Ollama. Error: {str(e)}"
        print(error_msg)
        speak("Sorry, I'm having trouble connecting to Ollama. Please check if Ollama is running.")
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

# Enhanced Phone Call Functions
def make_phone_call(phone_number):
    """Make a phone call using the system default dialer"""
    try:
        # Format the phone number for URL scheme
        formatted_number = urllib.parse.quote(phone_number)
        # Use the tel: URL scheme to initiate a call
        os.system(f"start tel:{formatted_number}")
        speak(f"Initiating call to {phone_number}")
    except Exception as e:
        speak(f"Could not initiate call. Error: {e}")

def pack_all_call():
    """Pack all calls - simulate grouping all active calls"""
    speak("Packing all calls. This feature would group all active calls in a real implementation.")

def active_all_groups():
    """Activate all groups - simulate activating all groups"""
    speak("Activating all groups. This feature would activate all groups in a real implementation.")

def make_whatsapp_call(phone_number):
    """Make a WhatsApp call using WhatsApp Web"""
    try:
        # Format the phone number (remove any non-digit characters)
        formatted_number = ''.join(filter(str.isdigit, phone_number))
        
        # Create WhatsApp Web URL with the phone number
        whatsapp_url = f"https://web.whatsapp.com/send?phone={formatted_number}"
        
        # Open the URL in the default browser
        webbrowser.open(whatsapp_url)
        
        speak(f"Opening WhatsApp Web to call {phone_number}. Please click the call button in WhatsApp Web.")
        print("Instructions:")
        print("1. Wait for WhatsApp Web to load completely")
        print("2. Scan the QR code if prompted")
        print("3. Once the chat opens, click the phone icon to initiate the call")
        print("4. If the chat doesn't open automatically, the number may not be registered on WhatsApp")
    except Exception as e:
        speak(f"Could not initiate WhatsApp call. Error: {e}")

def make_direct_whatsapp_call(phone_number):
    """Attempt to make a direct WhatsApp call using the WhatsApp URI scheme"""
    try:
        # Format the phone number (remove any non-digit characters)
        formatted_number = ''.join(filter(str.isdigit, phone_number))
        
        # Try to use WhatsApp URI scheme (may not work on all systems)
        whatsapp_uri = f"whatsapp://send?phone={formatted_number}"
        
        # Try to open with the URI scheme first
        webbrowser.open(whatsapp_uri)
        speak(f"Attempting to make direct WhatsApp call to {phone_number}")
        print("If WhatsApp app didn't open, trying web version...")
        time.sleep(2)
        
    except Exception as e:
        print(f"Direct WhatsApp call failed: {e}")
        # Fallback to web version
        make_whatsapp_call(phone_number)

def make_whatsapp_call_to_contact(contact_name):
    """Make a WhatsApp call to a contact by name"""
    try:
        # Import the contacts module
        from contacts import get_contact_number
        
        # Get the phone number for the contact
        phone_number = get_contact_number(contact_name)
        
        if phone_number:
            # Make the WhatsApp call
            make_whatsapp_call(phone_number)
        else:
            speak(f"Contact '{contact_name}' not found in your contacts. Please add the contact first.")
    except Exception as e:
        speak(f"Could not initiate WhatsApp call to {contact_name}. Error: {e}")

# Enhanced Google and Facebook Functions
def open_google():
    """Open Google in the default web browser"""
    try:
        webbrowser.open("https://www.google.com")
        speak("Opening Google")
    except Exception as e:
        speak(f"Could not open Google. Error: {e}")

def open_facebook():
    """Open Facebook in the default web browser"""
    try:
        webbrowser.open("https://www.facebook.com")
        speak("Opening Facebook")
    except Exception as e:
        speak(f"Could not open Facebook. Error: {e}")

def open_whatsapp():
    """Open WhatsApp with multiple fallback methods"""
    try:
        # Method 1: Try to open using AppOpener
        app_open("WhatsApp", match_closest=True)
        speak("Opening WhatsApp")
        return
    except Exception as e:
        print(f"Failed to open WhatsApp with AppOpener: {e}")
    
    try:
        # Method 2: Try to open using web version
        webbrowser.open("https://web.whatsapp.com")
        speak("Opening WhatsApp Web")
        return
    except Exception as e:
        print(f"Failed to open WhatsApp Web: {e}")
    
    try:
        # Method 3: Try to open using Windows Start command
        os.system("start whatsapp:")
        speak("Opening WhatsApp")
        return
    except Exception as e:
        print(f"Failed to open WhatsApp with system command: {e}")
    
    speak("Could not open WhatsApp with any method")

# Main JARVIS Function
def jarvis_main():
    # Greet the user
    greet()
    
    while True:
        command = get_command()
        
        if not command:
            continue
            
        # Wake word check - process immediately if command contains "jarvis"
        if "jarvis" in command:
            # Show JARVIS activation image
            show_jarvis_image()
            # Remove "jarvis" from the command and process the rest
            command = command.replace("jarvis", "").strip()
            if not command:  # If command was just "jarvis", get next command
                speak("Yes sir, how can I help you?")
                continue
            
        # Check for exit commands
        if "goodbye" in command or "exit" in command or "bye" in command:
            speak("Goodbye sir!")
            break
            
        # Application Control
        elif "whatsapp" in command and ("kholo" in command or "open" in command):
            open_whatsapp()  # Use our enhanced function
        elif "call in whatsapp" in command or "whatsapp call" in command or ("call" in command and "whatsapp" in command) or ("call" in command and "abo" in command) or ("call" in command and "abhi" in command) or "what sapp" in command:
            # Check if we're calling by contact name
            from contacts import get_contact_number
            
            # First, try to extract phone number from command
            phone_match = re.search(r'\d{10,15}', command)
            if phone_match:
                phone_number = phone_match.group()
                make_whatsapp_call(phone_number)
            else:
                # If no phone number, try to find contact name
                contact_names = ["abo", "mom", "dad", "boss"]  # Add more as needed
                contact_found = False
                
                for contact in contact_names:
                    if contact in command:
                        phone_number = get_contact_number(contact)
                        if phone_number:
                            make_whatsapp_call(phone_number)
                            contact_found = True
                            break
                        else:
                            speak(f"Contact '{contact}' not found in your contacts.")
                            contact_found = True
                            break
                
                # If still no contact found, default to calling "abo"
                if not contact_found:
                    phone_number = get_contact_number("abo")
                    if phone_number:
                        make_whatsapp_call(phone_number)
                        speak("Calling ABO as default contact")
                    else:
                        speak("Please specify a contact name or phone number to call in WhatsApp")
        elif "facebook" in command and ("kholo" in command or "open" in command):
            open_facebook()  # Use our enhanced function
        elif "google" in command and ("kholo" in command or "open" in command):
            open_google()  # Use our enhanced function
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
        
        # New Phone Call Commands
        elif "make call" in command:
            # Extract phone number from command
            phone_match = re.search(r'\d{10,15}', command)
            if phone_match:
                phone_number = phone_match.group()
                make_phone_call(phone_number)
            else:
                speak("Please specify a phone number to call")
        elif "pack all call" in command or "pack all calls" in command:
            pack_all_call()
        elif "active all group" in command or "activate all groups" in command:
            active_all_groups()
        
        # Zoom Meeting Commands
        elif "zoom" in command:
            if "meeting banao" in command or "create meeting" in command:
                create_zoom_meeting()
            elif "join" in command:
                # Try to extract meeting ID from command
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
                ask_chatgpt_no_audio(question)
        
        # Image Display Commands
        elif "show image" in command or "display picture" in command:
            # Extract image name from command
            image_name = command.replace("show image", "").replace("display picture", "").strip()
            if image_name:
                # Try to find the image file
                image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
                image_found = False
                
                for ext in image_extensions:
                    image_path = f"{image_name}{ext}"
                    if os.path.exists(image_path):
                        if display_image(image_path):
                            speak(f"Displaying image {image_name}")
                            image_found = True
                            break
                
                if not image_found:
                    speak(f"Could not find image {image_name}")
            else:
                speak("Please specify which image to display")
        
        # Default response
        else:
            speak("I'm sorry, I didn't understand that command. Please try again.")

if __name__ == "__main__":
    jarvis_main()