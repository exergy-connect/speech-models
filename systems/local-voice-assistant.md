# A local voice assistant, end to end

This page describes deployment architectures for a voice assistant that runs on local hardware: the cascaded pipeline (VAD → streaming ASR → turn detection → LLM with tools → TTS) and the full-duplex speech-to-speech alternative. It then assembles three reference stacks from models in this collection, for an embedded ARM board, a laptop CPU and a single consumer GPU, with their memory and the published latency of each stage, and closes with the main risks.

The stacks and recommendations are this collection's own reading of the published figures, not measurements of the assembled systems. Labels: *(verified)* read in the source; *(makers' claim)* the makers' own figure; *(independent measurement)* measured by a third party; *(measured on micro-root)* micro-root's own benchmark; *(estimate)* this collection's arithmetic or reasoning.

## Two architectures

**Cascaded.** Audio capture → VAD → streaming ASR → end-of-turn decision → LLM (with tools, constrained to a grammar) → TTS → playback. Each stage can be swapped, measured and debugged on its own, and the transcript is available for logging and correction. Its cost is latency added at every hand-off: in a third-party worked budget the total is 1,293 ms voice-to-voice, of which endpointing and transcription take 300 ms and the LLM's first byte 650 ms (makers' claim, third-party guide) [primer-voice-ai-and-voice-agents](../references/sources.md#primer-voice-ai-and-voice-agents).

**Full-duplex speech-to-speech.** One model listens and speaks at once. Moshi's theoretical latency is 160 ms and its practical latency as low as 200 ms on an L4 GPU (makers' claim) [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi), but it gives up knowledge (spoken Web Questions 26.6% against 32.3% for its own text model) [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037) and cannot call tools [hf-kyutai-moshiko-pytorch-bf16](../references/sources.md#hf-kyutai-moshiko-pytorch-bf16). Thinker-talker omni models such as Qwen3-Omni (234 ms theoretical first packet, at least 78.85 GB of GPU memory in BF16) are the other end-to-end route (makers' claim) [arxiv-2509-17765](../references/sources.md#arxiv-2509-17765) [github-qwenlm-qwen3-omni](../references/sources.md#github-qwenlm-qwen3-omni).

A middle route puts an audio-in LLM in place of the ASR and LLM stages: llama.cpp runs Ultravox 0.5, Qwen2.5-Omni and Qwen3-Omni for audio input only, so a separate TTS is still needed (verified) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal).

On CPUs and ARM boards only the cascade has published evidence for every stage; the full-duplex and omni models publish latency only on data-centre GPUs (estimate, from [../speech/realtime-pipeline.md](../speech/realtime-pipeline.md)).

## Stack 1: embedded ARM board with an NPU

An RK3588-class board such as micro-root's Orange Pi 5B: four Cortex-A76 and four Cortex-A55 cores, a 6 TOPS NPU, a few GB of RAM. [micro-root.md](micro-root.md) describes micro-root's own pipeline on this board.

