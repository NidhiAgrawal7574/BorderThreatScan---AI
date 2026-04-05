from gemini_agent import get_ai_explanation

test_inputs = {'location_zone': 'Zone_A', 'group_size': 10, 'movement_speed': 12, 'weather_condition': 'foggy'}
ans, source = get_ai_explanation(test_inputs, "HIGH", 95, [])
print(f"Source: {source}\nResponse: {ans}")