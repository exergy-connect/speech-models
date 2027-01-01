# Speech in micro-root today

This page describes how micro-root, the bare-metal system that this collection compares models against, recognizes speech today: which model, on which cores and accelerators, how fast, and with what memory. [canary-alternatives.md](canary-alternatives.md) lists the models that could take Canary's place and what each switch would change.

micro-root is a private repository (exergy-connect/micro-root), so the links to its documents open only for its members. Every figure here was measured by micro-root itself (measured on micro-root) unless it says otherwise.

## The boards

micro-root boots one image on two boards [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme):

| Board | Processors used for speech |
|---|---|
| ThinkPad T480 | x86-64 CPU with AVX2 (i7-8650U), Intel Gen9 GPU, NVIDIA MX150 (Pascal GP108) through NVIDIA's resource manager |
| Orange Pi 5B (RK3588S) | 4 Cortex-A76 and 4 Cortex-A55 cores, the RK3588's three-core NPU, Mali-G610 GPU |

## The connector's recognizer: Canary-1B v2

The connector is the process that owns the camera, microphone, gesture model, voice recognizer and network. It recognizes spoken commands, and phones' hold-to-talk, with [Canary-1B v2](../models/canary-1b-v2.md) [micro-root-connector-readme](../references/sources.md#micro-root-connector-readme).

