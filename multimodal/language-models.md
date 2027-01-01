# Foundation and small language models

This page lists the open-weight text and multimodal language models recorded in this collection as of 2027-01-01, from 0.8B device models to trillion-parameter mixtures of experts, and sorts them by the hardware they need: an 8-core ARM board with 8-16 GB, a laptop, or a GPU. In a voice system the language model is the stage between the recognizer and the speech synthesizer; [tool-calling.md](tool-calling.md) covers how it turns speech into actions.

Labels: *(verified)* read in the source; *(makers' claim)* the makers' own figure; *(independent measurement)* measured by a third party; *(measured on micro-root)* micro-root's own benchmark; *(estimate)* this collection's reasoning, not a measurement.

## What is new since mid-2025

- **Qwen3.5** small models (0.8B, 2B, 4B, 9B) were released on 2026-03-02, after the 397B-A17B flagship on 2026-02-16. All use a hybrid design of three Gated DeltaNet layers then one gated-attention layer, repeated; all have a vision encoder, a 262,144-token native context and the Apache-2.0 licence (verified) [github-qwenlm-qwen3-5](../references/sources.md#github-qwenlm-qwen3-5) [hf-qwen-qwen3-5-0-8b](../references/sources.md#hf-qwen-qwen3-5-0-8b) [hf-qwen-qwen3-5-9b](../references/sources.md#hf-qwen-qwen3-5-9b). Qwen3.6 and Qwen3.8 added no model under 27B, so these are still Qwen's newest small models (verified) [github-qwenlm-qwen3-5](../references/sources.md#github-qwenlm-qwen3-5).
- **Qwen4-35B-A3B** (2026-12-04) is a multimodal MoE with 256 experts, about 3B active parameters per token, about 20B per-layer n-gram embedding parameters and a 1M context (verified) [github-qwenlm-qwen4](../references/sources.md#github-qwenlm-qwen4) [hf-qwen-qwen4-35b-a3b](../references/sources.md#hf-qwen-qwen4-35b-a3b) [hf-blog-qwen4](../references/sources.md#hf-blog-qwen4).
- **Gemma 4** (2026-04-02) moved to Apache 2.0 from the Gemma Terms of Use. Its E2B and E4B edge models take audio natively (verified) [google-blog-gemma-4](../references/sources.md#google-blog-gemma-4).
- **LFM3** (2026-10-27) is six models branched from LFM3-1.7B-Base (verified) [liquid-blog-lfm3](../references/sources.md#liquid-blog-lfm3).
- **Other new releases:** DeepSeek-V4.1-Flash (2026-09-10) [deepseek-news-260910](../references/sources.md#deepseek-news-260910), Kimi K3 (weights 2026-07-27) [thenewstack-kimi-k3](../references/sources.md#thenewstack-kimi-k3) and the Mistral 5 Nano preview (2026-12-17, published as NemoChonk-Nano-95B-A7B-Preview) [hf-mistralai-nemochonk-nano](../references/sources.md#hf-mistralai-nemochonk-nano) [docs-mistral-models-overview](../references/sources.md#docs-mistral-models-overview).
- micro-root runs Qwen3.5 0.8B and 9B from Q4_0 GGUFs through its own Zig decoder with a 2,048-token context (verified) [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme).

## The models

| Model | Parameters | Active (MoE) | Context | Licence | Tool calling | Smallest GGUF in the data |
|---|---:|---:|---:|---|---|---|
| [Qwen3.5-0.8B](../models/qwen3-5-0-8b.md) | 0.8B (0.9B on the Hub with vision) | | 262,144 | Apache-2.0 | `qwen3_coder` parser | Q4_0 507.2 MB (Unsloth) |
| [LFM3-1.7B](../models/lfm3-1-7b.md) | 1.73B | | 262,144 | LFM Open License 1.0 | XML `<tool_call>` blocks | QAD-Q4_0 1,049.6 MB (Liquid AI) |
| [Gemma 3 1B](../models/gemma-3-1b.md) | 1B | | 32,768 | Gemma Terms of Use | not stated | Q4_0 QAT 1,003.5 MB (Google) |
| [Llama 3.2 1B](../models/llama-3-2-1b.md) | 1.23B | | 131,072 | Llama 3.2 Community | `llama3_json` (vLLM) | Q4_K_M 807.7 MB (bartowski) |
| [Llama 3.2 3B](../models/llama-3-2-3b.md) | 3.21B | | 131,072 | Llama 3.2 Community | `llama3_json` (vLLM) | Q4_K_M 2,019.4 MB (bartowski) |
| [SmolLM3-3B](../models/smollm3-3b.md) | 3B | | 65,536 | Apache-2.0 | `xml_tools` or `python_tools` | Q4_K_M 1,915.3 MB (ggml-org) |
| [Phi-4-mini-instruct](../models/phi-4-mini-instruct.md) | 3.8B | | 131,072 | MIT | JSON in the system prompt inside `<\|tool\|>` tokens | Q4_0 2,331.4 MB (bartowski) |
| [Gemma 3 4B](../models/gemma-3-4b.md) | 4B | | 131,072 | Gemma Terms of Use | function calling and structured output, per Google | Q4_0 QAT 3,155.1 MB + 851.3 MB projector (Google) |
| [Qwen3.5-4B](../models/qwen3-5-4b.md) | 4B | | 262,144 | Apache-2.0 | `qwen3_coder` parser | Q4_0 2,583.2 MB (Unsloth) |
| [Gemma 3n E2B](../models/gemma-3n-e2b.md) | about 5B raw, memory like a 2B | | 32,768 | Gemma Terms of Use | not stated | Q8_0 4,788.1 MB (ggml-org) |
| [Gemma 4 E2B](../models/gemma-4-e2b.md) | 5.1B (2.3B effective) | | 131,072 | Apache-2.0 | "native structured tool use", format not given | Q4_0 QAT 3,349.5 MB + 986.8 MB projector (Google) |
| [Gemma 3n E4B](../models/gemma-3n-e4b.md) | about 8B raw, memory like a 4B | | 32,768 | Gemma Terms of Use | not stated | Q8_0 7,353.3 MB (ggml-org) |
| [Gemma 4 E4B](../models/gemma-4-e4b.md) | 8B (4.5B effective) | | 131,072 | Apache-2.0 | as Gemma 4 E2B | Q4_0 QAT 5,154.9 MB + 991.6 MB projector (Google) |
| [Qwen3.5-9B](../models/qwen3-5-9b.md) | 9B (10B on the Hub with vision) | | 262,144 | Apache-2.0 | `qwen3_coder` parser | Q4_0 5,379.4 MB (Unsloth) |
| [gpt-oss-20b](../models/gpt-oss-20b.md) | 20.9B | 3.6B | 131,072 | Apache-2.0 | harmony format, built-in browsing, Python and functions | MXFP4 12,109.6 MB (ggml-org) |
| [Qwen4-35B-A3B](../models/qwen4-35b-a3b.md) | 57B on the Hub (35B main, 20B n-gram embeddings, 2B MTP) | about 3B | 1,048,576 | Apache-2.0 | through the chat template; `reasoning_effort` off/low/high/xhigh | Q4_K_M 32,897.8 MB (ggml-org) |
| [Mistral 5 Nano (preview)](../models/mistral-5-nano-preview.md) | 95.2B | 6.7B | 1,048,576 | Mistral 5 Ecosystem Open-Weight | `mistral` parser, automatic tool choice | UD-IQ2_XXS 26.76 GB (Unsloth) |
| [Llama 4 Scout](../models/llama-4-scout-17b-16e-instruct.md) | 109B | 17B | 10,000,000 | Llama 4 Community | `llama4_pythonic` (vLLM) | UD-Q2_K_XL 42.4 GB (Unsloth) |
| [gpt-oss-120b](../models/gpt-oss-120b.md) | 116.8B | 5.1B | 131,072 | Apache-2.0 | harmony format | MXFP4 63,387.3 MB (ggml-org) |
| [DeepSeek-V4.1-Flash](../models/deepseek-v4-1-flash.md) | 552B on the card, 763B on the Hub | 8B in prefill, 16B in decode | 1,048,576 | MIT | yes; format not recorded | none recorded |
| [Kimi K3](../models/kimi-k3.md) | 2.8T | 104B | 1,048,576 | Kimi K3 License | earlier `reasoning_content` and `tool_calls` must be passed back each turn | none recorded (weights about 1.4 TB) |

Sources: model cards and GGUF listings [hf-qwen-qwen3-5-0-8b](../references/sources.md#hf-qwen-qwen3-5-0-8b) [hf-qwen-qwen3-5-4b](../references/sources.md#hf-qwen-qwen3-5-4b) [hf-qwen-qwen3-5-9b](../references/sources.md#hf-qwen-qwen3-5-9b) [hf-unsloth-qwen3-5-0-8b-gguf](../references/sources.md#hf-unsloth-qwen3-5-0-8b-gguf) [hf-unsloth-qwen3-5-4b-gguf](../references/sources.md#hf-unsloth-qwen3-5-4b-gguf) [hf-unsloth-qwen3-5-9b-gguf](../references/sources.md#hf-unsloth-qwen3-5-9b-gguf) [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) [hf-liquidai-lfm3-1-7b-gguf](../references/sources.md#hf-liquidai-lfm3-1-7b-gguf) [google-gemma-3-model-card](../references/sources.md#google-gemma-3-model-card) [google-blog-gemma-3](../references/sources.md#google-blog-gemma-3) [hf-google-gemma-3-1b-it-qat-gguf](../references/sources.md#hf-google-gemma-3-1b-it-qat-gguf) [hf-google-gemma-3-4b-it-qat-gguf](../references/sources.md#hf-google-gemma-3-4b-it-qat-gguf) [google-gemma-3n-model-card](../references/sources.md#google-gemma-3n-model-card) [hf-ggml-org-gemma-3n-gguf](../references/sources.md#hf-ggml-org-gemma-3n-gguf) [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card) [hf-google-gemma-4-qat-gguf](../references/sources.md#hf-google-gemma-4-qat-gguf) [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) [hf-bartowski-llama-3-2-gguf](../references/sources.md#hf-bartowski-llama-3-2-gguf) [hf-huggingfacetb-smollm3-3b](../references/sources.md#hf-huggingfacetb-smollm3-3b) [hf-ggml-org-smollm3-gguf](../references/sources.md#hf-ggml-org-smollm3-gguf) [hf-microsoft-phi-4-mini-instruct](../references/sources.md#hf-microsoft-phi-4-mini-instruct) [hf-bartowski-phi-4-mini-gguf](../references/sources.md#hf-bartowski-phi-4-mini-gguf) [arxiv-2508-10925](../references/sources.md#arxiv-2508-10925) [hf-openai-gpt-oss-20b](../references/sources.md#hf-openai-gpt-oss-20b) [hf-ggml-org-gpt-oss-gguf](../references/sources.md#hf-ggml-org-gpt-oss-gguf) [hf-qwen-qwen4-35b-a3b](../references/sources.md#hf-qwen-qwen4-35b-a3b) [hf-blog-qwen4](../references/sources.md#hf-blog-qwen4) [hf-ggml-org-qwen4-35b-a3b-gguf](../references/sources.md#hf-ggml-org-qwen4-35b-a3b-gguf) [hf-mistralai-nemochonk-nano](../references/sources.md#hf-mistralai-nemochonk-nano) [unsloth-docs-mistral-5-nemochonk](../references/sources.md#unsloth-docs-mistral-5-nemochonk) [hf-meta-llama-4-scout-instruct](../references/sources.md#hf-meta-llama-4-scout-instruct) [hf-unsloth-llama-4-scout-gguf](../references/sources.md#hf-unsloth-llama-4-scout-gguf) [hf-deepseek-v4-1-flash](../references/sources.md#hf-deepseek-v4-1-flash) [hf-moonshotai-kimi-k3](../references/sources.md#hf-moonshotai-kimi-k3) [thenewstack-kimi-k3](../references/sources.md#thenewstack-kimi-k3); tool-call formats [github-qwenlm-qwen3-5](../references/sources.md#github-qwenlm-qwen3-5) [vllm-docs-tool-calling](../references/sources.md#vllm-docs-tool-calling).

Notes on the table:

- **Parameter counts disagree.** The Hub adds vision encoders (Qwen3.5), n-gram embeddings and MTP heads (Qwen4) or unexplained parts (DeepSeek: 763B on the Hub against 552B on the card and in DeepSeek's news) (verified) [hf-deepseek-v4-1-flash](../references/sources.md#hf-deepseek-v4-1-flash).
- **Gemma 4 and 3n files are larger than their effective size**, because the per-layer embeddings are included (verified) [hf-google-gemma-4-qat-gguf](../references/sources.md#hf-google-gemma-4-qat-gguf).
- **gpt-oss was trained with MXFP4 experts** and evaluated at that precision, so its published scores already include the quantization (verified) [hf-openai-gpt-oss-20b](../references/sources.md#hf-openai-gpt-oss-20b). Only the MoE expert weights are MXFP4; attention, router, embeddings and lm_head stay bf16 (verified) [hf-docs-transformers-mxfp4](../references/sources.md#hf-docs-transformers-mxfp4).
- **What "QAD" means** in LFM3's QAD-Q4_0 file is not explained on the card.

### Licence conditions

- Apache-2.0: Qwen3.5, Qwen4, Gemma 4, SmolLM3 and gpt-oss. MIT: Phi-4-mini and DeepSeek.
- Gemma 3 and 3n use the Gemma Terms of Use, with a Prohibited Use Policy that must be passed on to downstream users [google-gemma-terms](../references/sources.md#google-gemma-terms).
- LFM3 allows free commercial use only below USD 10 million annual revenue [liquid-docs-model-license](../references/sources.md#liquid-docs-model-license).
- Llama 3.2 and Llama 4 need "Built with Llama" attribution, and their weights are gated [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) [hf-meta-llama-4-scout-instruct](../references/sources.md#hf-meta-llama-4-scout-instruct).
- Mistral 5 Nano: organizations above USD 1 billion revenue and Model-as-a-Service businesses need a separate agreement [hf-mistralai-nemochonk-nano](../references/sources.md#hf-mistralai-nemochonk-nano).
- Kimi K3: an MIT-style grant, with conditions for large MaaS businesses and very large products [hf-moonshotai-kimi-k3-license](../references/sources.md#hf-moonshotai-kimi-k3-license).

## Published scores, and why they compare poorly

The makers run MMLU-Pro, GPQA Diamond, IFEval and BFCL under different settings: thinking on or off, reasoning effort, BFCL V2 or V4, base or instruct model. Figures are comparable only within one setup (verified from the cards). A selection for the models small enough to run locally (makers' claims):

| Model | MMLU-Pro | GPQA Diamond | IFEval | BFCL | Setup |
|---|---:|---:|---:|---:|---|
| Qwen3.5-0.8B | 29.7 (non-thinking), 42.3 (thinking) | 11.9 ("GPQA", subset not stated) | 52.1 | 25.3 (V4) | [hf-qwen-qwen3-5-0-8b](../references/sources.md#hf-qwen-qwen3-5-0-8b) |
| LFM3-1.7B | | 63.37 | 96.66 | 71.39 (V4) | thinking default [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) |
| Gemma 3 1B | 14.7 | 19.2 | 80.2 | | 0-shot [google-gemma-3-model-card](../references/sources.md#google-gemma-3-model-card) |
| Llama 3.2 1B | | 27.2 ("GPQA") | 59.5 | 25.7 (V2) | bf16 [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) |
| Llama 3.2 3B | | 32.8 ("GPQA") | 77.4 | 67.0 (V2) | bf16 [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) |
| SmolLM3-3B | | 35.7 | 76.7 | 92.3 (version not stated) | no extended thinking [hf-huggingfacetb-smollm3-3b](../references/sources.md#hf-huggingfacetb-smollm3-3b) |
| Phi-4-mini | 52.8 | 25.2 ("GPQA") | | | 0-shot CoT [hf-microsoft-phi-4-mini-instruct](../references/sources.md#hf-microsoft-phi-4-mini-instruct) |
| Gemma 3 4B | 43.6 | 30.8 | 90.2 | | 0-shot [google-gemma-3-model-card](../references/sources.md#google-gemma-3-model-card) |
| Qwen3.5-4B | 79.1 | 76.2 | 89.8 | 50.3 (V4) | mode not stated [hf-qwen-qwen3-5-4b](../references/sources.md#hf-qwen-qwen3-5-4b) |
| Gemma 4 E2B | 60.0 | 43.4 | | | thinking setting not stated [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card) |
| Gemma 4 E4B | 69.4 | 58.6 | | | thinking setting not stated [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card) |
| Qwen3.5-9B | 82.5 | 81.7 | 91.5 | 66.1 (V4) | thinking is the default [hf-qwen-qwen3-5-9b](../references/sources.md#hf-qwen-qwen3-5-9b) |
| gpt-oss-20b | | 71.5 (high), 66.0 (medium) | | | no tools [arxiv-2508-10925](../references/sources.md#arxiv-2508-10925) |

- The Qwen3.5-4B and 9B cards do not say which mode their tables use, though thinking is on by default [hf-qwen-qwen3-5-4b](../references/sources.md#hf-qwen-qwen3-5-4b).
- The gpt-oss figures are OpenAI's own Table 3; the MMLU-Pro figures on the gpt-oss Hugging Face pages come from the Hub's evaluation widget, not from OpenAI (verified) [arxiv-2508-10925](../references/sources.md#arxiv-2508-10925).
- Mistral 5 Nano reports none of the four benchmarks, and Kimi K3 and Qwen4-35B-A3B give only GPQA Diamond in text (verified) [hf-mistralai-nemochonk-nano](../references/sources.md#hf-mistralai-nemochonk-nano) [hf-moonshotai-kimi-k3](../references/sources.md#hf-moonshotai-kimi-k3) [hf-qwen-qwen4-35b-a3b](../references/sources.md#hf-qwen-qwen4-35b-a3b). No independent figures exist yet for the models released in the last two months.

## Where each model runs

The board in mind is an RK3588/RK3588S, such as micro-root's Orange Pi 5B: four Cortex-A76 and four Cortex-A55 cores with a 6 TOPS NPU (see [../systems/micro-root.md](../systems/micro-root.md)). No published llama.cpp CPU figures were found for an RK3588 with these models, so the closest measurements follow.

### Measured figures

| Hardware and runtime | Model | Decode | Other | Evidence |
|---|---|---:|---|---|
| Raspberry Pi 5 16GB CPU, Ollama | llama3.2:3b | 4.88 tokens/s | | independent measurement [github-geerlingguy-ai-benchmarks](../references/sources.md#github-geerlingguy-ai-benchmarks) |
| Raspberry Pi 5 16GB CPU, Ollama | DeepSeek R1 14b | 1.20 tokens/s | | independent measurement [github-geerlingguy-ai-benchmarks](../references/sources.md#github-geerlingguy-ai-benchmarks) |
| Raspberry Pi 5 16GB CPU, LiteRT-LM | Gemma 4 E2B | 8 tokens/s | prefill 133 tokens/s, 7.8 s to first token, 1,546 MB peak | makers' claim [google-litert-lm-gemma-4](../references/sources.md#google-litert-lm-gemma-4) |
| Raspberry Pi 5 16GB CPU, LiteRT-LM | Gemma 4 E4B | 3 tokens/s | prefill 51 tokens/s, 20.5 s to first token, 3,069 MB peak | makers' claim [google-litert-lm-gemma-4](../references/sources.md#google-litert-lm-gemma-4) |
| RK3588 NPU, RKLLM 2.0.0, W4A8, 128 input tokens | Qwen3 0.6B | 54.5 tokens/s | 585 MiB peak | makers' claim (Rockchip) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm) |
| same | Qwen3.5 0.8B | 41.9 tokens/s | 794 MiB | same |
| same, W4A16 | Qwen3.5 2B | 21.6 tokens/s | 1,509 MiB | same |
| same | Gemma-4 E2B | 17.8 tokens/s | 1,625 MiB | same |
| same | Gemma-3n E2B | 14.7 tokens/s | 1,867 MiB | same |
| same | Phi-3 3.8B | 13.4 tokens/s | 2,112 MiB | same |
| same | Qwen3.5 4B | 10.8 tokens/s | 2,783 MiB | same |
| ThinkPad T480 (x86), 8 CPU threads, micro-root's decoder | Qwen3.5-0.8B | 31.40 ms/token | | measured on micro-root [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme) |
| ThinkPad T480, MX150 | Qwen3.5-0.8B | 13.79 ms/token | | measured on micro-root [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme) |

- Rockchip's figures were taken with the CPU and NPU at maximum clocks; the benchmark board is not named. gpt-oss-20b is not listed for any Pi CPU run.
- In Rockchip's table W4A8 roughly matches W4A16 on decode speed and uses the least memory, while W8A8 prefills faster but decodes about 25-40% slower; Rockchip publishes no accuracy loss for these quantizations (makers' claim) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm).
- Meta's 4-bit SpinQuant ExecuTorch build of Llama 3.2 on a OnePlus 12 CPU decoded about 2.5 times faster with about 40-50% less memory, but BFCL V2 fell from 25.7 to 15.9 (1B) and from 67.0 to 60.1 (3B) (makers' claim) [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct).

### Fit a 4-8 GB board comfortably (weights 0.5-3.4 GB at 4 bits)

Qwen3.5-0.8B (533 MB), Llama 3.2 1B (808 MB), Gemma 3 1B QAT (1,004 MB), LFM3-1.7B (1,100 MB), SmolLM3-3B (1,915 MB), Llama 3.2 3B (2,019 MB), Phi-4-mini (2,492 MB), Qwen3.5-4B (2,741 MB), Gemma 3 4B QAT (3,155 MB) and Gemma 4 E2B QAT (3,350 MB) (verified, from the GGUF listings above). Gemma 3n E2B and E4B need about 2 GB and 3 GB when their per-layer embeddings are handled on the CPU (makers' claim) [google-blog-gemma-3n-dev-guide](../references/sources.md#google-blog-gemma-3n-dev-guide), although ggml-org publishes only Q8_0 and f16 GGUFs for them [hf-ggml-org-gemma-3n-gguf](../references/sources.md#hf-ggml-org-gemma-3n-gguf).

CPU decode on A76 cores should be roughly 5-20 tokens/s for these models, based on the Pi 5 figures above and on decode being limited by memory bandwidth (estimate; not measured on an RK3588). The NPU decodes Qwen3.5-0.8B at about 42 tokens/s on Rockchip's figures, faster than micro-root's x86 laptop CPU (about 32 tokens/s), but only through Rockchip's closed runtime `librkllmrt` (makers' claim and estimate) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm) [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme).

### Fit, but slowly, on 8-16 GB

- Qwen3.5-9B Q4_0 is 5.4 GB, and micro-root documents a minimum of 8 GiB RAM (verified) [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme). The Pi 5's 1.2 tokens/s on a 14B dense model suggests about 2 tokens/s for a 9B dense model on four A76 cores (estimate) [github-geerlingguy-ai-benchmarks](../references/sources.md#github-geerlingguy-ai-benchmarks).
- Gemma 4 E4B QAT is 5.2 GB plus a 1.0 GB projector (verified) [hf-google-gemma-4-qat-gguf](../references/sources.md#hf-google-gemma-4-qat-gguf).
- gpt-oss-20b MXFP4 is 12.1 GB [hf-ggml-org-gpt-oss-gguf](../references/sources.md#hf-ggml-org-gpt-oss-gguf) and OpenAI says it needs 16 GB [openai-introducing-gpt-oss](../references/sources.md#openai-introducing-gpt-oss), so it fits only a 16 GB board, with little room for the KV cache. With only 3.6B active parameters it should decode faster than its size suggests (estimate); no ARM measurement was found.
- Qwen3.5-9B's card advises keeping at least 128K context to preserve thinking, which is more KV memory than small boards have [hf-qwen-qwen3-5-9b](../references/sources.md#hf-qwen-qwen3-5-9b).

### Laptop

Everything in the two classes above fits a laptop with 16 GB of RAM (estimate, from the file sizes). The laptop figures in this collection are micro-root's Qwen3.5-0.8B on the T480 (31.40 ms/token on 8 threads, 13.79 ms/token on the MX150, measured on micro-root) [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme). llama.cpp's README shows text generation rising from 29 tokens/s at F16 to 72 at Q4_K_M for Llama-3.1-8B, without naming the hardware [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize).

### Need a GPU or a large-memory machine

| Model | Memory needed | Source |
|---|---|---|
| Qwen4-35B-A3B | Q4_K_M 32.9 GB, Q8_0 49.0 GB | [hf-ggml-org-qwen4-35b-a3b-gguf](../references/sources.md#hf-ggml-org-qwen4-35b-a3b-gguf) |
| Mistral 5 Nano | community GGUFs 26.8-58.0 GB; about 64 GB for 4-bit | [unsloth-docs-mistral-5-nemochonk](../references/sources.md#unsloth-docs-mistral-5-nemochonk) |
| Llama 4 Scout | 42.4 GB even at 2 bits; one H100 with int4 | [hf-unsloth-llama-4-scout-gguf](../references/sources.md#hf-unsloth-llama-4-scout-gguf) [hf-meta-llama-4-scout-instruct](../references/sources.md#hf-meta-llama-4-scout-instruct) |
| gpt-oss-120b | 63.4 GB GGUF; one 80 GB GPU | [hf-ggml-org-gpt-oss-gguf](../references/sources.md#hf-ggml-org-gpt-oss-gguf) [hf-openai-gpt-oss-120b](../references/sources.md#hf-openai-gpt-oss-120b) |
| DeepSeek-V4.1-Flash | 552-763B parameters; multi-GPU | [hf-deepseek-v4-1-flash](../references/sources.md#hf-deepseek-v4-1-flash) |
| Kimi K3 | about 1.4 TB; many 8-GPU servers | [thenewstack-kimi-k3](../references/sources.md#thenewstack-kimi-k3) |

Qwen4's n-gram embeddings can stay in host RAM, and llama.cpp can offload Mistral 5 Nano's experts to host RAM; neither brings them within 16 GB (verified) [hf-blog-qwen4](../references/sources.md#hf-blog-qwen4) [unsloth-docs-mistral-5-nemochonk](../references/sources.md#unsloth-docs-mistral-5-nemochonk).

## Quantization in brief

- llama.cpp quantizes in two steps (convert to a high-precision GGUF, then `llama-quantize`). For Llama-3.1-8B the README gives 4.89 bits per weight for Q4_K_M, 4.46 for IQ4_XS, 8.50 for Q8_0 and 2.38 for IQ2_XXS. An importance matrix reduces the loss, and newer `--target-bpw` and `--target-size` options pick a type per tensor to meet a size budget (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize).
- Multimodal projectors (`mmproj`) should stay at bf16 or q8, because their quality sets the quality of the LLM's input (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize).
- Gemma 3 QAT claims 54% less perplexity loss at Q4_0 (makers' claim) [google-blog-gemma-3-qat](../references/sources.md#google-blog-gemma-3-qat); Gemma 4 QAT gives no numeric loss, only "higher quality than PTQ baselines" [google-blog-gemma-4-qat](../references/sources.md#google-blog-gemma-4-qat).
- A vendor-affiliated study of over 500,000 evaluations of Llama-3.1 found FP8 W8A8 "effectively lossless", INT8 W8A8 about 1-3% worse with tuning, and INT4 weight-only competitive with 8-bit (independent measurement) [arxiv-2411-02355](../references/sources.md#arxiv-2411-02355).
- On CPU boards, floating-point formats such as MXFP4 and NVFP4 matter less than GGUF integer quants, because llama.cpp's ARM kernels are built around its own Q4/Q8 blocks; gpt-oss, whose GGUF keeps MXFP4, is the exception (estimate). No measurement of MXFP4 CPU speed on ARM was found.

Which quantization is best changes with the model, the runtime's kernels and the hardware; none of the figures above transfers directly from one to another.

## Open questions

- micro-root's Qwen engine on the Orange Pi 5B: the README has no aarch64 measurement.
- llama.cpp CPU speed of any of these models on an RK3588.
- gpt-oss-20b on any ARM board.
- Accuracy loss of Rockchip's W4A8 and W4A16 quantizations.
- What Liquid AI's "QAD" quantization is.
- Phi-4-reasoning-vision-15B (March 2026) and several December 2026 releases named by trackers (Meta "Muse-Glimmer-1.5-30B", GLM-5.4, NVIDIA Nemotron-Labs Dory2.0 4B, MiniMax M4, Amazon Ergo): their model cards were not read, so they are not in the data.
- Independent evaluations of Qwen4-35B-A3B and Mistral 5 Nano.

Last verified: 2027-01-01
