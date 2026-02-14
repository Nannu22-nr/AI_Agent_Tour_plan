
import google.generativeai as genai

# 🔐 Put your API key here
API_KEY = "AIzaSyAcEUG1ZP1CSoeFt-F1fTa41nlQDGAwoQk"

genai.configure(api_key=API_KEY)

# Load fast free model
model = genai.GenerativeModel("gemini-2.5-flash")

print("🤖 Gemini Chatbot (type 'exit' to stop)\n")

chat = model.start_chat(history=[])

while True:
    user_input = input("You: ")
    
    if user_input.lower() in ["exit", "quit", "stop"]:
        print("Chatbot: Goodbye! 👋")
        break

    response = chat.send_message(user_input)
    print("Chatbot:", response.text)