- **Weights.** One Q8_0 GGUF made by micro-root's own numpy converter from NVIDIA's pinned checkpoint, 1,044,813,184 bytes, fetched as `/firmware/Canary-1B-v2-Q8_0.gguf` (the deployment baseline, also called `VOICE_Canary-1B-v2-Q8_0.gguf`). Matrices are Q8_0; mel filters, convolutions, norms and biases stay f32 [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme). It is read by micro-root's own Zig code, not by ggml, so it is not interchangeable with the Canary GGUFs of other runtimes ([../inference/gguf.md](../inference/gguf.md)).
- **Task.** The connector asks Canary to transcribe English: the source language is fixed to `en` in `recognizer.exergy.zig`. Canary's other 24 languages and its translation are not used by the connector today [micro-root-recognizer](../references/sources.md#micro-root-recognizer).
- **Names on the screen.** The recognizer favours words that the screen shows (`expects`). Comparing every vocabulary piece with every name took 6.2 ms per token on a fast core; an index by the first two letters takes 0.35 ms with the same results [micro-root-orange-pi-canary](../references/sources.md#micro-root-orange-pi-canary).
- **When it listens.** An icon in the foot sets it: while an open right hand is held up (Hand), always (On), or never (Off). The build profile's `connector.listen` sets the start; it starts with On [micro-root-connector-readme](../references/sources.md#micro-root-connector-readme). Utterances are recognized whole: Canary is an offline model ([../architectures/encoder-decoder.md](../architectures/encoder-decoder.md)).
- **Cores.** Canary runs on one fast core with a team of others for its parallel work, three of the four fast cores on the Orange Pi; the boot core goes on with the network, the shared screen, the camera and drawing [micro-root-connector-readme](../references/sources.md#micro-root-connector-readme).
- **The NPU and 4 bits.** On the Orange Pi the NPU does the encoder's products and the decoder reads 4-bit weights. That takes about 0.9 GiB beside the model (880 MiB for the NPU weights, 80 MiB for the decoder) and about 0.5 s at start, and is set up only when at least 384 MiB stay free for applications; otherwise only the decoder is converted, or the CPU does it all. If the NPU fails later, the cores go on without it [micro-root-recognizer](../references/sources.md#micro-root-recognizer) [micro-root-orange-pi-canary](../references/sources.md#micro-root-orange-pi-canary).

### How fast

Spoken commands on the Orange Pi 5B, medians of 5 rounds after a warm-up, whole recognition, measured 2026-12-30 with `connector-speech-bench` [micro-root-orange-pi-canary](../references/sources.md#micro-root-orange-pi-canary):

| Way | 2.0 s | 2.1 s | 4.2 s |
|---|---:|---:|---:|
| Before: slow boot core leads, Zig tile | 357 ms | 433 ms | 772 ms |
| 4 fast cores, assembly tile (CPU only) | 245 ms | 313 ms | 535 ms |
| 3 fast cores, assembly, 4-bit decoder | 289 ms | 347 ms | 604 ms |
| **NPU, 4-bit decoder, 3 fast cores, small tasks (what the connector uses)** | **118 ms** | **148 ms** | **223 ms** |
| The same with 4 fast cores | 104 ms | 131 ms | 192 ms |

On the 2.0 s clip the connector's way spends 68 ms in the encoder, 28 ms in the decoder, 19 ms on the prompt and 3.4 ms on the mel spectrum. Both commands give the same transcript in every way; the 4.2 s `reference-en` differs in one capital letter with 4 bits and the NPU [micro-root-orange-pi-canary](../references/sources.md#micro-root-orange-pi-canary).

On the T480, the 4.225 s `reference-en` fixture takes 1,130.5 ms on the CPU and 488 ms with the prepacked MX150 build, which reserves 1032 MiB of VRAM [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme).

## Other speech models in micro-root

| Model | Where micro-root uses it | Figures |
|---|---|---|
| [Qwen3-ASR 0.6B](../models/qwen3-asr-0.6b.md) | The camera room's default recognizer, on both boards' CPUs; the acr-lora engine trains an adapter and decodes within a grammar for spoken configuration | 4.09% WER on 73 LibriSpeech dev-clean utterances, audio only, host runner [micro-root-whisper-readme](../references/sources.md#micro-root-whisper-readme) [micro-root-qwen3-readme](../references/sources.md#micro-root-qwen3-readme) |
| [Qwen3-ASR 1.7B](../models/qwen3-asr-1.7b.md) | Host runner only, for comparison | 3.74% WER on the same utterances, 2.2 times the time of 0.6B [micro-root-whisper-readme](../references/sources.md#micro-root-whisper-readme) |
| [Whisper medium](../models/whisper-medium.md) | The camera room's alternative, for translation into English (e.g. Arabic); FP16 projections on the Orange Pi's NPU, or the MX150 | 3,649 ms final job for a 6.3 s Mandarin clip on the Orange Pi with the NPU; 10.96 s for a 5.88 s Arabic clip on the MX150 [micro-root-whisper-readme](../references/sources.md#micro-root-whisper-readme) |
| [Whisper tiny.en](../models/whisper-tiny-en.md) | Drafts for Qwen3-ASR in the whisper-qwen engine, x86-64 only | 9.30% WER on the same 73 utterances; Qwen3-ASR did worse with Whisper's draft as context than from the audio alone [micro-root-whisper-readme](../references/sources.md#micro-root-whisper-readme) |
| CUPE-3-mls7 | Phone recognition decoded against word lists, T480 CPU and MX150 | not profiled here [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme) |
| [Kokoro-82M](../models/kokoro-82m.md) and [Piper](../models/piper-en-us-lessac-medium.md) | Speech synthesis; Piper's 557-frame synthesis takes 75.8 ms on the MX150 and 131.2 ms on the T480 CPU | [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme) |
| [Qwen3.5 0.8B and 9B](../models/qwen3-5-0-8b.md) | Text generation on the T480 (CPU, Intel Gen9, MX150) | see [../multimodal/language-models.md](../multimodal/language-models.md) |

## What the comparison says

[canary-alternatives.md](canary-alternatives.md) has the table and the reasons. In short (this collection's reading, built partly on estimates):

- Because the connector only transcribes English, the multilingual and translation abilities that set Canary apart are not in use. English-only models lose nothing the connector uses today.
- The FastConformer transducers ([Parakeet TDT 0.6B v3](../models/parakeet-tdt-0.6b-v3.md) and [v2](../models/parakeet-tdt-0.6b-v2.md)) share Canary's kind of encoder, load about 330 MB less and ran about 1.6 times faster than Canary on the same laptop CPU in an independent test. They need a TDT decoder in Zig, and the name biasing would have to be rebuilt for a transducer.
- The cache-aware streaming models ([Nemotron streaming EN](../models/nemotron-speech-streaming-en-0.6b.md) and [Nemotron 3.5](../models/nemotron-3.5-asr-streaming-0.6b.md)) would be the way to partial text while someone speaks, which the connector does not have, at the cost of a streaming audio path and a stateful encoder.
- [Qwen3-ASR 0.6B](../models/qwen3-asr-0.6b.md) needs no new model code and takes context as text, but its 28-layer language-model decoder makes commands slower.
- [Canary-180M-Flash](../models/canary-180m-flash.md) keeps Canary's design at about a fifth of the weights, for four languages.

## Measurements that would settle it

The estimates in [canary-alternatives.md](canary-alternatives.md) should be replaced by measurements with `connector-speech-bench` on the same three fixtures (`command-2830`, `command-4446`, `reference-en`) and the same board, following [../benchmarks/methodology.md](../benchmarks/methodology.md): final time per clip, transcript and token hash, memory taken beside applications, and for streaming models the time to the first partial word. Record them as `micro_root` results in the model's data, and set the alternative's `fit.evidence` to `micro_root`.

Last verified: 2027-01-01