| Stage | Model | Memory | Published figure |
|---|---|---:|---|
| VAD | [Silero VAD v6](../models/silero-vad-v6.md) (MIT) | 2.2 MB ONNX | 32 ms frames at 16 kHz (verified) [github-snakers4-silero-vad-utils](../references/sources.md#github-snakers4-silero-vad-utils) |
| ASR | [Canary-1B v2](../models/canary-1b-v2.md), as micro-root runs it | 2,051.4 MB peak with the NPU weights and 4-bit decoder, work buffers not counted | 118 ms for a 2.0 s command with the NPU, 245 ms on four fast CPU cores (measured on micro-root) [micro-root-orange-pi-canary](../references/sources.md#micro-root-orange-pi-canary) [micro-root-recognizer](../references/sources.md#micro-root-recognizer) |
| Turn detection | [Smart Turn v3.2](../models/smart-turn-v3-2.md) int8 (BSD-2-Clause) | 8.68 MB ONNX | v3.0 int8: 59.8 ms on one Arm vCPU (AWS c8g.medium) (makers' claim) [blog-daily-smart-turn-v3](../references/sources.md#blog-daily-smart-turn-v3) |
| LLM | [Qwen3.5-0.8B](../models/qwen3-5-0-8b.md) on the NPU through RKLLM, W4A8 | 794 MiB peak | 41.9 tokens/s decode, 677.32 tokens/s prefill (makers' claim, Rockchip) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm) |
| TTS | [Piper en_US-lessac-medium](../models/piper-en-us-lessac-medium.md) | 63.2 MB ONNX | RTF 0.357 on a Raspberry Pi 4 with 4 threads (independent measurement) [sherpa-onnx-docs-vits](../references/sources.md#sherpa-onnx-docs-vits) |

- **Memory.** The figures above add up to about 2.96 GB, before KV cache, audio buffers and runtime overhead (estimate).
- **Latency.** From the end of speech: a 200 ms VAD trigger, about 60-95 ms for Smart Turn, 118 ms for the recognizer, about 190 ms to prefill a 128-token prompt and about 240 ms to decode the first ten tokens, then about 540 ms for Piper to render a first sentence of 1.5 s. That is roughly 1.4 s to first audio, near the 1,500 ms target the third-party guide sets [primer-voice-ai-and-voice-agents](../references/sources.md#primer-voice-ai-and-voice-agents) (estimate: the prompt length, reply length and sentence length are assumptions, Piper's figure is from a Raspberry Pi 4, and the stages were never measured together).
- **Alternatives on the same board.**
  - Streaming English recognizers: [Moonshine Small Streaming](../models/moonshine-streaming-small.md) (123M, MIT), 527 ms from end of phrase to final text on a Raspberry Pi 5 (makers' claim) [github-moonshine-ai-moonshine-vs-whisper](../references/sources.md#github-moonshine-ai-moonshine-vs-whisper).
  - Chinese, Cantonese, Japanese and Korean: [SenseVoice-Small](../models/sensevoice-small.md) on the NPU, RTF 0.129-0.174 on one core (independent measurement) [k2-fsa-sherpa-rknn-models](../references/sources.md#k2-fsa-sherpa-rknn-models), under the FunASR Model License [github-modelscope-funasr-model-license](../references/sources.md#github-modelscope-funasr-model-license).
  - Other recognizers the board could run are compared, with estimates, in [canary-alternatives.md](canary-alternatives.md).
  - LLMs with higher published tool-call scores that still fit: [LFM3-1.7B](../models/lfm3-1-7b.md) (BFCL V4 71.39, 1,049.6 MB, free commercial use only below USD 10 million revenue) [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) [liquid-docs-model-license](../references/sources.md#liquid-docs-model-license); [Gemma 4 E2B](../models/gemma-4-e2b.md) at 17.8 tokens/s and 1,625 MiB on the NPU (makers' claim) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm).
- **Caveats.** The NPU path for the LLM runs only through Rockchip's closed runtime `librkllmrt` [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm). micro-root runs Qwen3.5-0.8B with its own decoder from a 563 MB Q4_0 GGUF, but has no published aarch64 speed for it [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme). Canary is offline, so live text during speech comes from micro-root's preview scheme (every 384 ms after a 624 ms start), not from the model (verified) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary).

## Stack 2: laptop CPU

A laptop with an 8-thread x86 CPU and 16 GB of RAM, no usable GPU.

| Stage | Model | Memory | Published figure |
|---|---|---:|---|
| VAD | Silero VAD v6 | 2.2 MB | v5: 189 µs per chunk on one desktop thread (makers' claim) [github-snakers4-silero-vad-wiki-performance](../references/sources.md#github-snakers4-silero-vad-wiki-performance) |
| ASR | [Nemotron Speech Streaming EN 0.6B](../models/nemotron-speech-streaming-en-0.6b.md) at 160 ms chunks, NeMo-Speech.cpp; or [Nemotron 3.5](../models/nemotron-3.5-asr-streaming-0.6b.md) for other languages | 700 MB (EN) or 742 MB (3.5) Q8_0 | EN: 27.0 ms compute per 160 ms chunk on an 8-thread i7-11700K, LibriSpeech test-clean WER 3.00% on a 100-utterance subset (makers' claim) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark) |
| Turn detection | Smart Turn v3.2 int8 | 8.68 MB | v3.0: 12.6 ms on an AWS c7a.2xlarge (makers' claim) [blog-daily-smart-turn-v3](../references/sources.md#blog-daily-smart-turn-v3) |
| LLM | [Qwen3.5-4B](../models/qwen3-5-4b.md) Q4_0, or [SmolLM3-3B](../models/smollm3-3b.md) Q4_K_M | 2,583.2 MB or 1,915.3 MB | no laptop decode figure for either; micro-root measures Qwen3.5-0.8B at 31.40 ms/token on 8 T480 threads (measured on micro-root) [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme) |
| TTS | [Kokoro-82M](../models/kokoro-82m.md) int8 ONNX (8 languages), or Piper | 92.4 MB or 63.2 MB | Kokoro: RTF 3.191 on a Raspberry Pi 4 (slower than real time there); no laptop figure (independent measurement) [sherpa-onnx-docs-kokoro](../references/sources.md#sherpa-onnx-docs-kokoro) |

- **Memory.** About 3.4 GB with Qwen3.5-4B, before KV cache and buffers; Qwen3.5-9B (5.4 GB Q4_0) fits instead when replies need more reasoning (estimate) [micro-root-qwen-readme](../references/sources.md#micro-root-qwen-readme).
- **Recognizer choice.** On one 11 s clip on a Ryzen 7 PRO 4750U, transcribe.cpp measured 729 ms for Parakeet TDT v3, 743 ms for Nemotron EN (offline mode), 951 ms for Nemotron 3.5 and 1.15 s for Canary-1B v2 (independent measurement) [transcribe-cpp-parakeet-tdt-0.6b-v3](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v3) [transcribe-cpp-nemotron-speech-streaming-en-0.6b](../references/sources.md#transcribe-cpp-nemotron-speech-streaming-en-0.6b) [transcribe-cpp-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#transcribe-cpp-nemotron-3.5-asr-streaming-0.6b) [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2). Parakeet is faster offline but NeMo-Speech.cpp rejects streaming requests for it (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models), so the cache-aware Nemotron models are the streaming choice.
- **Tool calls.** Constrain the LLM's output with llama.cpp's GBNF or JSON-schema grammar; see [../multimodal/tool-calling.md](../multimodal/tool-calling.md). SmolLM3's published BFCL score is 92.3 (version not stated) and Qwen3.5-4B's is 50.3 (V4) (makers' claim) [hf-huggingfacetb-smollm3-3b](../references/sources.md#hf-huggingfacetb-smollm3-3b) [hf-qwen-qwen3-5-4b](../references/sources.md#hf-qwen-qwen3-5-4b).
- **Single-model alternative.** [Ultravox v0.5](../models/ultravox-v0-5-llama-3-2-1b.md) in llama.cpp replaces the ASR and LLM stages with one small audio-in model, but its Big Bench Audio score is 39.14 (makers' claim) [hf-fixie-ai-ultravox-v0-5-llama-3-2-1b](../references/sources.md#hf-fixie-ai-ultravox-v0-5-llama-3-2-1b), and no CPU latency is published.

## Stack 3: a single consumer GPU

A desktop with one GPU of 16-24 GB.

| Stage | Model | Memory | Published figure |
|---|---|---:|---|
| VAD and turn detection | Silero VAD v6, Smart Turn v3.2 | about 11 MB (Smart Turn's fp32 GPU build is 32.41 MB) | as above |
| ASR | Nemotron Speech Streaming EN at 160 ms chunks, NeMo-Speech.cpp | 700 MB | 2.3 ms compute per chunk on an RTX 4090, LibriSpeech test-clean WER 2.66% (makers' claim) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark) |
| LLM | [Qwen3.5-9B](../models/qwen3-5-9b.md) Q4_0, or [gpt-oss-20b](../models/gpt-oss-20b.md) MXFP4 | 5.4 GB, or 12.1 GB (OpenAI says 16 GB) | Qwen3.5-9B BFCL V4 66.1 (makers' claim) [hf-qwen-qwen3-5-9b](../references/sources.md#hf-qwen-qwen3-5-9b); gpt-oss-20b harmony tool calls [openai-introducing-gpt-oss](../references/sources.md#openai-introducing-gpt-oss) [hf-ggml-org-gpt-oss-gguf](../references/sources.md#hf-ggml-org-gpt-oss-gguf) |
| TTS | [Kyutai TTS 1.6B en_fr](../models/kyutai-tts-1-6b-en-fr.md), streaming from partial text | 3.68 GB bf16 | 150 ms to first audio at batch 1 on an H100 (makers' claim) [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753) |

- **Memory.** With Qwen3.5-9B about 9.8 GB, which fits a 12-16 GB card; with gpt-oss-20b about 16.5 GB, which needs a 24 GB card (estimate, weights only).
- **Latency.** Every TTS figure here is from an H100, a data-centre GPU; on a consumer card first audio will be slower by an unknown amount (estimate). Orpheus claims about 200 ms without naming the hardware [github-canopyai-orpheus-tts](../references/sources.md#github-canopyai-orpheus-tts).
- **Languages.** Nemotron EN and Kyutai TTS cover English (Kyutai also French). For other languages, [Voxtral Mini 4B Realtime](../models/voxtral-mini-4b-realtime-2602.md) streams 13 languages but needs at least 16 GB on its own [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602), and Kokoro's voices cover 8 languages [github-hexgrad-kokoro](../references/sources.md#github-hexgrad-kokoro).
- **Full-duplex alternative.** Moshi in PyTorch bf16 needs about 24 GB of GPU memory and speaks English only, with no tools (makers' claim) [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi) [hf-kyutai-moshiko-pytorch-bf16](../references/sources.md#hf-kyutai-moshiko-pytorch-bf16). The official 4-bit Qwen2.5-Omni builds take about 11.6-11.8 GB and speak through vLLM, but no voice-turn latency is published [hf-qwen-qwen2-5-omni-7b](../references/sources.md#hf-qwen-qwen2-5-omni-7b) [github-qwenlm-qwen2-5-omni](../references/sources.md#github-qwenlm-qwen2-5-omni).

## Risks

**Noise.** Canary-1B v2's WER on noisy LibriSpeech rises from 2.18% to 5.08% at 0 dB and 19.38% at -5 dB; Parakeet TDT v3's average from 6.34% clean to 11.66% at 0 dB (makers' claim) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [hf-nvidia-parakeet-tdt-0-6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0-6b-v3). In Silero's noise-only test, Silero v5 correctly found no speech in 61% of environmental-noise files, TEN VAD in 42% and WebRTC VAD in none (makers' claim) [github-snakers4-silero-vad-wiki-quality](../references/sources.md#github-snakers4-silero-vad-wiki-quality). Smart Turn publishes no figures in noise [blog-daily-smart-turn-v3-2](../references/sources.md#blog-daily-smart-turn-v3-2). A kitchen or a car can reach 0 dB, so measure with the target microphone (estimate).

**Names, numbers and technical vocabulary.** No source in this collection measures recognition of names, numbers or technical terms for any model. Related warnings: Canary-1B v2 is not recommended for isolated words or incomplete sentences, which matter for short commands [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2); Piper's espeak-ng phonemes can mispronounce names and rare words [hf-piper-lessac-medium-model-card](../references/sources.md#hf-piper-lessac-medium-model-card); Phi-4-mini can invent function names or URLs [hf-microsoft-phi-4-mini-instruct](../references/sources.md#hf-microsoft-phi-4-mini-instruct). A grammar with a closed list of names limits the damage at the tool-call stage (estimate).

**Languages.** Support on a card is not accuracy:

- Smart Turn v3.2 scores 94.26% in English but 79-86% in Vietnamese, Marathi, Bengali and Chinese [hf-smart-turn-v3-2-cpu-benchmark](../references/sources.md#hf-smart-turn-v3-2-cpu-benchmark).
- Nemotron 3.5's 13 broad-coverage locales score 22-29% average WER on FLEURS, and its `auto` language mode costs accuracy (10.38% → 11.14% at 80 ms chunks) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b).
- Canary-1B v2 needs the language given [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2).
- Moshi speaks English only; Kyutai TTS English and French; each Piper voice one language [hf-kyutai-moshiko-pytorch-bf16](../references/sources.md#hf-kyutai-moshiko-pytorch-bf16) [hf-kyutai-tts-1-6b-en-fr](../references/sources.md#hf-kyutai-tts-1-6b-en-fr) [hf-piper-lessac-medium-model-card](../references/sources.md#hf-piper-lessac-medium-model-card).

**Transcript stability.** Recognizers that re-decode a growing buffer can change words already shown, while cache-aware transducers append (estimate) [github-ufal-whisper-streaming](../references/sources.md#github-ufal-whisper-streaming) [hf-nvidia-nemotron-speech-streaming-en-0-6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0-6b). No maker publishes a revision rate.

**Licences.** TEN VAD carries Agora's additional conditions [github-ten-framework-ten-vad](../references/sources.md#github-ten-framework-ten-vad); Piper voices follow their datasets' licences and the Piper engine is GPL-3.0-or-later [github-piper1-gpl-licensing](../references/sources.md#github-piper1-gpl-licensing) [github-ohf-voice-piper1-gpl](../references/sources.md#github-ohf-voice-piper1-gpl); LFM3 is free for commercial use only below USD 10 million revenue [liquid-docs-model-license](../references/sources.md#liquid-docs-model-license); SenseVoice's FunASR licence ends on breach [github-modelscope-funasr-model-license](../references/sources.md#github-modelscope-funasr-model-license); the NVIDIA Open Model License and OpenMDW-1.1 were not reviewed here.

**Hardware and implementation.** Every figure above comes from one runtime on one machine: the same model can rank differently under another runtime, quantization, thread count or clock. Rockchip's RKLLM figures were taken at maximum clocks on an unnamed board [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm); the Piper and Kokoro board figures are from a Raspberry Pi 4, not an RK3588.

## Recommendations of this collection

These follow from the figures above; they are this collection's judgement, not a measurement.

1. Start with a cascade on every kind of hardware below a data-centre GPU: it is the only architecture with published CPU and board evidence at every stage.
2. Spend effort on the end-of-turn wait and the LLM's first token before the recognizer: they are the largest terms in both published budgets.
3. On an RK3588 board, use the NPU for the recognizer's encoder and for the LLM, keep the VAD and turn model on the CPU, and use Piper for speech until Kokoro is measured on the board.
4. Constrain every tool call with a grammar or JSON schema, with closed lists for device and room names.
5. Measure the assembled pipeline on the target microphone, room and languages, including noise at 5 dB and 0 dB SNR, before choosing between models whose published figures differ by less than a point.

## Open questions

- End-to-end latency of any of these stacks, measured as one system.
- Kokoro and Piper speed on an RK3588 board or its NPU; Smart Turn's CPU time on the Orange Pi 5B.
- Laptop CPU decode speed for 3-4B models; micro-root's Qwen engine on aarch64.
- Recognition of names, numbers and technical vocabulary for any recognizer here.
- Time to first audio for Kyutai TTS and Orpheus on a consumer GPU.
- Tool-call accuracy when the input is a recognizer's transcript rather than typed text.

Last verified: 2027-01-01
