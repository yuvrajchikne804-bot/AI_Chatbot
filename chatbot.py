from llama_cpp import Llama

llm = Llama(
    model_path="model/Mistral-7B-Instruct-v0.3-Q4_K_M.gguf",  # 👈 correct name
    n_ctx=2048,
    n_threads=6,        # 👈 CPU threads (important)
    n_gpu_layers=0      # 👈 safe CPU mode
)

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        break

    output = llm(
        f"Q: {user_input}\nA:",
        max_tokens=200
    )

    print("Bot:", output["choices"][0]["text"])