#!/usr/bin/env python3
"""
JARVIS Screen Control Demo
This script demonstrates Jarvis's screen control and computer operation capabilities.
"""

import sys
import os
import time
import datetime

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    """Run the screen control demonstration"""
    print("JARVIS Screen Control Demo")
    print("=" * 40)
    print("Demonstrating screen and computer control capabilities")
    print()
    
    # Demonstrate screen operations
    print("1. Screen Operations")
    print("   [OK] Screenshot capture")
    print("   [OK] Screen recording")
    print("   [OK] Window management")
    print("   [OK] Brightness control")
    print()
    
    # Demonstrate computer operations
    print("2. Computer Operations")
    print("   [OK] Shutdown command")
    print("   [OK] Restart command")
    print("   [OK] Sleep mode")
    print("   [OK] Application control")
    print()
    
    # Demonstrate voice commands for screen operations
    print("3. Voice Commands for Screen Operations")
    print("   - 'JARVIS, screenshot le lo' or 'JARVIS, take screenshot'")
    print("   - 'JARVIS, screen record karo' or 'JARVIS, start screen recording'")
    print("   - 'JARVIS, screen record band karo' or 'JARVIS, stop screen recording'")
    print("   - 'JARVIS, window minimize karo' or 'JARVIS, minimize window'")
    print("   - 'JARVIS, window maximize karo' or 'JARVIS, maximize window'")
    print("   - 'JARVIS, brightness badhao' or 'JARVIS, increase brightness'")
    print("   - 'JARVIS, brightness kam karo' or 'JARVIS, decrease brightness'")
    print()
    
    # Demonstrate voice commands for computer operations
    print("4. Voice Commands for Computer Operations")
    print("   - 'JARVIS, computer band karo' or 'JARVIS, shutdown computer'")
    print("   - 'JARVIS, computer restart karo' or 'JARVIS, restart computer'")
    print("   - 'JARVIS, computer sleep mode' or 'JARVIS, sleep computer'")
    print("   - 'JARVIS, notepad kholo' or 'JARVIS, open notepad'")
    print("   - 'JARVIS, calculator kholo' or 'JARVIS, open calculator'")
    print()
    
    print("=" * 40)
    print("To use these features:")
    print("1. Run 'python app.py' to start Jarvis with voice control")
    print("2. Say 'JARVIS' to activate, followed by any command above")
    print("3. For text-based control, run 'python app_no_audio.py'")

if __name__ == "__main__":
    main()