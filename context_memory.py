import json
import urllib.request
from pathlib import Path


# Configuration
MODEL_NAME = "llama3.2:1b"
OLLAMA_URL = "http://localhost:11434/api/generate"

MAX_CONTEXT_TOKENS = 3000
MAX_RECENT_MESSAGES = 10

BASE_DIR = Path(__file__).parent
MEMORY_FILE = BASE_DIR / "context_memory.json"


class ContextMemoryManager:

    def __init__(self):
        self.messages = []
        self.summary = ""

        self.load_memory()

    def estimate_tokens(self, text):
        """Approximate token count."""
        return max(1, len(text) // 4)

    def load_memory(self):
        """Load previously saved memory."""

        if MEMORY_FILE.exists():
            try:
                with open(MEMORY_FILE, "r", encoding="utf-8") as file:
                    data = json.load(file)

                self.messages = data.get("messages", [])
                self.summary = data.get("summary", "")

                print("Previous memory loaded successfully.")

            except (json.JSONDecodeError, OSError):
                print("Could not load previous memory.")
                self.messages = []
                self.summary = ""

    def save_memory(self):
        """Save memory to JSON file."""

        data = {
            "summary": self.summary,
            "messages": self.messages
        }

        with open(MEMORY_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def add_message(self, role, content):
        """Add new information to memory."""

        self.messages.append({
            "role": role,
            "content": content
        })

        self.manage_memory()
        self.save_memory()

    def summarize_old_memory(self, old_messages):

        old_text = "\n".join(
            f"{item['role']}: {item['content']}"
            for item in old_messages
        )

        prompt = f"""
Summarize the following scientific research conversation.

Preserve:
1. Important research findings.
2. Hypotheses and experiment details.
3. Errors and solutions.
4. Important numerical results.
5. Decisions and pending tasks.

Previous summary:
{self.summary}

New information:
{old_text}

Return a concise summary.
"""

        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        }

        try:
            request = urllib.request.Request(
                OLLAMA_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )

            with urllib.request.urlopen(
                request, timeout=120
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            return result.get("response", "").strip()

        except Exception as error:
            print("Summarization unavailable:", error)

            # Safe fallback: retain recent information.
            return old_text[-2000:]

    def manage_memory(self):
        """Control context size and summarize old messages."""

        total_tokens = self.estimate_tokens(
            self.summary
        )

        total_tokens += sum(
            self.estimate_tokens(item["content"])
            for item in self.messages
        )

        if (
            total_tokens > MAX_CONTEXT_TOKENS
            or len(self.messages) > MAX_RECENT_MESSAGES
        ):

            print("\nContext limit reached.")
            print("Summarizing older information...")

            old_messages = self.messages[:-5]

            if old_messages:
                self.summary = self.summarize_old_memory(
                    old_messages
                )

                self.messages = self.messages[-5:]

                print("Old context summarized successfully.")

    def get_context(self):

        recent_text = "\n".join(
            f"{item['role']}: {item['content']}"
            for item in self.messages
        )

        return f"""
IMPORTANT RESEARCH MEMORY:

{self.summary}

RECENT CONVERSATION:

{recent_text}
"""

    def clear_memory(self):

        self.messages = []
        self.summary = ""

        if MEMORY_FILE.exists():
            MEMORY_FILE.unlink()

        print("Memory cleared successfully.")


if __name__ == "__main__":

    memory = ContextMemoryManager()

    memory.add_message(
        "Researcher",
        "Our project uses RAG with FAISS and Ollama."
    )

    memory.add_message(
        "Agent",
        "The research pipeline successfully executed."
    )

    memory.add_message(
        "Researcher",
        "The statistical critic reported an inconclusive result."
    )

    print("\n===== SAVED RESEARCH CONTEXT =====")
    print(memory.get_context())

    print("\n===== MEMORY STATUS =====")
    print("Messages:", len(memory.messages))
    print(
        "Estimated Tokens:",
        memory.estimate_tokens(memory.get_context())
    )

    print("\nContext Memory Management Completed!")