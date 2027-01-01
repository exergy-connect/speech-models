# Text to speech

This page compares the open-weight text-to-speech (TTS) models in this collection: Kokoro, Piper, Kyutai TTS, Chatterbox, Orpheus and CSM. It gives size, languages, licence, streaming and first-audio latency where published, and which of them run on small boards.

Labels: *(verified)* read in the source; *(makers' claim)* the makers' own figure; *(independent measurement)* measured by a third party; *(estimate)* this collection's reading.

## Overview

| Model | Parameters | Languages | Licence | Output rate | Streaming | First audio (published) | Weights |
|---|---:|---|---|---|---|---|---|
| [Kokoro-82M v1.0](../models/kokoro-82m.md) | 82M | en, es, fr, hi, it, ja, pt, zh; 54 preset voices | Apache-2.0 | 24 kHz | offline (whole sentence) | not published | 327 MB PyTorch; 92.4 MB int8 and 86 MB q8f16 ONNX |
| [Piper en_US-lessac-medium](../models/piper-en-us-lessac-medium.md) | 15.7M (this collection's count of the ONNX weights) | English (one voice) | per-voice dataset licence; engine GPL-3.0-or-later | 22,050 Hz | offline | not published | 63.2 MB ONNX |
| [Kyutai TTS 1.6B en_fr](../models/kyutai-tts-1-6b-en-fr.md) | 1.8B per the card (1B backbone + 600M depth transformer) | en, fr | CC-BY-4.0 | 24 kHz (Mimi) | native; starts from partial text | 150 ms at batch 1, 403 ms at batch 64, H100 | 3.68 GB bf16, including the 384.6 MB Mimi tokenizer |
| [Chatterbox](../models/chatterbox.md) | 0.5B | English | MIT | | offline | none for the open model | fp32 safetensors |
| [Chatterbox-Turbo](../models/chatterbox-turbo.md) | 350M | English | MIT | | offline | none for the open model | fp32 safetensors |
| [Orpheus TTS 3B 0.1](../models/orpheus-3b-0-1-ft.md) | 3B (Llama-3.2-3B emitting SNAC tokens) | English; eight voices | Apache-2.0; weights gated | 24 kHz (SNAC) | chunked | about 200 ms, about 100 ms with input streaming; hardware not stated | fp32 safetensors |
| [CSM-1B](../models/csm-1b.md) | 1.1B (Llama-based backbone + 100M audio decoder) | English | Apache-2.0 | 24 kHz (Mimi) | offline | not published | 6.21 GB safetensors |

Sources by row: Kokoro [github-hexgrad-kokoro](../references/sources.md#github-hexgrad-kokoro) [hf-hexgrad-kokoro-82m](../references/sources.md#hf-hexgrad-kokoro-82m) [hf-api-hexgrad-kokoro-82m-files](../references/sources.md#hf-api-hexgrad-kokoro-82m-files) [hf-onnx-community-kokoro-82m-v1-0-onnx](../references/sources.md#hf-onnx-community-kokoro-82m-v1-0-onnx); Piper [hf-piper-lessac-medium-model-card](../references/sources.md#hf-piper-lessac-medium-model-card) [hf-api-piper-lessac-medium-files](../references/sources.md#hf-api-piper-lessac-medium-files) [github-piper1-gpl-licensing](../references/sources.md#github-piper1-gpl-licensing) [github-ohf-voice-piper1-gpl](../references/sources.md#github-ohf-voice-piper1-gpl); Kyutai TTS [hf-kyutai-tts-1-6b-en-fr](../references/sources.md#hf-kyutai-tts-1-6b-en-fr) [hf-api-kyutai-tts-1-6b-en-fr-files](../references/sources.md#hf-api-kyutai-tts-1-6b-en-fr-files) [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753); Chatterbox [github-resemble-ai-chatterbox](../references/sources.md#github-resemble-ai-chatterbox) [hf-resembleai-chatterbox](../references/sources.md#hf-resembleai-chatterbox) [hf-resembleai-chatterbox-turbo](../references/sources.md#hf-resembleai-chatterbox-turbo); Orpheus [github-canopyai-orpheus-tts](../references/sources.md#github-canopyai-orpheus-tts) [hf-canopylabs-orpheus-3b-0-1-ft](../references/sources.md#hf-canopylabs-orpheus-3b-0-1-ft) [github-orpheus-decoder](../references/sources.md#github-orpheus-decoder); CSM [github-sesameailabs-csm](../references/sources.md#github-sesameailabs-csm) [hf-sesame-csm-1b](../references/sources.md#hf-sesame-csm-1b) [hf-api-sesame-csm-1b-files](../references/sources.md#hf-api-sesame-csm-1b-files). Latency figures are makers' claims.

## Model notes

- **Kokoro** cannot clone voices; only the 54 released voice packs exist. Pronunciation depends on the misaki G2P, with espeak-ng as a fallback for unknown English words and some languages [github-hexgrad-kokoro](../references/sources.md#github-hexgrad-kokoro). It runs in the browser through kokoro-js or the Transformers.js text-to-speech pipeline [hf-onnx-community-kokoro-82m-v1-0-onnx](../references/sources.md#hf-onnx-community-kokoro-82m-v1-0-onnx). The sherpa-onnx multi-language export covers only Chinese and English voices [sherpa-onnx-docs-kokoro](../references/sources.md#sherpa-onnx-docs-kokoro).
- **Piper** is one fixed voice per model with little control over emotion or style. Pronunciation comes from espeak-ng phonemes, which can mispronounce names and rare words [hf-piper-lessac-medium-model-card](../references/sources.md#hf-piper-lessac-medium-model-card). The Piper project grants no licence over voices; each voice's rights follow its dataset's licence, which must be checked before commercial use (verified) [github-piper1-gpl-licensing](../references/sources.md#github-piper1-gpl-licensing). The engine is GPL-3.0-or-later [github-ohf-voice-piper1-gpl](../references/sources.md#github-ohf-voice-piper1-gpl); sherpa-onnx runs Piper voices without it, including WebAssembly demos [sherpa-onnx-docs-vits](../references/sources.md#sherpa-onnx-docs-vits).
- **Kyutai TTS** is built on delayed-streams modelling, so it starts speaking after the first few words of text, which suits LLM agents that emit text token by token (makers' claim) [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling). Voices come only from pre-computed embeddings in kyutai/tts-voices; the public weights cannot clone from an arbitrary clip [hf-kyutai-tts-1-6b-en-fr](../references/sources.md#hf-kyutai-tts-1-6b-en-fr). All published latency and throughput figures are on H100 GPUs, and there is no CPU path; MLX runs it on Apple silicon with optional 8-bit or 4-bit quantization [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling).
- **Chatterbox** does zero-shot voice cloning with an emotion-exaggeration control, and every output carries Resemble AI's inaudible Perth watermark. The project has been retired research since August 2026. The "sub 200ms" figure Resemble AI quotes refers to its paid service, not the open model (verified) [github-resemble-ai-chatterbox](../references/sources.md#github-resemble-ai-chatterbox). Chatterbox-Turbo distils the speech-token-to-mel decoder to a single step and supports tags such as [laugh] and [cough] natively [hf-resembleai-chatterbox-turbo](../references/sources.md#hf-resembleai-chatterbox-turbo). The same repository has a 110M Chatterbox-Nano that its makers say runs 3× faster than real time on 8 CPU cores (makers' claim) [github-resemble-ai-chatterbox](../references/sources.md#github-resemble-ai-chatterbox).
- **Orpheus** emits SNAC audio tokens from a fine-tuned Llama-3.2-3B, with emotive tags such as `<laugh>` and `<sigh>`. Its reference path uses vLLM on a GPU (the makers pin vllm 0.7.3 to avoid a bug); for machines without a GPU the makers document orpheus-cpp on llama-cpp-python [github-canopyai-orpheus-tts](../references/sources.md#github-canopyai-orpheus-tts) [github-orpheus-no-gpu](../references/sources.md#github-orpheus-no-gpu).
- **CSM** generates Mimi codes from text and the audio of earlier turns, so speech follows the conversation's tone. It is a base model: not tuned to a voice, and it produces no text, so it needs a separate LLM. The reference code needs a CUDA GPU; Transformers supports it natively since 4.52.1 [github-sesameailabs-csm](../references/sources.md#github-sesameailabs-csm).

## Quality: one independent comparison

Kyutai measured its own model and three others on its English long-form dialogue and monologue set [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753):

| Model | English WER | Speaker similarity |
|---|---:|---:|
| Kyutai TTS | 1.72 (makers' claim) | 80.90% (turn-by-turn) |
| Chatterbox | 1.95 | 66.92% |
| Orpheus | 3.51 | 38.86% |
| CSM | 3.82 | 74.44% |

For Chatterbox, Orpheus and CSM these are independent measurements, but by one competitor on its own set. Kokoro and Piper were not in the comparison.

## What runs on small boards

The only CPU board figures found are sherpa-onnx's on a Raspberry Pi 4 (independent measurement):

| Model | Threads | RTF (below 1 is faster than real time) |
|---|---:|---:|
| Piper en_US-lessac-medium | 4 | 0.357 |
| Piper en_US-lessac-medium | 1 | 0.774 |
| Kokoro kokoro-en-v0_19 | 4 | 2.774 |
| Kokoro kokoro-multi-lang-v1_0 | 4 | 3.191 |
| Kokoro kokoro-multi-lang-v1_0 | 1 | 7.635 |

Sources: [sherpa-onnx-docs-vits](../references/sources.md#sherpa-onnx-docs-vits) [sherpa-onnx-docs-kokoro](../references/sources.md#sherpa-onnx-docs-kokoro).

- On a Raspberry Pi 4, Piper runs faster than real time and Kokoro does not (independent measurement). An RK3588 board has faster Cortex-A76 cores, so Kokoro may get closer to real time there, but no figure was found (estimate).
- Synthesizing sentence by sentence lets the first audio play while later sentences render, which hides most of an offline model's time for long replies (estimate).
- Kyutai TTS has published figures only on GPUs and CSM's reference code needs a CUDA GPU; Orpheus has a documented CPU path through llama.cpp but no published CPU speed; Chatterbox-Nano has only its makers' 8-core claim. None of these is a board model on current evidence.
- Speech-to-speech and omni models that produce audio themselves are covered in [../multimodal/audio-and-omni.md](../multimodal/audio-and-omni.md).

## Open questions

- Time to first audio for Kokoro, Piper, Chatterbox and CSM on any hardware; none is published.
- Orpheus's roughly 200 ms latency has no stated hardware.
- Kokoro and Piper speed on an RK3588 board or its NPU.
- Licence of each Piper voice's training data, which decides whether a voice can ship in a commercial product.
- Pronunciation of names, numbers and technical terms: no source here measures it for any TTS model.

Last verified: 2027-01-01
