import ollama

def get_ai_explanation(inputs, prediction, confidence, last_5):
    """
    Connects to local Ollama (Gemma 3:1b) to explain the threat.
    """
    # 1. Format the 'last_5' history for context
    history_text = ""
    if last_5:
        history_text = "\nRecent History in this area:\n"
        for h in last_5:
            # Adjust these indices based on your database.py return values
            history_text += f"- Time: {h[2]}, Zone: {h[7]}, Threat: {h[10]}\n"

    # 2. Construct the Tactical Prompt
    prompt = f"""
    SYSTEM: You are a Strategic Border Defense AI.
    INCIDENT DETAILS:
    - Detected Threat: {prediction} ({confidence}% confidence)
    - Sector: {inputs['location_zone']}
    - Group Size: {inputs['group_size']}
    - Speed: {inputs['movement_speed']} km/h
    - Weather: {inputs['weather_condition']}
    {history_text}

    TASK:
    1. Explain WHY this was marked as {prediction}.
    2. Provide 3 specific tactical recommendations for the patrol team.
    Keep it concise and professional.
    """

    try:
        # Use your specific model name: gemma3:1b
        response = ollama.chat(model='gemma3:1b', messages=[
            {'role': 'user', 'content': prompt},
        ])
        return response['message']['content'], "ollama"
    except Exception as e:
        return f"AI Agent Error: {str(e)}. (Ensure Ollama is running)", "error"