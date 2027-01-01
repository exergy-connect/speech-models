# Decoder-only language models

This page covers the decoder-only language models in the data: dense Transformers, mixture-of-experts (MoE) Transformers, and two hybrid designs that replace most attention layers with recurrent or convolutional layers. The same decoder form sits inside the speech LLMs on [speech-llm.md](speech-llm.md). Quantization of these models is on [../inference/quantization.md](../inference/quantization.md).

## How it works

- **Dense decoder-only Transformer.** A stack of causal self-attention and feed-forward blocks predicts the next token [arxiv-1706-03762](../references/sources.md#arxiv-1706-03762). The decoders of speech LLMs such as Qwen3-ASR use this form (verified) [hf-transformers-doc-qwen3-asr](../references/sources.md#hf-transformers-doc-qwen3-asr).
- **Mixture of experts.** The feed-forward blocks are split into experts and a router chooses a few per token, so only part of the weights is active for each token (Mixtral: 13B active of 47B) [arxiv-2401-04088](../references/sources.md#arxiv-2401-04088). Compute per token drops, but all experts must still be held in memory (per the architecture record).
- **Hybrid linear attention (Qwen3.5).** Three of every four layers are Gated DeltaNet layers that keep a fixed-size recurrent state instead of a KV cache, and every fourth is ordinary gated attention (per the architecture record) [hf-qwen-qwen3-5-0-8b](../references/sources.md#hf-qwen-qwen3-5-0-8b) [github-qwenlm-qwen3-5](../references/sources.md#github-qwenlm-qwen3-5).
- **Hybrid short convolution and attention (LFM3).** Most layers are gated short 1-D convolutions with a tiny state, and a minority are sliding-window or global attention layers; Liquid AI uses it to cut KV-cache memory and speed up CPU decoding (makers' claim, per the architecture record) [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) [liquid-blog-lfm3](../references/sources.md#liquid-blog-lfm3).

## Effect on latency, accuracy and memory

| Aspect | Effect |
|---|---|
| Latency | Output is produced one token at a time, so time to first token and tokens per second both matter; see [../inference/quantization.md](../inference/quantization.md) for how quantization changes generation speed. |
| Memory | Dense models hold all weights plus a KV cache that grows with context. MoE models hold all experts although few are active: gpt-oss checkpoints are 12.8 GiB for 20b and 60.8 GiB for 120b (verified) [arxiv-2508-10925](../references/sources.md#arxiv-2508-10925). The hybrid designs replace most of the KV cache with a fixed-size state. |
| Accuracy | Quantization changes it; see [../inference/quantization.md](../inference/quantization.md). In gpt-oss only the MoE expert weights are MXFP4, and OpenAI ran all its evaluations at that precision (verified) [hf-docs-transformers-mxfp4](../references/sources.md#hf-docs-transformers-mxfp4) [hf-openai-gpt-oss-20b](../references/sources.md#hf-openai-gpt-oss-20b). |
| Stability | Not applicable to text models; for speech LLMs see [speech-llm.md](speech-llm.md). |

## Models in the data

| Architecture | Models |
|---|---|
| Dense decoder-only | [Gemma 3 1B](../models/gemma-3-1b.md), [Gemma 3 4B](../models/gemma-3-4b.md), [Gemma 3n E2B](../models/gemma-3n-e2b.md), [Gemma 3n E4B](../models/gemma-3n-e4b.md), [Gemma 4 E2B](../models/gemma-4-e2b.md), [Gemma 4 E4B](../models/gemma-4-e4b.md), [Llama 3.2 1B](../models/llama-3-2-1b.md), [Llama 3.2 3B](../models/llama-3-2-3b.md), [Phi-4-mini-instruct](../models/phi-4-mini-instruct.md), [SmolLM3-3B](../models/smollm3-3b.md) |
| Mixture of experts | [gpt-oss-20b](../models/gpt-oss-20b.md), [gpt-oss-120b](../models/gpt-oss-120b.md), [Llama 4 Scout 17B-16E Instruct](../models/llama-4-scout-17b-16e-instruct.md), [Qwen4-35B-A3B](../models/qwen4-35b-a3b.md), [Mistral 5 Nano (NemoChonk-Nano-95B-A7B-Preview)](../models/mistral-5-nano-preview.md), [DeepSeek-V4.1-Flash](../models/deepseek-v4-1-flash.md), [Kimi K3](../models/kimi-k3.md) |
| Hybrid linear attention | [Qwen3.5-0.8B](../models/qwen3-5-0-8b.md), [Qwen3.5-4B](../models/qwen3-5-4b.md), [Qwen3.5-9B](../models/qwen3-5-9b.md) |
| Hybrid short convolution and attention | [LFM3-1.7B](../models/lfm3-1-7b.md) |

Gemma 3n and Gemma 4 E2B/E4B also take audio clips of up to 30 seconds for speech recognition and speech translation (per the data records) [google-gemma-3n-model-card](../references/sources.md#google-gemma-3n-model-card) [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card).

## Sources

[arxiv-1706-03762](../references/sources.md#arxiv-1706-03762) [hf-transformers-doc-qwen3-asr](../references/sources.md#hf-transformers-doc-qwen3-asr) [google-gemma-3-model-card](../references/sources.md#google-gemma-3-model-card) [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) [arxiv-2401-04088](../references/sources.md#arxiv-2401-04088) [arxiv-2508-10925](../references/sources.md#arxiv-2508-10925) [hf-blog-qwen4](../references/sources.md#hf-blog-qwen4) [hf-qwen-qwen3-5-0-8b](../references/sources.md#hf-qwen-qwen3-5-0-8b) [github-qwenlm-qwen3-5](../references/sources.md#github-qwenlm-qwen3-5) [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) [liquid-blog-lfm3](../references/sources.md#liquid-blog-lfm3) [hf-docs-transformers-mxfp4](../references/sources.md#hf-docs-transformers-mxfp4) [hf-openai-gpt-oss-20b](../references/sources.md#hf-openai-gpt-oss-20b) [google-gemma-3n-model-card](../references/sources.md#google-gemma-3n-model-card) [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card)

## Open questions

- No source in this collection measures KV-cache or recurrent-state memory of the hybrid models against dense models on the same hardware.

Last verified: 2027-01-01
