#!/usr/bin/env python3

import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import SYSTEM_PROMPT
from functions.call_function import call_function
from functions.get_files_info import available_functions

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


def main():
    is_verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here"')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    user_prompt = " ".join(args)
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    for _ in range(20):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=SYSTEM_PROMPT
                ),
            )

            for candidate in response.candidates:
                messages.append(candidate.content)

            if is_verbose:
                print(f"User prompt: {user_prompt}")
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

            if response.function_calls:
                for function_call_part in response.function_calls:
                    f_call = call_function(
                        function_call_part, verbose=is_verbose
                    )
                    if f_call and f_call.parts:
                        response = f_call.parts[0].function_response.response
                        if is_verbose:
                            print(f"-> {response}")
                        messages.append(types.Content(parts=f_call.parts, role="user"))
                    else:
                        raise Exception(f"Unknown response detected: {f_call}")

            else:
                print(response.text)
                break
        except Exception as e:
            print(e)


if __name__ == "__main__":
    main()
