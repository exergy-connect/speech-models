# Speech LLMs and omni models

This page covers models in which an audio encoder feeds a decoder-only language model (Qwen3-ASR, Canary-Qwen, Voxtral, Granite Speech, Ultravox and others), and the Thinker-Talker omni models that also speak. The causal streaming speech LLM (Voxtral Realtime) is on [streaming.md](streaming.md); the decoder itself is on [decoder-only.md](decoder-only.md).

## How it works

An audio encoder's outputs are projected into the embedding space of a decoder-only LLM, which then writes the transcript or answers about the audio (verified) [arxiv-2310-13289](../references/sources.md#arxiv-2310-13289) [hf-transformers-doc-qwen3-asr](../references/sources.md#hf-transformers-doc-qwen3-asr).

- **Qwen3-ASR.** A Whisper-style encoder with a Qwen3 decoder (verified) [hf-transformers-doc-qwen3-asr](../references/sources.md#hf-transformers-doc-qwen3-asr). The AuT audio encoder is 180M parameters in the 0.6B model and 300M in the 1.7B, and outputs 12.5 Hz tokens (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337). The names refer to the language model; the Hub shows 0.9B and 2B parameters in total (verified) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b) [hf-qwen-qwen3-asr-1.7b](../references/sources.md#hf-qwen-qwen3-asr-1.7b). It covers 52 languages and dialects (makers' claim) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- **Canary-Qwen-2.5B.** The Canary-1B-Flash encoder combined with Qwen3-1.7B through LoRA (per the data record) [hf-nvidia-canary-qwen-2-5b](../references/sources.md#hf-nvidia-canary-qwen-2-5b). It reported 5.63% WER on the English Open ASR Leaderboard (makers' claim) [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech).
- **Thinker-Talker (Qwen2.5-Omni).** A text LLM (Thinker) drives a speech-token generator (Talker). Block-wise streaming encoders and a sliding-window DiT cut the delay before audio starts (verified) [arxiv-2503-20215](../references/sources.md#arxiv-2503-20215).

## Effect on latency, accuracy, memory and stability

### Latency

- Decoding is autoregressive through a whole LLM decoder. The Qwen3-ASR 0.6B model reports an average time to first token as low as 92 ms, and 2000 s of audio per second at concurrency 128 (makers' claim) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- Offline time to first token at concurrency 1 is 92 ms (0.6B) and 102 ms (1.7B), with RTF 0.00923 and 0.01482, on vLLM, BF16, on an unnamed GPU (makers' claim) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- On one laptop CPU with transcribe.cpp and Q8_0, an 11.0 s clip took 1.86 s on Qwen3-ASR-0.6B and 4.10 s on Qwen3-ASR-1.7B, against 1.15 s for Canary v2 and 729 ms for Parakeet v3 (independent measurement) [transcribe-cpp-qwen3-asr-0.6b](../references/sources.md#transcribe-cpp-qwen3-asr-0.6b) [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b) [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) [transcribe-cpp-parakeet-tdt-0.6b-v3](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v3).

### Accuracy

- Conformer-based models with LLM or Transformer decoders hold the best average WER on the Open ASR Leaderboard (verified) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961).
- Streaming costs Qwen3-ASR accuracy: LibriSpeech other goes from 4.55% offline to 6.27% streaming for the 0.6B, and from 3.38% to 4.51% for the 1.7B (makers' claim) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).

### Memory

You pay for a whole LLM decoder and its KV cache on top of the encoder. [micro-root](../systems/micro-root.md) keeps Qwen3-ASR's encoder, decoder and KV cache in VRAM on the MX150 (verified) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme). ggml-org's Q8_0 GGUFs need a decoder file plus an `mmproj` encoder file (verified) [hf-ggml-org-qwen3-asr-gguf](../references/sources.md#hf-ggml-org-qwen3-asr-gguf):

| Model | Decoder Q8_0 | mmproj Q8_0 |
|---|---:|---:|
| Qwen3-ASR-0.6B | 805 MB | 214 MB |
| Qwen3-ASR-1.7B | 2.17 GB | 356 MB |

No source gives peak memory figures for speech LLMs on commodity hardware.

### Stability of interim transcripts

Qwen3-ASR streams by chunked re-decoding: 2 s chunks, a 5-token fallback, and the last four chunks kept unfixed, so interim text can change for about the last 8 s (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337). Streaming runs only on vLLM, without batching or timestamps (verified) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b). vLLM serves Qwen3-ASR 0.6B and Voxtral Realtime through its realtime WebSocket endpoint (verified) [vllm-docs-supported-models](../references/sources.md#vllm-docs-supported-models).

### Timestamps

Qwen3 ships a separate ForcedAligner-0.6B for timestamps (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).

## Models in the data

| Architecture | Models |
|---|---|
| Speech LLM | [Qwen3-ASR-0.6B](../models/qwen3-asr-0.6b.md), [Qwen3-ASR-1.7B](../models/qwen3-asr-1.7b.md), [Canary-Qwen-2.5B](../models/canary-qwen-2-5b.md), [Granite Speech 3.3 2B](../models/granite-speech-3-3-2b.md), [Granite Speech 3.3 8B](../models/granite-speech-3-3-8b.md), [Voxtral Mini 3B (2507)](../models/voxtral-mini-3b-2507.md), [Phi-4-multimodal-instruct](../models/phi-4-multimodal-instruct.md), [Ultravox v0.5 (Llama 3.2 1B)](../models/ultravox-v0-5-llama-3-2-1b.md), [Ultravox v0.7 (GLM 4.6)](../models/ultravox-v0-7-glm-4-6.md), [Kimi-Audio-7B-Instruct](../models/kimi-audio-7b-instruct.md), [Step-Audio 2 mini](../models/step-audio-2-mini.md), [Omnilingual ASR LLM 7B v2 (omniASR_LLM_7B_v2)](../models/omniasr-llm-7b-v2.md) |
| Thinker-Talker omni | [Qwen2.5-Omni-7B](../models/qwen2-5-omni-7b.md), [Qwen3-Omni-30B-A3B-Instruct](../models/qwen3-omni-30b-a3b-instruct.md) |
| Causal streaming speech LLM | [Voxtral Mini 4B Realtime (2602)](../models/voxtral-mini-4b-realtime-2602.md), on [streaming.md](streaming.md) |

## Sources

[arxiv-2310-13289](../references/sources.md#arxiv-2310-13289) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337) [hf-transformers-doc-qwen3-asr](../references/sources.md#hf-transformers-doc-qwen3-asr) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b) [hf-qwen-qwen3-asr-1.7b](../references/sources.md#hf-qwen-qwen3-asr-1.7b) [hf-ggml-org-qwen3-asr-gguf](../references/sources.md#hf-ggml-org-qwen3-asr-gguf) [hf-nvidia-canary-qwen-2-5b](../references/sources.md#hf-nvidia-canary-qwen-2-5b) [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech) [hf-ibm-granite-speech-3-3-2b](../references/sources.md#hf-ibm-granite-speech-3-3-2b) [arxiv-2507-13264](../references/sources.md#arxiv-2507-13264) [github-fixie-ai-ultravox](../references/sources.md#github-fixie-ai-ultravox) [github-moonshotai-kimi-audio](../references/sources.md#github-moonshotai-kimi-audio) [github-stepfun-ai-step-audio2](../references/sources.md#github-stepfun-ai-step-audio2) [arxiv-2503-20215](../references/sources.md#arxiv-2503-20215) [github-qwenlm-qwen2-5-omni](../references/sources.md#github-qwenlm-qwen2-5-omni) [github-qwenlm-qwen3-omni](../references/sources.md#github-qwenlm-qwen3-omni) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961) [vllm-docs-supported-models](../references/sources.md#vllm-docs-supported-models) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme) [transcribe-cpp-qwen3-asr-0.6b](../references/sources.md#transcribe-cpp-qwen3-asr-0.6b) [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b) [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) [transcribe-cpp-parakeet-tdt-0.6b-v3](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v3)

## Open questions

- Peak RAM and VRAM of speech LLMs on commodity hardware.
- The GPU behind Qwen3-ASR's published time-to-first-token and RTF figures is not named.

Last verified: 2027-01-01
