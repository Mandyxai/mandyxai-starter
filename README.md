# MANDY X AI — Quickstart & Latency Benchmark

Official starter examples and live SSE streaming benchmark script for **[MANDY X AI](https://mandyxai.com)** — a unified OpenAI-compatible AI API gateway operated by **Tizora Mandyxai LLC** (Washington, USA).

* **Managed Open-Weight Models:** Pay-as-you-go access to DeepSeek V4.1 (Flash/Pro), Gemma 4 31B, and Qwen3 Next 80B on US enterprise infrastructure.
* **0% Markup BYOK:** Bring your own Anthropic, OpenAI, or Google keys (encrypted at rest with AES-256-GCM) for unified routing, streaming, and usage logs without middleman markups.
* **Free Trial:** New accounts include **$0.20 in free credits** (no credit card required).

*Note: Managed model prices are per 1M tokens and may be adjusted if upstream providers change their rates. We will update our pricing page before any change takes effect.*

---

## 1. Quickstart (Python / OpenAI SDK)

Install the official OpenAI SDK and set your API key:

    pip install -r requirements.txt
    export MANDYXAI_API_KEY="sk-mandyxai-your-api-key"

Run a quick completion request:

    import os
    from openai import OpenAI

    client = OpenAI(
        base_url="https://mandyxai.com/api/v1",
        api_key=os.environ["MANDYXAI_API_KEY"],
    )

    response = client.chat.completions.create(
        model="deepseek/deepseek-v4.1-flash",
        messages=[{"role": "user", "content": "Hello from MANDY X AI!"}],
    )

    print(response.choices[0].message.content)

---

## 2. Live Streaming TTFT & Throughput Benchmark

Run `benchmark.py` to measure real-world **TTFT (Time to First Token)**, total latency, and output speed (`tok/s`) from your own region:

    python benchmark.py

By default, `benchmark.py` tests all 4 managed open-weight models using your `$0.20` free trial credits (zero provider keys required). If you have added your own Anthropic, OpenAI, or Google keys in the Dashboard, set `INCLUDE_BYOK = True` in `benchmark.py` to benchmark all 7 models.

---

## Links & Support

* **Console & Free API Key:** https://mandyxai.com
* **Pricing:** https://mandyxai.com
* **API Documentation:** https://mandyxai.com
* **Live System Status:** https://betteruptime.com
* **Support:** mandy@mandyxai.com
