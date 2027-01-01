# Open-weight speech recognition

This page surveys open-weight automatic speech recognition (ASR) models as of 2027-01-01: first the six models compared most closely for micro-root, then the wider field by the hardware each fits, the languages each covers and the licences that limit commercial use. Each model name links to its profile; figures are kept with their source and the kind of evidence behind them.

Labels used on this page: *(verified)* means read in the source; *(makers' claim)* means the makers' own statement or figure; *(independent measurement)* means measured by a third party; *(measured on micro-root)* means micro-root's own benchmark; *(estimate)* means this collection's reasoning, not a measurement.

## The six candidates

The comparison started from five models: Canary-1B v2, Parakeet TDT 0.6B v3, Whisper large-v3-turbo, Qwen3-ASR 0.6B and NVIDIA's ~0.6B Nemotron streaming recognizer. That Nemotron model is `nvidia/nemotron-speech-streaming-en-0.6b`, whose card calls it "Nemotron ASR Streaming" (verified) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b). Its multilingual successor, Nemotron 3.5 ASR Streaming 0.6B, is listed too, because NVIDIA's own C++ runtime NeMo-Speech.cpp now uses it as the default model (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models).

| Model | Parameters | Architecture | Languages | Live audio | Licence | Open ASR average WER (card) | Smallest Q8_0 weights |
|---|---:|---|---|---|---|---:|---|
| [Canary-1B v2](../models/canary-1b-v2.md) | 978M | FastConformer encoder (32 layers) + Transformer decoder (8 layers) | 25 European; translates to and from English | offline; clips up to 40 s | CC-BY-4.0 | 7.15 | 1,044.8 MB, micro-root's own converter (not published) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme); 1.14 GB community GGUF for transcribe.cpp [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) |
| [Parakeet TDT 0.6B v3](../models/parakeet-tdt-0.6b-v3.md) | 600M | FastConformer encoder (24 layers) + TDT decoder | 25 European, no language prompt | buffered (chunked) only | CC-BY-4.0 | 6.34 | 714 MB, official NVIDIA GGUF [hf-nvidia-parakeet-tdt-0.6b-v3-files](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3-files) |
| [Whisper large-v3-turbo](../models/whisper-large-v3-turbo.md) | 809M | Transformer encoder (32 layers) + decoder (4 layers) | 100 language codes, automatic detection | offline; 30 s window | MIT | 7.83 | 874 MB ggml (whisper.cpp format, not GGUF) [hf-ggerganov-whisper-cpp](../references/sources.md#hf-ggerganov-whisper-cpp) |
| [Qwen3-ASR-0.6B](../models/qwen3-asr-0.6b.md) | 0.9B on the Hub (180M encoder + 0.6B language model) | AuT audio encoder feeding a Qwen3 language model | 30 languages and 22 Chinese dialects, built-in language ID | chunked re-decoding (vLLM only) | Apache-2.0 | 6.42 | 805 MB decoder + 214 MB `mmproj` encoder for llama.cpp [hf-ggml-org-qwen3-asr-gguf](../references/sources.md#hf-ggml-org-qwen3-asr-gguf) |
| [Nemotron Speech Streaming EN 0.6B](../models/nemotron-speech-streaming-en-0.6b.md) | 600M | FastConformer cache-aware RNN-T (24 layers) | English | native; 80 ms to 1.12 s chunks | NVIDIA Open Model License | 6.93 (makers' own run on the leaderboard sets, 1.12 s chunks) | 700 MB, official NVIDIA GGUF [hf-nvidia-nemotron-speech-streaming-en-0.6b-files](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b-files) |
| [Nemotron 3.5 ASR Streaming 0.6B](../models/nemotron-3.5-asr-streaming-0.6b.md) | 600M | cache-aware RNN-T with a language prompt | 40 language-locales, 19 rated transcription-ready; `auto` mode | native; 80 ms to 1,120 ms chunks | OpenMDW-1.1 | not published (FLEURS 8.84% for the transcription-ready tier at 1.12 s) | 742 MB, official NVIDIA GGUF [hf-nvidia-nemotron-3.5-asr-streaming-0.6b-files](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b-files) |

Sources for the table: architecture, languages, licence and release (verified) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [hf-nvidia-canary-1b-v2-config](../references/sources.md#hf-nvidia-canary-1b-v2-config) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3) [hf-nvidia-parakeet-tdt-0.6b-v3-config](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3-config) [hf-openai-whisper-large-v3-turbo-config](../references/sources.md#hf-openai-whisper-large-v3-turbo-config) [github-openai-whisper-tokenizer](../references/sources.md#github-openai-whisper-tokenizer) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b). Average WER as quoted on each card (makers' claim) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3) [hf-openai-whisper-large-v3-turbo](../references/sources.md#hf-openai-whisper-large-v3-turbo) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b).

Notes on the table:

- **The averages do not compare with today's leaderboard.** On 20 May 2026 the Open ASR Leaderboard dropped TED-LIUM and LibriSpeech from its default average and added cleaned and new sets. The card figures above come from the older eight-set average or from Hub metadata (verified) [hf-open-asr-leaderboard-versions](../references/sources.md#hf-open-asr-leaderboard-versions). The current leaderboard table could not be read (open question).
- **Nemotron EN's 6.93 is NVIDIA's own evaluation** on the leaderboard sets, not a leaderboard entry (verified) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b).
- **Whisper large-v3-turbo's parameter count** is given as 809M in the README and on the card, and as 798M in OpenAI's model-card.md (verified) [github-openai-whisper](../references/sources.md#github-openai-whisper) [github-openai-whisper-model-card](../references/sources.md#github-openai-whisper-model-card).
- **Whisper large-v3-turbo does not translate**: `--task translate` returns the original language (verified) [github-openai-whisper](../references/sources.md#github-openai-whisper).
- **Canary-1B v2 needs a language hint.** NVIDIA documents no automatic language identification; micro-root adds its own `auto` mode (verified) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme).
- **micro-root's Canary GGUF is about 95 MB smaller** than transcribe.cpp's Q8_0. Leaving out the auxiliary CTC timestamp model is the likely reason (estimate; the tensor lists were not compared) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme).

### Same clip, same laptop CPU

The only comparison found with identical audio and hardware for all of these models is transcribe.cpp's: an 11.0 s clip, CPU backend, Q8_0, on an AMD Ryzen 7 PRO 4750U, 2026-09-14 (independent measurement) [transcribe-cpp-parakeet-tdt-0.6b-v2](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v2) [transcribe-cpp-parakeet-tdt-0.6b-v3](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v3) [transcribe-cpp-nemotron-speech-streaming-en-0.6b](../references/sources.md#transcribe-cpp-nemotron-speech-streaming-en-0.6b) [transcribe-cpp-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#transcribe-cpp-nemotron-3.5-asr-streaming-0.6b) [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) [transcribe-cpp-qwen3-asr-0.6b](../references/sources.md#transcribe-cpp-qwen3-asr-0.6b) [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b) [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo).

| Model | Time | Faster than real time |
|---|---:|---:|
| [Parakeet TDT 0.6B v2](../models/parakeet-tdt-0.6b-v2.md) | 696 ms | 15.8× |
| [Parakeet TDT 0.6B v3](../models/parakeet-tdt-0.6b-v3.md) | 729 ms | 15.1× |
| [Nemotron Speech Streaming EN](../models/nemotron-speech-streaming-en-0.6b.md) (offline mode) | 743 ms | 14.8× |
| [Nemotron 3.5 ASR Streaming](../models/nemotron-3.5-asr-streaming-0.6b.md) | 951 ms | 11.6× |
| [Canary-1B v2](../models/canary-1b-v2.md) | 1.15 s | 9.5× |
| [Qwen3-ASR-0.6B](../models/qwen3-asr-0.6b.md) | 1.86 s | 5.9× |
| [Qwen3-ASR-1.7B](../models/qwen3-asr-1.7b.md) | 4.10 s | 2.7× |
| [Whisper large-v3-turbo](../models/whisper-large-v3-turbo.md) | 9.85 s | 1.1× |

This is one runtime on one clip. Another runtime, another CPU or streaming mode can reorder the list: NVIDIA's own NeMo-Speech.cpp reports 27.0 ms of compute per 160 ms chunk for Nemotron EN on an 8-thread i7-11700K (makers' claim) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark), and micro-root's own Canary engine takes 1,130.5 ms on the T480 CPU and 488 ms on its MX150 for a 4.225 s clip (measured on micro-root) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary). On the Orange Pi 5B, micro-root's connector recognizes a 2.0 s command with Canary-1B v2 in 118 ms with the NPU and 245 ms on four fast CPU cores (measured on micro-root) [micro-root-orange-pi-canary](../references/sources.md#micro-root-orange-pi-canary). [../systems/canary-alternatives.md](../systems/canary-alternatives.md) compares the alternatives on that board.

### Quantization costs little on clean speech

transcribe.cpp reports LibriSpeech test-clean WER per quantization. Q4_K_M costs at most about 0.2 points, except for Qwen3-ASR-1.7B (1.62% → 1.81%) (independent measurement, self-reported by the runtime's maker) [github-transcribe-cpp](../references/sources.md#github-transcribe-cpp):

| Model | Q8_0 WER | Q4_K_M WER | Q4_K_M size |
|---|---:|---:|---:|
| Canary-1B v2 | 1.91% | 1.91% | 735 MB |
| Parakeet TDT 0.6B v3 | 1.94% | 1.98% | 485 MB |
| Nemotron Speech Streaming EN | 2.31% | 2.38% | |
| Whisper large-v3-turbo | 2.01% | 2.04% | 536 MB |
| Qwen3-ASR-0.6B | 2.11% | 2.26% | |

Sources: [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) [transcribe-cpp-parakeet-tdt-0.6b-v3](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v3) [transcribe-cpp-nemotron-speech-streaming-en-0.6b](../references/sources.md#transcribe-cpp-nemotron-speech-streaming-en-0.6b) [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo) [transcribe-cpp-qwen3-asr-0.6b](../references/sources.md#transcribe-cpp-qwen3-asr-0.6b). LibriSpeech test-clean is read, clean audiobook speech; the cost of quantization in noise, accents or other languages was not measured.

Two details of the GGUF landscape matter for deployment:

- NVIDIA's converter keeps the pointwise-convolution weights of cache-aware RNN-T models in F16 in Q8_0 exports, because quantizing them caused long runs of blank output; GGUFs made before this fix must be regenerated (verified) [github-nvidia-nemo-speech-cpp-conversion](../references/sources.md#github-nvidia-nemo-speech-cpp-conversion).
- llama.cpp runs Qwen3-ASR (and Voxtral Mini 3B) through its audio path, but not Whisper, Parakeet, Canary or Nemotron ASR (verified) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal).

## The wider field by size class

"Board" below means an RK3588-class SoC with four Cortex-A76 cores, four Cortex-A55 cores and a three-core NPU; micro-root's Orange Pi 5B is an RK3588S. None of the third-party board figures here was measured on micro-root. Open ASR averages are over eight English sets with RTFx measured on an A100 at large batch sizes, so they are not board figures (verified) [arxiv-2510-06961v4](../references/sources.md#arxiv-2510-06961v4) [arxiv-2510-06961v2](../references/sources.md#arxiv-2510-06961v2).

### Comfortable on the board (under about 300M parameters)

| Model | Parameters | Languages | Live audio | Evidence on ARM |
|---|---:|---|---|---|
| [Moonshine Tiny / Small / Medium Streaming](../models/moonshine-streaming-small.md) | 34M / 123M / 245M | English (plus per-language checkpoints) | native | end of phrase to final text on a Raspberry Pi 5: 237 / 527 / 802 ms (makers' claim; the makers say the Pi 5 column predates a build fix and reads pessimistically) [github-moonshine-ai-moonshine-vs-whisper](../references/sources.md#github-moonshine-ai-moonshine-vs-whisper) |
| [SenseVoice-Small](../models/sensevoice-small.md) | 234M | zh, yue, en, ja, ko | offline (non-autoregressive) | sherpa-onnx int8 RTF 0.049 on four A76 threads, 0.175 on four A55 threads; RKNN RTF 0.174 (20 s model) and 0.129 (10 s model) on one NPU core (independent measurement) [k2-fsa-sherpa-sense-voice-pretrained](../references/sources.md#k2-fsa-sherpa-sense-voice-pretrained) [k2-fsa-sherpa-rknn-models](../references/sources.md#k2-fsa-sherpa-rknn-models) |
| [Whisper base](../models/whisper-base.md) | 74M | 99 | offline | RTF 0.196 in FP16 on one RK3588 NPU core, model inference only, at maximum NPU clock (independent measurement, Rockchip) [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo) |
| [Whisper tiny](../models/whisper-tiny.md), [tiny.en](../models/whisper-tiny-en.md), [small](../models/whisper-small.md) | 39M / 39M / 244M | 99 or English | offline | whisper.cpp lists about 273 MB of RAM for tiny, 388 MB for base and 852 MB for small (verified) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp); on a Pi 5 with faster-whisper, 5.9 s (Tiny) and 10.4 s (Small) from end of phrase to text (independent measurement, by Moonshine) [github-moonshine-ai-moonshine-vs-whisper](../references/sources.md#github-moonshine-ai-moonshine-vs-whisper) |
| [Canary-180M-Flash](../models/canary-180m-flash.md) | 182M | en, de, fr, es | chunked | community GGUF from 139 MB (Q4_K_M) to 382 MB (F16) [hf-handy-computer-canary-180m-flash-gguf](../references/sources.md#hf-handy-computer-canary-180m-flash-gguf); no ARM timing found |
| [Omnilingual ASR CTC 300M v2](../models/omniasr-ctc-300m-v2.md) | 325M | 1,600+ | offline | about 2 GiB of VRAM on an A100 (verified) [github-facebookresearch-omnilingual-asr](../references/sources.md#github-facebookresearch-omnilingual-asr); community sherpa-onnx int8 packages [hf-search-omnilingual](../references/sources.md#hf-search-omnilingual); no ARM timing found |

- Moonshine ships 8-bit `.ort` ONNX files for its own C++ library on ONNX Runtime (verified) [github-moonshine-ai-moonshine-docs-models](../references/sources.md#github-moonshine-ai-moonshine-docs-models). No RKNN or other NPU build was found.
- SenseVoice has the best-trodden NPU path of these models. A community RKNN2 conversion claims about 20× real time on one NPU core and about 1.1 GB of memory [hf-happyme531-sensevoicesmall-rknn2](../references/sources.md#hf-happyme531-sensevoicesmall-rknn2).
- Moonshine puts Whisper's slower Pi 5 times down to its fixed 30 s window and lack of caching (makers' claim) [github-moonshine-ai-moonshine-vs-whisper](../references/sources.md#github-moonshine-ai-moonshine-vs-whisper).

### Possible on the board, better on a laptop (about 0.6-1B parameters)

- **The six candidates above.** Canary-1B v2 already runs on the Orange Pi 5B in micro-root (measured on micro-root) [micro-root-orange-pi-canary](../references/sources.md#micro-root-orange-pi-canary). For Parakeet and Nemotron the closest ARM evidence is onnx-asr's Parakeet TDT RTFx of 1.2 on a Cortex-A53 CPU (independent measurement) [github-istupakov-onnx-asr](../references/sources.md#github-istupakov-onnx-asr); no RK3588 timing was found.
- **[Whisper medium](../models/whisper-medium.md).** micro-root already runs it: its Zig code loads whisper.cpp's FP16 `ggml-medium.bin` on x86-64 and AArch64 CPUs and on NVIDIA Pascal, with FP16 projections on the RK3588 NPU (verified) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme) [micro-root-whisper-readme](../references/sources.md#micro-root-whisper-readme). whisper.cpp lists about 2.1 GB of RAM for it [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).
- **[distil-large-v3.5](../models/distil-large-v3-5.md)** (English only) and **[Canary-1B-Flash](../models/canary-1b-flash.md)** (four languages) have official or community CPU formats (ggml and CTranslate2; ONNX int8) [hf-distil-whisper-distil-large-v3-5](../references/sources.md#hf-distil-whisper-distil-large-v3-5) [hf-istupakov-canary-1b-flash-onnx](../references/sources.md#hf-istupakov-canary-1b-flash-onnx). No board timings were found.
- **[MMS-1B-all](../models/mms-1b-all.md)** fits, but its non-commercial licence and weak English (Open ASR mean WER 22.5) make it a poor choice [hf-facebook-mms-1b-all](../references/sources.md#hf-facebook-mms-1b-all).

### Laptop CPU, for offline or batch work

- **[Whisper large-v3](../models/whisper-large-v3.md).** OpenAI lists about 10 GB of VRAM [github-openai-whisper](../references/sources.md#github-openai-whisper); the q5_0 ggml file is 1.08 GB [hf-ggerganov-whisper-cpp](../references/sources.md#hf-ggerganov-whisper-cpp).
- **[Voxtral Mini 3B](../models/voxtral-mini-3b-2507.md).** A 2.47 GB Q4_K_M GGUF runs in llama.cpp through its multimodal path [hf-ggml-org-voxtral-mini-3b-2507-gguf](../references/sources.md#hf-ggml-org-voxtral-mini-3b-2507-gguf) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal).
- **[Granite Speech 3.3 2B](../models/granite-speech-3-3-2b.md).** Community GGUF and ONNX files exist; which runtime loads their audio part was not checked [hf-search-granite-speech-3-3](../references/sources.md#hf-search-granite-speech-3-3).
- **[Qwen3-ASR-1.7B](../models/qwen3-asr-1.7b.md).** 2.17 GB decoder plus 356 MB `mmproj` at Q8_0 for llama.cpp (verified) [hf-ggml-org-qwen3-asr-gguf](../references/sources.md#hf-ggml-org-qwen3-asr-gguf); 4.10 s for the 11 s clip above.
- On an i7-12700K with 8 threads, faster-whisper int8 transcribed 13 min of audio with Whisper small in 1 min 42 s using 1,477 MB of RAM; whisper.cpp fp32 took 2 min 05 s using 1,049 MB (independent measurement) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper).

### GPU models

[Canary-Qwen-2.5B](../models/canary-qwen-2-5b.md), [Granite Speech 3.3 8B](../models/granite-speech-3-3-8b.md), both Kyutai models ([1B en_fr](../models/kyutai-stt-1b-en-fr.md), [2.6B en](../models/kyutai-stt-2-6b-en.md)), [Voxtral Mini 4B Realtime](../models/voxtral-mini-4b-realtime-2602.md), [Phi-4-multimodal](../models/phi-4-multimodal-instruct.md) and [Omnilingual ASR LLM 7B](../models/omniasr-llm-7b-v2.md) need a GPU.

- Voxtral Realtime needs at least 16 GB (verified) [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602).
- Omnilingual LLM 7B needs about 17 GiB (verified) [github-facebookresearch-omnilingual-asr](../references/sources.md#github-facebookresearch-omnilingual-asr).
- Phi-4-multimodal's official ONNX build is GPU-only (verified) [hf-microsoft-phi-4-multimodal-instruct-onnx](../references/sources.md#hf-microsoft-phi-4-multimodal-instruct-onnx).
- Kyutai's runtimes are a PyTorch package, a GPU Rust server and MLX for Apple devices [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling).

### Open ASR averages of the wider field

Averages as published on the cards or in the leaderboard paper (makers' claim or leaderboard figure). They rank English short-form accuracy at large batch on an A100 only.

| Model | Average WER | RTFx |
|---|---:|---:|
| [Canary-Qwen-2.5B](../models/canary-qwen-2-5b.md) | 5.63 | 418 |
| [Granite Speech 3.3 8B](../models/granite-speech-3-3-8b.md) | 5.76 | 145 |
| [Granite Speech 3.3 2B](../models/granite-speech-3-3-2b.md) | 6.00 | 271 |
| [Phi-4-multimodal](../models/phi-4-multimodal-instruct.md) | 6.02 | 151 |
| [Canary-1B-Flash](../models/canary-1b-flash.md) | 6.35 | 1,046 |
| [Kyutai STT 2.6B en](../models/kyutai-stt-2-6b-en.md) | 6.40 | 88 |
| [Moonshine Medium Streaming](../models/moonshine-streaming-medium.md) | 6.65 | 448 |
| [Voxtral Mini 3B](../models/voxtral-mini-3b-2507.md) | 7.05 | 110 |
| [Canary-180M-Flash](../models/canary-180m-flash.md) | 7.12 | 1,233 |
| [distil-large-v3.5](../models/distil-large-v3-5.md) | 7.21 | 202 |
| [Whisper large-v3](../models/whisper-large-v3.md) | 7.44 | 146 |
| [Moonshine Small Streaming](../models/moonshine-streaming-small.md) | 7.84 | 566 |
| [Omnilingual ASR LLM 7B](../models/omniasr-llm-7b-v2.md) | 8.14 | 66 |
| [Whisper small](../models/whisper-small.md) | 8.59 (quoted by Moonshine) | |
| [Moonshine Base](../models/moonshine-base.md) | 9.99 | 566 |
| [Moonshine Tiny Streaming](../models/moonshine-streaming-tiny.md) | 12.01 | 847 |
| [Moonshine Tiny](../models/moonshine-tiny.md) | 12.65 | 753 |
| [Whisper tiny.en](../models/whisper-tiny-en.md) | 12.81 | 348 |
| [MMS-1B-all](../models/mms-1b-all.md) | 22.54 | 231 |

Sources: leaderboard paper v4 of 27 March 2026, or v2 of 8 October 2025 for rows absent from v4, or the cards' eval metadata [arxiv-2510-06961v4](../references/sources.md#arxiv-2510-06961v4) [arxiv-2510-06961v2](../references/sources.md#arxiv-2510-06961v2). Whisper small's 8.59 was seen only in Moonshine's table [github-moonshine-ai-moonshine-vs-whisper](../references/sources.md#github-moonshine-ai-moonshine-vs-whisper). RTFx values measured in different setups range from 3,380 (Parakeet v2, batch 128) to 166 (Qwen3-ASR-0.6B) and say little about single-stream use on a CPU (verified) [hf-nvidia-parakeet-tdt-0.6b-v2](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v2) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b). Full per-set figures are in [../benchmarks/published-results.md](../benchmarks/published-results.md).

## Language coverage

- **Widest.**
  - Omnilingual ASR covers 1,600+ languages; its `lang_ids.py` has 1,668 language-script pairs and 1,648 distinct codes (verified). The makers claim the 7B LLM-ASR system has CER under 10 for 78% of them [github-facebookresearch-omnilingual-asr](../references/sources.md#github-facebookresearch-omnilingual-asr).
  - MMS-1B-all: the card says 1162 languages and its example says 1107 [hf-facebook-mms-1b-all](../references/sources.md#hf-facebook-mms-1b-all).
  - Whisper: 99 languages for the original sizes and 100 for large-v3, which adds Cantonese, verified from the vocabulary formula and large-v3's vocab_size of 51866 [github-openai-whisper-code](../references/sources.md#github-openai-whisper-code) [hf-openai-whisper-large-v3-config](../references/sources.md#hf-openai-whisper-large-v3-config). The large-v3 card itself says 99 [hf-openai-whisper-large-v3](../references/sources.md#hf-openai-whisper-large-v3). OpenAI says the models are strong in only about 10 languages [github-openai-whisper-model-card](../references/sources.md#github-openai-whisper-model-card).
- **Regional.**
  - Nemotron 3.5: 40 language-locales, of which 19 are rated transcription-ready; 13 broad-coverage locales score 22-29% average WER on FLEURS, and 8 more need fine-tuning (makers' claim) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b).
  - Qwen3-ASR: 30 languages and 22 Chinese dialects, with language ID accuracy averaging 96.8% (0.6B) and 97.9% (1.7B) (makers' claim) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b).
  - Canary-1B v2 and Parakeet v3: the same 25 European languages [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3). Canary's Portuguese was trained on European Portuguese.
  - Voxtral Realtime 13 [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602), Voxtral Mini 3B 8 [hf-mistralai-voxtral-mini-3b-2507](../references/sources.md#hf-mistralai-voxtral-mini-3b-2507), Phi-4-multimodal 8 [hf-microsoft-phi-4-multimodal-instruct](../references/sources.md#hf-microsoft-phi-4-multimodal-instruct), Granite Speech 5 for ASR [hf-ibm-granite-speech-3-3-2b](../references/sources.md#hf-ibm-granite-speech-3-3-2b), SenseVoice 5 [hf-funaudiollm-sensevoicesmall](../references/sources.md#hf-funaudiollm-sensevoicesmall), Canary Flash 4 [hf-nvidia-canary-1b-flash](../references/sources.md#hf-nvidia-canary-1b-flash), Kyutai 1B English and French [hf-kyutai-stt-1b-en-fr](../references/sources.md#hf-kyutai-stt-1b-en-fr).
- **English only.** Nemotron Speech Streaming EN, Parakeet TDT v2, Whisper tiny.en, distil-large-v3.5, the English Moonshine checkpoints, Canary-Qwen-2.5B and Kyutai 2.6B. Moonshine publishes separate monolingual streaming checkpoints for Arabic, German, Japanese, Mandarin, Spanish, Tagalog and Vietnamese, and says single-language models are more accurate at the same size [github-moonshine-ai-moonshine-docs-models](../references/sources.md#github-moonshine-ai-moonshine-docs-models).
- **Translation.** Canary-1B v2 translates from 24 languages into English and from English into 24 (FLEURS X→en COMET 79.30 / BLEU 29.08; en→X COMET 84.56 / BLEU 29.4, makers' claim) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2). Whisper's multilingual checkpoints translate into English, but turbo does not [github-openai-whisper](../references/sources.md#github-openai-whisper). Canary Flash, Granite and Phi-4 also translate [hf-nvidia-canary-180m-flash](../references/sources.md#hf-nvidia-canary-180m-flash) [hf-ibm-granite-speech-3-3-2b](../references/sources.md#hf-ibm-granite-speech-3-3-2b) [hf-microsoft-phi-4-multimodal-instruct](../references/sources.md#hf-microsoft-phi-4-multimodal-instruct). Parakeet, Qwen3-ASR and both Nemotron models do not.

Language support on a card is not accuracy in that language: every multilingual figure above comes from the makers' own evaluation sets, and the gap between the best and the weakest supported languages is large (for example Voxtral Realtime's FLEURS WER is 3.31% for Spanish and 22.53% for Arabic at 480 ms delay, makers' claim) [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602).

## Licences that limit commercial use

| Licence | Models | What it limits |
|---|---|---|
| CC-BY-NC-4.0 | MMS-1B-all | no commercial use without permission (verified) [hf-facebook-mms-1b-all](../references/sources.md#hf-facebook-mms-1b-all); Omnilingual ASR (Apache-2.0) is the permissive successor [github-facebookresearch-omnilingual-asr](../references/sources.md#github-facebookresearch-omnilingual-asr) |
| Moonshine Community License | only the legacy non-streaming, non-English Tiny and Base models | research and non-commercial use, commercial use only below US$1M of annual revenue; all English and all streaming Moonshine models are MIT (verified) [github-moonshine-ai-moonshine](../references/sources.md#github-moonshine-ai-moonshine) |
| FunASR Model License | SenseVoice-Small | commercial use with attribution, but the licence ends on breach, including a clause against "denigration" of the software, and Alibaba may revise it, with continued use counting as acceptance (verified) [github-modelscope-funasr-model-license](../references/sources.md#github-modelscope-funasr-model-license) |
| AGPL-3.0 | the happyme531 RKNN2 conversion of SenseVoice | copyleft applies to that conversion, unlike the model itself [hf-happyme531-sensevoicesmall-rknn2](../references/sources.md#hf-happyme531-sensevoicesmall-rknn2) |
| NVIDIA Open Model License | Nemotron Speech Streaming EN | not a standard open-source licence; the card says commercial use is allowed, the agreement's terms were not reviewed here [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b) |
| OpenMDW-1.1 | Nemotron 3.5 ASR Streaming | the card says it is ready for commercial use; the licence text was not reviewed here [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b) |

- CC-BY-4.0 (Canary, Parakeet, Kyutai) allows commercial use with attribution [hf-nvidia-canary-180m-flash](../references/sources.md#hf-nvidia-canary-180m-flash) [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling).
- Apache-2.0 (Qwen3-ASR, Voxtral, Granite, Omnilingual) and MIT (Whisper, distil-whisper, the MIT Moonshine models, Phi-4-multimodal) impose no real limits.
- Whisper's GitHub README says code and weights are MIT [github-openai-whisper](../references/sources.md#github-openai-whisper), while the Hugging Face cards' licence field says apache-2.0 [hf-openai-whisper-tiny](../references/sources.md#hf-openai-whisper-tiny). Both are permissive.
- Mistral's Voxtral Mini Transcribe V2 is API-only; only the Realtime model has open weights [mistral-voxtral-transcribe-2](../references/sources.md#mistral-voxtral-transcribe-2).

## Open questions

- The current Open ASR Leaderboard rows: its results could not be loaded, so no average on this page is from the May 2026 leaderboard.
- No leaderboard figures were found for Whisper base or medium, Kyutai 1B, Voxtral Realtime, SenseVoice, Omnilingual CTC 300M or Nemotron 3.5 (only FLEURS). Canary-180M-Flash has only its card's 7.12.
- Whether NeMo-Speech.cpp's converter accepts the Canary-1B v2 checkpoint; its list names only Canary 1B and 1B-flash [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models).
- Which Canary version NVIDIA's Speech NIM profile "Canary 1b Multilingual" is [nvidia-nim-asr-support-matrix](../references/sources.md#nvidia-nim-asr-support-matrix).
- Whether Parakeet TDT v3's API returns the language it detects.
- No ARM CPU or NPU timings for Parakeet, Nemotron, Canary Flash, Omnilingual or distil-large-v3.5, and no RKNN build of Moonshine or of the six candidates.
- Parameter counts disagree between cards and Hub metadata: Moonshine Tiny Streaming 34M vs 44.1M; Granite "2b"/"8b" about 3B/9B on the Hub; Voxtral Mini "3B" 4.7B total in the paper.
- No source in this collection measures recognition of names, numbers or technical vocabulary for any model here.
- The terms of the NVIDIA Open Model License and OpenMDW-1.1.

Last verified: 2027-01-01
