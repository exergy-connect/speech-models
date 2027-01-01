# Audio-understanding, speech-to-speech and omni models

This page covers models that take audio straight into a language model: full-duplex speech-to-speech (Moshi), omni models that hear and speak (Qwen2.5-Omni, Qwen3-Omni, Kimi-Audio, Step-Audio 2 mini), and audio-in, text-out models (Ultravox, Gemma 3n and Gemma 4, Phi-4-multimodal, Voxtral). For each it gives the published latency and what hardware it needs.

Labels: *(verified)* read in the source; *(makers' claim)* the makers' own figure; *(independent measurement)* measured by a third party; *(estimate)* this collection's reading.

## Overview

| Model | Parameters | In → out | Languages (data) | Licence | Published latency | Memory and runtimes |
|---|---:|---|---|---|---|---|
| [Moshi (Moshiko)](../models/moshiko.md) | 8B | audio → audio and inner text, full duplex | English | CC-BY-4.0 | 160 ms theoretical; about 200 ms in practice on an L4 GPU | PyTorch bf16 needs about 24 GB of GPU memory (15.4 GB weights with Mimi); Rust/Candle int8 on CUDA; MLX q4/q8 on Apple |
| [Qwen2.5-Omni-7B](../models/qwen2-5-omni-7b.md) | 11B on the card (Thinker, Talker and encoders) | text, image, audio, video → text and streaming speech | en, zh; two voices | Apache-2.0 | none measured for a voice turn | BF16 at least 31 GB for 15 s of video; official AWQ and GPTQ-Int4 about 11.6-11.8 GB; llama.cpp for input only; MNN edge build |
| [Qwen3-Omni-30B-A3B-Instruct](../models/qwen3-omni-30b-a3b-instruct.md) | 35B (MoE) | text, image, audio, video → text and speech | 19 speech-input, 10 speech-output languages | Apache-2.0 | 234 ms theoretical end-to-end first packet, cold start | BF16 at least 78.85 GB for 15 s of video; vLLM recommended; llama.cpp for input only |
| [Kimi-Audio-7B-Instruct](../models/kimi-audio-7b-instruct.md) | 10B | text, audio → text, audio | en, zh | MIT | none published | none published; PyTorch on GPU; no quantized build on the card |
| [Step-Audio 2 mini](../models/step-audio-2-mini.md) | 8B | text, audio → text, audio | en, zh, ja, ar | Apache-2.0 | none published | none published; StepFun's vLLM fork with a tool-call parser |
| [Ultravox v0.5 (Llama 3.2 1B)](../models/ultravox-v0-5-llama-3-2-1b.md) | 0.7B encoder and adapter + Llama-3.2-1B | text, audio → text | not listed | MIT, plus Meta's Llama licence | none published | GGUF in llama.cpp on ordinary CPUs |
| [Ultravox v0.7 (GLM 4.6)](../models/ultravox-v0-7-glm-4-6.md) | 0.7B encoder and adapter + 357B GLM 4.6 | text, audio → text | not listed | MIT, plus GLM's licence | none published | far beyond commodity hardware |
| [Gemma 3n E2B](../models/gemma-3n-e2b.md) / [E4B](../models/gemma-3n-e4b.md) | about 5B / 8B raw | text, image, audio (clips up to 30 s) → text | not listed | Gemma Terms of Use | none published | about 2 GB / 3 GB with per-layer embeddings on the CPU; RKLLM runs E2B text on RK3588 |
| [Gemma 4 E2B](../models/gemma-4-e2b.md) / [E4B](../models/gemma-4-e4b.md) | 5.1B / 8B (2.3B / 4.5B effective) | text, image, video, audio (up to 30 s) → text | not listed | Apache-2.0 | first text token 7.8 s / 20.5 s on a Raspberry Pi 5 CPU | QAT Q4_0 GGUF 3.35 GB / 5.15 GB plus about 1 GB projector; LiteRT-LM; RKLLM demo with audio encoder on RK3588 |
| [Phi-4-multimodal-instruct](../models/phi-4-multimodal-instruct.md) | 5.6B | text, image, audio (up to 40 s) → text | 8 for speech | MIT | none published | GPU; official ONNX build is GPU-only (CUDA, DirectML) |
| [Voxtral Mini 3B (2507)](../models/voxtral-mini-3b-2507.md) | 4.7B total (640M encoder + 3.6B decoder) | audio, text → text | 8 | Apache-2.0 | none published | about 9.5 GB in bf16/fp16; 2.47 GB Q4_K_M GGUF in llama.cpp |
| [Voxtral Mini 4B Realtime (2602)](../models/voxtral-mini-4b-realtime-2602.md) | about 4B | audio → text, streaming | 13 | Apache-2.0 | configurable 80 ms to 2.4 s delay, 480 ms by default | GPU with at least 16 GB; vLLM realtime websocket |

Sources: [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi) [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037) [hf-kyutai-moshiko-pytorch-bf16](../references/sources.md#hf-kyutai-moshiko-pytorch-bf16) [github-qwenlm-qwen2-5-omni](../references/sources.md#github-qwenlm-qwen2-5-omni) [hf-qwen-qwen2-5-omni-7b](../references/sources.md#hf-qwen-qwen2-5-omni-7b) [github-qwenlm-qwen3-omni](../references/sources.md#github-qwenlm-qwen3-omni) [arxiv-2509-17765](../references/sources.md#arxiv-2509-17765) [github-moonshotai-kimi-audio](../references/sources.md#github-moonshotai-kimi-audio) [github-stepfun-ai-step-audio2](../references/sources.md#github-stepfun-ai-step-audio2) [hf-fixie-ai-ultravox-v0-5-llama-3-2-1b](../references/sources.md#hf-fixie-ai-ultravox-v0-5-llama-3-2-1b) [hf-fixie-ai-ultravox-v0-7-glm-4-6](../references/sources.md#hf-fixie-ai-ultravox-v0-7-glm-4-6) [google-gemma-3n-model-card](../references/sources.md#google-gemma-3n-model-card) [google-blog-gemma-3n-dev-guide](../references/sources.md#google-blog-gemma-3n-dev-guide) [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card) [hf-google-gemma-4-qat-gguf](../references/sources.md#hf-google-gemma-4-qat-gguf) [google-litert-lm-gemma-4](../references/sources.md#google-litert-lm-gemma-4) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm) [hf-microsoft-phi-4-multimodal-instruct](../references/sources.md#hf-microsoft-phi-4-multimodal-instruct) [hf-microsoft-phi-4-multimodal-instruct-onnx](../references/sources.md#hf-microsoft-phi-4-multimodal-instruct-onnx) [hf-mistralai-voxtral-mini-3b-2507](../references/sources.md#hf-mistralai-voxtral-mini-3b-2507) [hf-ggml-org-voxtral-mini-3b-2507-gguf](../references/sources.md#hf-ggml-org-voxtral-mini-3b-2507-gguf) [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602). All latency and memory figures are makers' claims.

## Speech-to-speech and real-time conversation

- **Moshi** listens and speaks at the same time over two Mimi audio streams plus an inner text monologue [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi). It gives up knowledge for its latency: spoken Web Questions accuracy is 26.6% against 32.3% for its own Helium text model (makers' claim) [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037). Its card says its abilities are limited for complex tasks and it cannot call tools [hf-kyutai-moshiko-pytorch-bf16](../references/sources.md#hf-kyutai-moshiko-pytorch-bf16). Conversation context is a few minutes (5 min in the paper's experiments).
- **Qwen2.5-Omni** speaks only with the makers' fixed system prompt, in two voices (Chelsie, Ethan); the makers say real memory use is at least 1.2× the stated minimum [hf-qwen-qwen2-5-omni-7b](../references/sources.md#hf-qwen-qwen2-5-omni-7b). Its 4-bit GPTQ version scores LibriSpeech test-other WER 3.71 against 3.4 for BF16, and AWQ 3.91 (makers' claim) [github-qwenlm-qwen2-5-omni](../references/sources.md#github-qwenlm-qwen2-5-omni).
- **Qwen3-Omni**'s 234 ms is theoretical and cold-start, not a measured conversation [arxiv-2509-17765](../references/sources.md#arxiv-2509-17765). Turning off the Talker when only text is needed saves about 10 GB, and Transformers is slow for this MoE, so the makers steer users to vLLM [github-qwenlm-qwen3-omni](../references/sources.md#github-qwenlm-qwen3-omni).
- **Kimi-Audio** has parallel text and audio-token heads and a streaming flow-matching detokenizer [github-moonshotai-kimi-audio](../references/sources.md#github-moonshotai-kimi-audio). StepFun's table puts its spoken English conversation score on URO-Bench (60.04) behind GPT-4o Audio and Step-Audio 2 [github-stepfun-ai-step-audio2](../references/sources.md#github-stepfun-ai-step-audio2).
- **Step-Audio 2 mini** serves streaming and tool calls through StepFun's own vLLM fork and Docker image, not upstream vLLM; the tool-calling benchmark table covers the full Step-Audio 2, not the mini model. It is tuned mainly for Chinese and English: Arabic WER on FLEURS is 16.46% (makers' claim) [github-stepfun-ai-step-audio2](../references/sources.md#github-stepfun-ai-step-audio2).

llama.cpp runs Qwen2.5-Omni, Qwen3-Omni and Ultravox 0.5 for audio (and image) input only, with no speech output (verified) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal). Run that way they become the audio-in LLM stage of a cascade and still need a TTS.

## Audio-in, text-out models

- **Ultravox** feeds a Whisper encoder through an adapter into a frozen LLM, so audio goes in and text comes out with no separate ASR step [github-fixie-ai-ultravox](../references/sources.md#github-fixie-ai-ultravox). Size sets reasoning: Big Bench Audio 39.14 for v0.5 on Llama 3.2 1B against 91.80 for v0.7 on GLM 4.6 (without reasoning; 97.00 with). v0.5's CoVoST2 en-de is 14.21, against 35.44 for v0.7 (makers' claims) [hf-fixie-ai-ultravox-v0-5-llama-3-2-1b](../references/sources.md#hf-fixie-ai-ultravox-v0-5-llama-3-2-1b) [hf-fixie-ai-ultravox-v0-7-glm-4-6](../references/sources.md#hf-fixie-ai-ultravox-v0-7-glm-4-6).
- **Gemma 3n and Gemma 4 edge models** take speech for recognition and translation in clips of up to 30 s. Google publishes no per-language WER: Gemma 3n has none, and Gemma 4 gives a single FLEURS figure printed as 0.09 (E2B) and 0.08 (E4B) without a language list, plus CoVoST 33.47 and 35.54 with the metric unnamed (makers' claim) [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card) [hf-google-gemma-4-e2b-it](../references/sources.md#hf-google-gemma-4-e2b-it) [google-blog-gemma-3n-dev-guide](../references/sources.md#google-blog-gemma-3n-dev-guide). Support for their audio and vision inputs differs between runtimes.
- **Phi-4-multimodal** builds on Phi-4-mini with a speech encoder and a 460M speech LoRA. Open ASR English average 6.02 and multilingual average 4.41 over de, fr, it, es, pt (leaderboard paper) [arxiv-2510-06961v4](../references/sources.md#arxiv-2510-06961v4). It is best on standard American English; accents, noise and fast speech reduce accuracy, and the card warns it can try to infer sensitive attributes from a voice if asked [hf-microsoft-phi-4-multimodal-instruct](../references/sources.md#hf-microsoft-phi-4-multimodal-instruct).
- **Voxtral Mini 3B** transcribes with language detection in 8 languages, answers questions about audio, summarizes, and makes function calls from spoken requests [hf-mistralai-voxtral-mini-3b-2507](../references/sources.md#hf-mistralai-voxtral-mini-3b-2507). Its encoder works on 30 s chunks and pads short audio to a multiple of 30 s, so short commands are not cheap. Arabic is in the paper's tables with 25.4% WER on FLEURS [arxiv-2507-13264](../references/sources.md#arxiv-2507-13264).
- **Voxtral Mini 4B Realtime** is a streaming recognizer rather than a conversational model: a causal encoder and a sliding-window LLM. At 480 ms its FLEURS average is 8.72%, against 5.90% for Mistral's API-only offline Transcribe 2.0 (makers' claim) [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602) [mistral-voxtral-transcribe-2](../references/sources.md#mistral-voxtral-transcribe-2).

## Published audio benchmarks

Makers' tables, each on its own harness and normalization, so small gaps mean little.

| Model | LibriSpeech clean / other WER | VoiceBench | MMAU |
|---|---|---:|---:|
| Qwen2.5-Omni-7B | 1.8 / 3.4 | 74.12 | 65.6 |
| Qwen3-Omni-30B-A3B | 1.22 / 2.48 | 85.5 | 77.5 (v05.15.25) |
| Kimi-Audio-7B-Instruct | 1.28 / 2.42 | 76.93 | 69.6 (StepFun's table) |
| Step-Audio 2 mini | 1.33 / 2.86 | | 73.2 |
| Ultravox v0.7 (GLM 4.6) | 2.28 (split not stated) | 87.05 (without reasoning) | |
| Voxtral Mini 3B | 1.86 / 4.04 | | |

Sources: [github-qwenlm-qwen2-5-omni](../references/sources.md#github-qwenlm-qwen2-5-omni) [github-qwenlm-qwen3-omni](../references/sources.md#github-qwenlm-qwen3-omni) [github-moonshotai-kimi-audio](../references/sources.md#github-moonshotai-kimi-audio) [github-stepfun-ai-step-audio2](../references/sources.md#github-stepfun-ai-step-audio2) [hf-fixie-ai-ultravox-v0-7-glm-4-6](../references/sources.md#hf-fixie-ai-ultravox-v0-7-glm-4-6) [arxiv-2507-13264](../references/sources.md#arxiv-2507-13264). The MMAU figure for Kimi-Audio comes from StepFun, a competitor (independent measurement). LibriSpeech is read English audiobook speech; these models are all tuned mainly for Chinese and English, and none publishes figures in noise or on a CPU.

## What fits which hardware

- **ARM board with an NPU.** Of the models on this page, only Gemma 4 E2B has board evidence: 8 tokens/s decode and 7.8 s to the first token on a Raspberry Pi 5 CPU with LiteRT-LM [google-litert-lm-gemma-4](../references/sources.md#google-litert-lm-gemma-4), and 17.8 tokens/s for its text model on the RK3588 NPU in RKLLM, whose demo also runs the audio encoder (makers' claims) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm). A 7.8 s first token is too slow for a live reply; a dedicated streaming recognizer remains the safer path for live transcription (estimate).
- **Laptop CPU.** Ultravox v0.5 and Voxtral Mini 3B run as GGUF in llama.cpp; Qwen2.5-Omni and Qwen3-Omni do too for input only [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal). No CPU latency is published for any of them.
- **Single GPU.** Moshi (about 24 GB in PyTorch bf16), Voxtral Realtime (at least 16 GB) and the 4-bit Qwen2.5-Omni builds (about 11.6-11.8 GB) fit a single large consumer or workstation GPU on the makers' figures (estimate). Qwen3-Omni at BF16 (78.85 GB) and Ultravox v0.7 do not.

Full-duplex and omni models reach their lowest published latencies only on data-centre GPUs; on CPUs and boards a cascade is the only path with published evidence (see [../speech/realtime-pipeline.md](../speech/realtime-pipeline.md) and [../systems/local-voice-assistant.md](../systems/local-voice-assistant.md)).

## Open questions

- No measured voice-turn latency exists for any omni model; Qwen3-Omni's 234 ms and Moshi's 160 ms are theoretical, and Moshi's 200 ms is for an L4.
- Tool calling in speech-to-speech models: the research notes found it documented only for Step-Audio 2 (and Moshi's card rules it out), while the data also records tool calling as a capability of Qwen3-Omni [github-qwenlm-qwen3-omni](../references/sources.md#github-qwenlm-qwen3-omni); which of its interfaces expose it was not checked.
- GPU memory for Kimi-Audio and Step-Audio 2 mini.
- Per-language recognition accuracy of Gemma 3n and Gemma 4, and the languages behind Gemma 4's single FLEURS figure.
- CPU speed of the audio-input models in llama.cpp.
- Which runtimes support Gemma 3n and Gemma 4 audio input.

Last verified: 2027-01-01
