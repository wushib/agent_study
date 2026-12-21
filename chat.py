
import os
import json

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()
MODEL = os.environ["MODEL_NAME"]

messages = [
    {
        "role": "system",
        "content": "你是一个数学助手，请简洁回答。"
    }
]


def generate(messages):
    print("\n===== API Request =====")
    print(json.dumps(messages, ensure_ascii=False, indent=2))

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages
    )

    print("\n===== API Response =====")
    print(response.model_dump_json(indent=2))

    return response.choices[0].message.content


def run():
    while True:
        task = input("\nUser: ")

        if task == "exit":
            break

        messages.append({
            "role": "user",
            "content": task
        })

        answer = generate(messages)

        messages.append({
            "role": "assistant",
            "content": answer
        })

        print(f"\nAssistant: {answer}")


if __name__ == "__main__":
    run()
