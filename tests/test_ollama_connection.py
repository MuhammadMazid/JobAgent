from app.ai.ollama_client import OllamaClient


def main():
    client = OllamaClient()

    print("Checking Ollama connection...")

    if client.check_connection():
        print("Ollama connection successful!")

    print(f"Using model: {client.model}")

    print("\nSending test prompt...")

    answer = client.generate(
        prompt="Explain what an AI agent is in three sentences.",
        system="You are a helpful AI assistant."
    )

    print("\nQwen3 response:")
    print(answer)


if __name__ == "__main__":
    main()