import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found. Check your .env file.")

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

# Model configuration
MODEL_NAME = "gemini-3.5-flash-lite"


def generate_response(
    prompt,
    chat_history=None,
    system_instruction="You are a helpful and friendly AI assistant.",
    temperature=0.7,
    max_output_tokens=1024
):
    """
    Generate an AI response using Gemini API.
    Supports conversation history and custom instructions.
    """

    try:
        # Prepare conversation history
        contents = []

        if chat_history:
            for message in chat_history:
                role = message.get("role")

                # Convert assistant role to Gemini model role
                if role == "assistant":
                    role = "model"

                if role in ["user", "model"]:
                    contents.append({
                        "role": role,
                        "parts": [{"text": message["content"]}]
                    })

        # Add current user message
        contents.append({
            "role": "user",
            "parts": [{"text": prompt}]
        })

        # Configure model parameters
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=temperature,
            max_output_tokens=max_output_tokens
        )

        # Generate response
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=config
        )

        # Extract AI response
        answer = response.text

        if not answer:
            return {
                "success": False,
                "response": "The AI returned an empty response.",
                "usage": {}
            }

        # Track token usage
        usage = {
            "prompt_tokens": 0,
            "response_tokens": 0,
            "total_tokens": 0
        }

        if response.usage_metadata:
            usage = {
                "prompt_tokens": response.usage_metadata.prompt_token_count or 0,
                "response_tokens": response.usage_metadata.candidates_token_count or 0,
                "total_tokens": response.usage_metadata.total_token_count or 0
            }

        return {
            "success": True,
            "response": answer,
            "usage": usage
        }

    except APIError as error:
        return {
            "success": False,
            "response": f"Gemini API Error: {error}",
            "usage": {}
        }

    except Exception as error:
        return {
            "success": False,
            "response": f"Unexpected Error: {error}",
            "usage": {}
        }