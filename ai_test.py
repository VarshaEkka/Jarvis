from core.brain import ask_ai

question = input("YOU: ")

answer = ask_ai(question)

print("\nJARVIS:", answer)