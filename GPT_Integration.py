import google.generativeai as genai

genai.configure()

model = genai.GenerativeModel('gemini-1.5-pro')

print("Gemini 1.5 Pro AI Chat - Type 'end' to quit")
print("-" * 40)

while True:
    user_input = input("Enter your prompt for Gemini: ")

    if user_input.lower() == "end":
        print("Goodbye!")
        break

    try:
        response = model.generate_content(user_input)
        print(f"\nGemini: {response.text}\n")
        print("-" * 40)
    except Exception as e:
        print(f"Error: {str(e)}\n")
        print("-" * 40)
