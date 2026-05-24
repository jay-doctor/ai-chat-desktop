"""
Python fallback implementation of ChatBackend for MVP testing
Uses requests library for Gemini API calls (synchronous, simpler than C++)
Provides same interface as C++ backend for drop-in replacement
"""

import requests
import json
import uuid
import re
from typing import Callable, Optional


class ChatBackend:
    """Python implementation of Gemini streaming backend"""

    def __init__(self, api_key: str, session_id: str = ""):
        """
        Initialize backend with Gemini API key

        Args:
            api_key: Gemini API key
            session_id: Optional session ID (generated if not provided)
        """
        self.api_key = api_key
        self.session_id = session_id or str(uuid.uuid4()) # Generate unique session ID for each ChatBackend instance if not provided
        self.token_callback: Optional[Callable[[str, bool, str], None]] = None
        
        # ========== GEMINI API START ==========
        # Gemini API endpoint with streaming
        self.api_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:streamGenerateContent"
        # ========== GEMINI API END ==========

    def send_message(self, user_message: str) -> None:
        """
        Send a message to Gemini API and stream the response

        Args:
            user_message: The user's message
        """
        if not self.token_callback:
            print("Warning: No token callback registered")
            return

        try:
            # ========== GEMINI API START ==========
            # Gemini API doesn't use Authorization header, key is in URL
            headers = {
                "Content-Type": "application/json",
            }

            # Gemini format for streaming
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": user_message}
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 2048,
                }
            }

            # Add API key as query parameter for Gemini
            url = f"{self.api_url}?key={self.api_key}"
            # ========== GEMINI API END ==========

            response = requests.post(
                url,
                headers=headers,
                json=payload,
                stream=True,
                timeout=60,
            )

            if response.status_code != 200:
                # Try to parse detailed error from Gemini API
                try:
                    error_data = response.json()
                    if "error" in error_data:
                        error_info = error_data["error"]
                        if isinstance(error_info, dict):
                            error_msg = f"API Error: {error_info.get('message', 'Unknown error')}"
                        else:
                            error_msg = f"API Error: {error_info}"
                    else:
                        error_msg = f"HTTP {response.status_code}: {response.text[:500]}"
                except:
                    # Fallback if JSON parsing fails
                    error_msg = f"HTTP {response.status_code}: {response.text[:500]}"
                
                self.token_callback("", True, error_msg)
                return

            # ========== GEMINI API START ==========
            # Process streaming response (Server-Sent Events format for Gemini)
            for line in response.iter_lines():
                if not line:
                    continue

                line = line.decode("utf-8") if isinstance(line, bytes) else line

                # Handle SSE format: "data: {...}"
                if line.startswith("data: "):
                    line = line[6:].strip()
                else:
                    continue

                try:
                    data = json.loads(line)

                    # Extract text from Gemini response structure
                    # Gemini uses: candidates[0].content.parts[0].text
                    if "candidates" in data and len(data["candidates"]) > 0:
                        candidate = data["candidates"][0]
                        if "content" in candidate and "parts" in candidate["content"]:
                            parts = candidate["content"]["parts"]
                            if len(parts) > 0 and "text" in parts[0]:
                                token = parts[0]["text"]
                                self.token_callback(token, False, "")
                    
                    # Check if stream finished (Gemini sends finishReason)
                    if "usageMetadata" in data or data.get("finishReason") == "STOP":
                        self.token_callback("", True, "")
                        break

                except json.JSONDecodeError:
                    # Skip malformed JSON lines
                    continue
            # ========== GEMINI API END ==========

        except requests.exceptions.RequestException as e:
            self.token_callback("", True, f"Request error: {str(e)}")
        except Exception as e:
            self.token_callback("", True, f"Error: {str(e)}")

        # ========== OPENAI API START (DEPRECATED - Kept for reference) ==========
        # This was the old OpenAI implementation
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }

            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": user_message}],
                "temperature": 0.7,
                "max_tokens": 2048,
                "stream": True,
            }

            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=payload,
                stream=True,
                timeout=60,
            )

            if response.status_code != 200:
                error_msg = f"HTTP {response.status_code}: {response.text[:200]}"
                self.token_callback("", True, error_msg)
                return

            # Process streaming response
            for line in response.iter_lines():
                if not line:
                    continue

                line = line.decode("utf-8") if isinstance(line, bytes) else line

                # Handle SSE format
                if line.startswith("data: "):
                    line = line[6:]

                # Check for stream end marker
                if line == "[DONE]":
                    self.token_callback("", True, "")
                    break

                try:
                    data = json.loads(line)

                    # Extract token from response
                    # OpenAI uses: choices[0].delta.content
                    if "choices" in data and len(data["choices"]) > 0:
                        choice = data["choices"][0]
                        if "delta" in choice and "content" in choice["delta"]:
                            token = choice["delta"]["content"]
                            self.token_callback(token, False, "")

                except json.JSONDecodeError:
                    # Skip malformed JSON lines
                    continue

        except requests.exceptions.RequestException as e:
            self.token_callback("", True, f"Request error: {str(e)}")
        except Exception as e:
            self.token_callback("", True, f"Error: {str(e)}")
        """
        # ========== OPENAI API END (DEPRECATED) ==========

    def on_token_received(self, callback: Callable[[str, bool, str], None]) -> None:
        """
        Register callback for token streaming from Gemini API

        Args:
            callback: Function to call with (token, is_complete, error)
                     When token is streamed from Gemini API, this callback is invoked
        """
        self.token_callback = callback

    def get_session_id(self) -> str:
        """Get the session ID for Gemini API communications"""
        return self.session_id
