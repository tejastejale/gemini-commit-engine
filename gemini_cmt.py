import subprocess
import sys
import os
import requests

# ------------------------------------------------------------
# CONFIG
# ------------------------------------------------------------
GEMINI_API_KEY = "<your_gemini_api_key_here>"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

PROMPT_BASE = """
You will receive a Git diff.
Your task is to generate a clean, formal, single-line commit message that accurately summarizes the changes.

Guidelines:
- Write a professional, concise commit message.
- Include start words like "Feat", "Fix", "Add", "Update", "Remove", "Refactor", etc. with colon.
- Make the statement past tense like "Added", "Fixed", "Updated", etc.
- Focus ONLY on what the diff actually changes.
- Do NOT guess missing context.
- Do NOT include explanations, markdown, quotes, code blocks, or extra text.
- Do NOT start with words like "Commit message:" or "Summary:"
- Maximum length: 500 words (but keep it as short as good commit messages normally are).
- Output ONLY the commit message, nothing else.
"""


# ------------------------------------------------------------
# FUNCTION TO CALL GEMINI
# ------------------------------------------------------------
def get_commit_message(diff_text):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

    payload = {
        "contents": [
            {"parts": [{"text": PROMPT_BASE}]},
            {"parts": [{"text": diff_text}]}
        ]
    }

    try:
        response = requests.post(
            url,
            params={"key": GEMINI_API_KEY},
            json=payload,
            timeout=30
        )
    except requests.exceptions.Timeout:
        print("[ERROR] Gemini API timed out. Try again later.")
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("[ERROR] No internet connection or API unreachable.")
        sys.exit(1)
    except Exception as e:
        print("[ERROR] Unexpected exception:", str(e))
        sys.exit(1)

    # Parse JSON safely
    try:
        res = response.json()
    except ValueError:
        print("[ERROR] Invalid JSON returned by Gemini API:")
        print(response.text)
        sys.exit(1)

    # Check if API returned an error
    if "error" in res:
        print("[GEMINI API ERROR]")
        print("Code:", res["error"].get("code"))
        print("Message:", res["error"].get("message"))
        sys.exit(1)

    # Safety check: ensure response structure exists
    try:
        output = res["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        print("[ERROR] Gemini response structure is invalid or empty.")
        print("Full response:", res)
        sys.exit(1)

    # Final sanitization: remove quotes, stray whitespace
    output = output.strip().strip('"').strip("'")

    return output



# ------------------------------------------------------------
# MAIN FLOW
# ------------------------------------------------------------
def main():
    # Get the path from which cmt is run
    original_path = os.getcwd()

    print(f"[INFO] Running from: {original_path}")

    # Run git diff in the ORIGINAL folder
    process = subprocess.Popen(
        ["git", "diff"],
        cwd=original_path,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    diff_output, err = process.communicate()

    if err:
        print("[ERROR] Git diff error:", err)
        return

    if not diff_output.strip():
        print("[INFO] No changes found in git diff.")
        return

    print("[INFO] Sending diff to Gemini...")
    commit_message = get_commit_message(diff_output)

    print("\n----------------------------------------")
    print("Generated Commit Message:")
    print("----------------------------------------")
    print(commit_message)
    print("----------------------------------------\n")

    # Prepare commit command (do NOT execute)
    print("Your commit command is ready:")
    print(f'git commit -m "{commit_message}"')
    print("\n(You can copy/paste and press Enter manually.)")


if __name__ == "__main__":
    main()
