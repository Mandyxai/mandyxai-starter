import os
import time
import statistics
from openai import OpenAI, APIStatusError

# Configure your MANDY X AI API key via environment variable:
# export MANDYXAI_API_KEY="sk-mandyxai-..."
API_KEY = os.getenv("MANDYXAI_API_KEY", "sk-mandyxai-YOUR_KEY_HERE")
BASE_URL = "https://mandyxai.com/api/v1"

# 1. Managed Open-Weight Models (works out-of-the-box with free $0.20 trial credits)
MANAGED_MODELS = [
    "deepseek/deepseek-v4.1-flash",
    "deepseek/deepseek-v4.1-pro",
    "google/gemma-4-31b",
    "qwen/qwen3-next-80b-a3b-instruct",
]

# 2. Optional 0%-Markup BYOK Models (requires adding your own provider keys in Dashboard)
BYOK_MODELS = [
    "anthropic/claude-sonnet-5.5",
    "openai/gpt-5.6",
    "google/gemini-2.5-pro",
]

# Set to True if you have configured Anthropic, OpenAI, and Google BYOK keys in your Dashboard
INCLUDE_BYOK = False
MODELS = MANAGED_MODELS + (BYOK_MODELS if INCLUDE_BYOK else [])

PROMPT = (
    "Explain how an OpenAI-compatible AI API gateway routes streaming SSE "
    "requests with low latency in exactly 4 concise bullet points."
)
RUNS_PER_MODEL = 2
DELAY_SECONDS = 2  # Set to 13 if testing on a brand-new un-topped-up account (5 RPM limit)

def single_run(client: OpenAI, model: str):
    start_time = time.perf_counter()
    first_token_time = None
    output_chars = 0
    exact_tokens = None

    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": PROMPT}],
        max_tokens=220,
        temperature=0.2,
        stream=True,
        stream_options={"include_usage": True},
    )

    for chunk in stream:
        if getattr(chunk, "usage", None) and getattr(chunk.usage, "completion_tokens", None):
            exact_tokens = chunk.usage.completion_tokens

        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        if delta and delta.content:
            if first_token_time is None:
                first_token_time = time.perf_counter()
            output_chars += len(delta.content)

    end_time = time.perf_counter()
    ttft_ms = ((first_token_time or end_time) - start_time) * 1000
    total_ms = (end_time - start_time) * 1000
    tokens = exact_tokens if exact_tokens else max(1, output_chars // 4)
    tps = tokens / max(0.001, (end_time - (first_token_time or start_time)))
    return ttft_ms, total_ms, tps

def main():
    if not API_KEY or API_KEY == "sk-mandyxai-YOUR_KEY_HERE":
        print("Error: Please set MANDYXAI_API_KEY before running.")
        print('Example: export MANDYXAI_API_KEY="sk-mandyxai-..."')
        return

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    print(f"Benchmarking {len(MODELS)} models on {BASE_URL} ({RUNS_PER_MODEL} runs/model)...\n")

    for model in MODELS:
        ttfts, totals, tps_list = [], [], []
        for _ in range(RUNS_PER_MODEL):
            try:
                ttft, total, tps = single_run(client, model)
                ttfts.append(ttft)
                totals.append(total)
                tps_list.append(tps)
            except APIStatusError as e:
                print(f"❌ {model:<34} | HTTP {e.status_code}: {e.message}")
                break
            except Exception as e:
                print(f"❌ {model:<34} | Error: {e}")
                break
            if DELAY_SECONDS > 0:
                time.sleep(DELAY_SECONDS)

        if ttfts:
            print(
                f"✅ {model:<34} | "
                f"Median TTFT: {statistics.median(ttfts):6.0f} ms | "
                f"Total: {statistics.median(totals):6.0f} ms | "
                f"Speed: {statistics.median(tps_list):5.1f} tok/s"
            )

if __name__ == "__main__":
    main()
