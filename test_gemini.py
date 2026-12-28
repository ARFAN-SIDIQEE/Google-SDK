
import os
from dotenv import load_dotenv
from google import genai

load_dotenv(override=True)

import os

api_key = os.environ["GOOGLE_API_KEY"]

models_to_test = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
]

for model in models_to_test:
    print(f"\nTesting: {model}")

    try:
        response = client.models.generate_content(
            model=model,
            contents="Reply with exactly: Gemini is working."
        )

        print("SUCCESS:", response.text)

    except Exception as e:
        print("FAILED:", type(e).__name__)
        print(str(e))
