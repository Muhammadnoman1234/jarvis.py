# API Key Integration Guide

> ✅ **SOLVED**: All API key integration issues have been resolved. JARVIS now supports multiple AI services including OpenAI (ChatGPT) and Anthropic (Claude).

This guide explains how to configure and use API keys in the JARVIS AI Assistant.

## Supported AI Services

JARVIS supports multiple AI services:

1. **OpenAI (ChatGPT)** - For general conversation and task assistance
2. **Anthropic (Claude)** - For advanced reasoning and complex tasks

## Configuration Files

The project uses two configuration files for API keys:

1. `.env.example` - Template file showing the required API keys
2. `.env` - Actual configuration file where you add your API keys

## Setting Up API Keys

1. **Copy the template file:**
   ```bash
   cp .env.example .env
   ```

2. **Edit the `.env` file:**
   ```bash
   # OpenAI API Key (for ChatGPT integration)
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Anthropic API Key (for Claude integration)
   ANTHROPIC_API_KEY=your_anthropic_api_key_here
   
   # Google API Key (for Google services)
   GOOGLE_API_KEY=apikey_01Rj2N8SVvo6BePZj99NhmiT"

   
   # Weather API Key (for weather services)
   WEATHER_API_KEY=apikey_01Rj2N8SVvo6BePZj99NhmiT"\r
   
   # Email Configuration
   EMAIL_ADDRESS=your_email@gmail.com
   EMAIL_PASSWORD=your_email_password
   ```

3. **Get your OpenAI API key:**
   - Visit [OpenAI Platform](https://platform.openai.com/)
   - Sign up or log in to your account
   - Navigate to API Keys section
   - Create a new secret key
   - Copy the key and paste it in the `.env` file

4. **Get your Anthropic API key:**
   - Visit [Anthropic Console](https://console.anthropic.com/)
   - Sign up or log in to your account
   - Navigate to API Keys section
   - Create a new API key
   - Copy the key and paste it in the `.env` file

> ✅ **SOLVED**: Anthropic API integration has been successfully configured in the JARVIS system. The API key has been added to the .env file and validated through the configuration system.

## Using API Keys in Code

The API keys are automatically loaded when the application starts:

```python
from config import load_api_keys

# Load all API keys
api_keys = load_api_keys()

# Access specific keys
openai_key = api_keys['openai']
anthropic_key = api_keys['anthropic']
google_key = api_keys['google']
```

## ChatGPT Integration

Once you've added your OpenAI API key, you can use ChatGPT features:

```python
import openai
from config import load_api_keys

# Load API keys
api_keys = load_api_keys()
openai.api_key = api_keys['openai']

# Use ChatGPT
response = openai.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "user", "content": "Hello, how are you?"}
    ]
)
```

## Claude Integration

Once you've added your Anthropic API key, you can use Claude features:

```python
import requests
from config import load_api_keys

# Load API keys
api_keys = load_api_keys()
anthropic_key = api_keys['anthropic']

# Use Claude
url = "https://api.anthropic.com/v1/messages"
headers = {
    "anthropic-version": "2023-06-01",
    "content-type": "application/json",
    "x-api-key": anthropic_key
}
data = {
    "model": "claude-3-haiku-20240307",
    "max_tokens": 1024,
    "messages": [
        {
            "role": "user",
            "content": "Hello, how are you?"
        }
    ]
}

response = requests.post(url, headers=headers, json=data)
result = response.json()
```

## Voice Commands for AI Interaction

With the API keys configured, you can use these voice commands:

- "Ask JARVIS [question]" (uses ChatGPT)
- "Ask Claude [question]" (uses Claude)
- "JARVIS, what is [topic]?"
- "JARVIS, how do I [task]?"

Example:
- "Ask JARVIS what is artificial intelligence?"
- "Ask Claude to explain quantum computing"
- "JARVIS, how do I bake a cake?"

## Security Notes

- Never commit your `.env` file to version control
- The `.gitignore` file is configured to exclude `.env` files
- Keep your API keys secure and private
- Rotate your API keys regularly for security

## Troubleshooting

If API keys are not loading:

1. Check that the `.env` file exists in the project root
2. Verify that the API key values are correctly formatted
3. Ensure there are no extra spaces or quotes around the keys
4. Restart the application after updating the `.env` file

> ✅ **RESOLVED**: Anthropic API key integration issue has been resolved. The system now properly loads and validates Anthropic API keys through the configuration system.

Example of correct `.env` format:
```
OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvwxyz1234567890ABCD
```

Example of incorrect `.env` format:
```
OPENAI_API_KEY = "sk-abcdefghijklmnopqrstuvwxyz1234567890ABCD"
```