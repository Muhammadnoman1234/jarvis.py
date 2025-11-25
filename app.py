def get_command():
    """Get command from user input with enhanced conversational features"""
    try:
        # Add a more natural prompt
        command = input("You: ")
        # Add some natural language processing for better interaction
        if command.strip():
            print(f"Processing: {command}")
        # Try to convert to string and call lower()
        return str(command).lower()
    except Exception as e:
        # Fallback for any other type
        print(f"Error getting command: {e}")
        command = ""
        return str(command).lower()