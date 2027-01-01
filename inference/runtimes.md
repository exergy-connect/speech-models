# Runtimes and hardware back ends

This page maps the deployment landscape for the speech and language models in the data: which runtimes exist, what hardware they reach, and which of the core speech recognizers each one runs. It ends with a table of runtime against ASR family. File formats and quantization levels are on [gguf.md](gguf.md) and [quantization.md](quantization.md).

## GGUF and ggml

### llama.cpp (libmtmd)

- Audio goes in through a separate `mmproj` GGUF next to the decoder GGUF (verified) [llama-cpp-docs-multimodal](../references/sources.md#llama-cpp-docs-multimodal).
- ggml-org publishes pre-quantized audio models: Ultravox 0.5 (1B, 8B), Voxtral Mini 3B 2507, Qwen3-ASR 0.6B and 1.7B, Qwen2.5-Omni 3B/7B, Qwen3-Omni 30B-A3B and Gemma 4 E2B/E4B. Qwen2-Audio and SeaLLM-Audio work, but ggml-org ships no pre-quantized files for them because results were poor. The docs warn of heavy development and breaking changes (verified) [llama-cpp-docs-multimodal](../references/sources.md#llama-cpp-docs-multimodal).
- llama.cpp has no FastConformer (Canary or Parakeet) recognizer: its only Parakeet encoder is inside Nemotron 3 Nano Omni, and Whisper-style encoders appear only inside other audio LLMs. It does not run Whisper, Parakeet, Canary or Nemotron ASR (verified) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal) [github-ggml-org-llama-cpp-prs](../references/sources.md#github-ggml-org-llama-cpp-prs).
- Ollama's audio page names only Gemma 4 E2B; no documented Whisper or Parakeet support was found (open question) [ollama-docs-audio](../references/sources.md#ollama-docs-audio).

### whisper.cpp

- Runs Whisper only, with integer quantization (verified) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).
- Back ends: CPU SIMD, CUDA, Vulkan, Metal, ROCm, an OpenVINO encoder, a Core ML or ANEForge encoder on Apple, Ryzen AI and Ascend NPUs, and WebAssembly (verified) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).
- Bundles Silero VAD v6.2.0 as ggml (verified) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).

### NeMo-Speech.cpp (NVIDIA, official)

- NVIDIA's official local runtime: C++ on ggml, code under Apache-2.0 (verified) [github-nvidia-nemo-speech-cpp](../references/sources.md#github-nvidia-nemo-speech-cpp).
- NVIDIA publishes Q8_0 GGUFs for it in its own model repositories: Parakeet TDT 0.6B v3, Nemotron Speech Streaming EN and Nemotron 3.5 ASR Streaming (verified); Nemotron 3.5 is its default model (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models).
- Canary-1B v2 is not on its list; only Canary 1B and 1B-flash, through user conversion and offline only (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models).
- It rejects streaming requests for Parakeet TDT v3 (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models).
- Nemotron Speech Streaming EN at 160 ms chunks, Q8_0: 2.3 ms per chunk on an RTX 4090 and 27.0 ms on an i7-11700K with 8 threads (makers' claim) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark).

### transcribe.cpp (community)

- The GGUF route for non-Whisper ASR: Canary (180m-flash, 1b, 1b-flash, 1b-v2), Parakeet CTC/RNNT/TDT, Nemotron streaming, Moonshine, SenseVoice, Qwen3-ASR, Voxtral and more, on Metal, Vulkan, CUDA and CPU (verified) [github-handy-computer-transcribe-cpp](../references/sources.md#github-handy-computer-transcribe-cpp).
- Its Canary-1B-v2 input is limited to about 400 s per call [transcribe-cpp-docs-canary](../references/sources.md#transcribe-cpp-docs-canary).
- It ran the same 11.0 s clip through all eight core models on one laptop CPU; see the CPU section below.

## ONNX Runtime and its ecosystem

- **Execution providers.** With no status label: CPU, CUDA, TensorRT, OpenVINO, DirectML, QNN, NNAPI, XNNPACK, WebGPU. Marked preview: CoreML and Rockchip RKNPU (verified) [onnxruntime-docs-execution-providers](../references/sources.md#onnxruntime-docs-execution-providers).
- **ONNX Runtime Web** runs WASM, WebGPU and WebNN. WASM covers all operators; WebGPU and WebNN cover only a subset, which may force fallbacks (verified) [onnxruntime-docs-web](../references/sources.md#onnxruntime-docs-web).
- **sherpa-onnx** offers streaming and offline ASR, VAD, TTS and diarization, from WebAssembly up to Android and iOS, with RKNN, QNN, Ascend, Axera and Intel NPU support (verified) [github-k2-fsa-sherpa-onnx](../references/sources.md#github-k2-fsa-sherpa-onnx). Its NeMo models include Parakeet TDT 0.6B v3 int8 (encoder weights 583 MB, 25 languages), Parakeet TDT 0.6B v2 and canary-180m-flash (en, de, es, fr); Canary-1B-v2 is not documented (verified) [sherpa-onnx-docs-nemo-transducer](../references/sources.md#sherpa-onnx-docs-nemo-transducer) [sherpa-onnx-docs-nemo-canary](../references/sources.md#sherpa-onnx-docs-nemo-canary). It publishes 560 ms int8 streaming packages of both Nemotron streaming models (verified) [sherpa-onnx-nemo-index](../references/sources.md#sherpa-onnx-nemo-index). For Parakeet it offers only VAD-based "simulated streaming" (verified) [sherpa-onnx-nemo-transducer](../references/sources.md#sherpa-onnx-nemo-transducer).
- **onnx-asr** (istupakov) publishes FP32, fp16 and int8 exports of Canary v2, Parakeet v2 and v3, and Qwen3-ASR-0.6B (verified) [github-istupakov-onnx-asr-models](../references/sources.md#github-istupakov-onnx-asr-models) [hf-istupakov-onnx-files](../references/sources.md#hf-istupakov-onnx-files). No ONNX export published by NVIDIA was found (verified).
- **Transformers.js** runs ONNX in the browser: WASM defaults to q8 and WebGPU to fp32, with fp16 and q4 also available. Audio models include Whisper, Moonshine, Parakeet, Wav2Vec2, Voxtral and Cohere ASR (verified) [github-huggingface-transformers-js](../references/sources.md#github-huggingface-transformers-js).

## NVIDIA stacks: TensorRT, TensorRT-LLM, Riva, NIM and native CUDA

- **TensorRT 11.x** builds GPU-specific engines from ONNX or Torch-TensorRT and has Jetson builds (verified) [github-nvidia-tensorrt](../references/sources.md#github-nvidia-tensorrt). TensorRT recipes for Nemotron 3.5 exist in FP16 only; the Edge-LLM recipe is experimental and runs at batch 1 (verified) [nvidia-tensorrt-model-connect-nemotron](../references/sources.md#nvidia-tensorrt-model-connect-nemotron) [nvidia-tensorrt-edge-llm-nemotron35](../references/sources.md#nvidia-tensorrt-edge-llm-nemotron35).
- **TensorRT-LLM** lists Whisper and several audio-input multimodal LLMs, but no Canary or Parakeet (verified) [tensorrt-llm-docs-supported-models](../references/sources.md#tensorrt-llm-docs-supported-models).
- **Riva.** The 2.26 SDK is embedded-only (Jetson Thor), with Parakeet CTC/RNNT, Nemotron ASR and Magpie TTS. In 2.19, Canary and Whisper were data-center only (verified) [nvidia-riva-support-matrix](../references/sources.md#nvidia-riva-support-matrix).
- **NIM speech** serves (verified) [nvidia-nim-speech-asr-models](../references/sources.md#nvidia-nim-speech-asr-models):

  | Model | Mode |
  |---|---|
  | Parakeet CTC | streaming and offline |
  | Parakeet TDT English | offline |
  | Parakeet RNNT multilingual | streaming and offline |
  | Whisper Large v3 | offline |
  | Canary 1B | offline |
  | Nemotron ASR Streaming | streaming only |
  | Nemotron Transcribe | offline |

  The NIM support matrix updated 2026-11-30 lists Parakeet 0.6b TDT English and multi (offline FP16), Nemotron ASR Streaming en-US (streaming INT8), "Canary 1b Multilingual" (offline, version not stated) and Whisper large-v3 but not turbo; Nemotron 3.5 is not listed (verified) [nvidia-nim-asr-support-matrix](../references/sources.md#nvidia-nim-asr-support-matrix).
- **Native CUDA in PyTorch** (all verified):
  - NeMo is the reference for Canary, Parakeet and Nemotron [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech).
  - Transformers implements Parakeet CTC/RNNT/TDT, Canary-1B-v2 and Qwen3-ASR [hf-transformers-doc-parakeet](../references/sources.md#hf-transformers-doc-parakeet) [hf-transformers-doc-canary](../references/sources.md#hf-transformers-doc-canary) [hf-transformers-doc-qwen3-asr](../references/sources.md#hf-transformers-doc-qwen3-asr).
  - vLLM serves Whisper, Canary-1B-v2, Qwen3-ASR, Voxtral and Granite Speech; Parakeet TDT runs only through a third-party plugin. Its realtime WebSocket endpoint serves Qwen3-ASR 0.6B and Voxtral Realtime [vllm-docs-supported-models](../references/sources.md#vllm-docs-supported-models).
- **CTranslate2 and faster-whisper** run Whisper on CPU or CUDA with INT8 [github-opennmt-ctranslate2](../references/sources.md#github-opennmt-ctranslate2) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper). On 13 minutes of audio with Whisper large-v2 on an RTX 3070 Ti, beam 5 (makers' claim, the project's own benchmark) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper):

  | Precision | Time | VRAM |
  |---|---:|---:|
  | fp16 | 1m03s | 4525 MB |
  | int8 | 59s | 2926 MB |
  | int8, batch 8 | 16s | 4500 MB |

## CPU only

Whisper small on an i7-12700K, 8 threads, 13 minutes of audio (makers' claim, the faster-whisper project's benchmark) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper):

| Runtime and precision | Time | RAM |
|---|---:|---:|
| faster-whisper int8 | 1m42s | 1477 MB |
| whisper.cpp fp32 | 2m05s | 1049 MB |

Same 11.0 s clip, transcribe.cpp CPU backend, Q8_0, AMD Ryzen 7 PRO 4750U, 2026-09-14. This is the only comparison found with identical audio and hardware for all eight core models (independent measurement) [transcribe-cpp-parakeet-tdt-0.6b-v2](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v2) [transcribe-cpp-parakeet-tdt-0.6b-v3](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v3) [transcribe-cpp-nemotron-speech-streaming-en-0.6b](../references/sources.md#transcribe-cpp-nemotron-speech-streaming-en-0.6b) [transcribe-cpp-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#transcribe-cpp-nemotron-3.5-asr-streaming-0.6b) [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) [transcribe-cpp-qwen3-asr-0.6b](../references/sources.md#transcribe-cpp-qwen3-asr-0.6b) [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b) [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo):

| Model | Time | Real-time factor |
|---|---:|---:|
| Parakeet v2 | 696 ms | 15.8× |
| Parakeet v3 | 729 ms | 15.1× |
| Nemotron EN (offline) | 743 ms | 14.8× |
| Nemotron 3.5 | 951 ms | 11.6× |
| Canary v2 | 1.15 s | 9.5× |
| Qwen3-ASR-0.6B | 1.86 s | 5.9× |
| Qwen3-ASR-1.7B | 4.10 s | 2.7× |
| Whisper turbo | 9.85 s | 1.1× |

[micro-root](../systems/micro-root.md)'s CPU paths: on the T480 (AVX2), Canary, Qwen3-ASR with AVX2 8-bit dot products, and Whisper; on the Orange Pi 5B, Qwen3-ASR with SDOT. The AVX2 path is needed for Whisper tiny.en drafting for Qwen3-ASR (verified) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme). Canary Q8_0 on a 4.225 s English clip, median, model load excluded: 1,130.5 ms on the T480's i7-8650U CPU and 488 ms with the prepacked MX150 build (verified) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary).

## In the browser: WebAssembly and WebGPU

All verified:

- whisper.cpp has a WebAssembly build [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).
- sherpa-onnx has WebAssembly demos: Zipformer and Paraformer streaming, SenseVoice, Whisper tiny.en, Moonshine tiny, Silero VAD, Piper and Matcha TTS [github-k2-fsa-sherpa-onnx](../references/sources.md#github-k2-fsa-sherpa-onnx).
- Transformers.js runs on WASM or WebGPU [github-huggingface-transformers-js](../references/sources.md#github-huggingface-transformers-js); onnx-community publishes Whisper turbo for it [hf-onnx-community-whisper-large-v3-turbo](../references/sources.md#hf-onnx-community-whisper-large-v3-turbo).
- ExecuTorch has experimental WebAssembly and WebGPU backends [github-pytorch-executorch](../references/sources.md#github-pytorch-executorch).
- micro-root's Piper runs in the browser through piper-wasm [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme).
- ONNX Runtime Web's WebGPU operator subset is limited [onnxruntime-docs-web](../references/sources.md#onnxruntime-docs-web).

## NPUs

### Rockchip RKNN

- rknn_model_zoo speech examples, all FP16 with fixed-length inputs: wav2vec2 base 960h (20 s), Whisper base (20 s), streaming Zipformer zh-en, YAMNet (3 s) and MMS-TTS English (verified) [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo). It has nothing for the eight core models.
- RTF on one RK3588 NPU core at maximum NPU frequency, excluding pre- and post-processing (makers' claim) [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo):

  | Model | RTF |
  |---|---:|
  | wav2vec2 | 0.095 |
  | Whisper base | 0.196 |
  | Zipformer | 0.059 |
  | MMS-TTS | 0.108 |

- sherpa-onnx has RKNN models for RK3588: streaming Zipformer, SenseVoice and a Paraformer (verified) [sherpa-onnx-docs-rknn](../references/sources.md#sherpa-onnx-docs-rknn).
- RKNN-LLM runs Gemma 4 E2B with an RKNN audio encoder (verified) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm).
- micro-root on the RK3588: Canary's encoder products, cross-attention keys and values, and subsampling run in INT8 on the NPU, which takes 70% of feed-forward and head rows while the Cortex-A76 cores take the rest. Whisper medium runs its large FP16 projections on the NPU. Qwen3-ASR uses FP16 products in the LoRA engine; an exact INT8 convolution tile was slower than the CPU (verified) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme).

### Apple Core ML, Neural Engine and MLX

All verified:

- WhisperKit runs Whisper in Core ML, including a 626 MB compressed large-v3 turbo [github-argmaxinc-whisperkit](../references/sources.md#github-argmaxinc-whisperkit).
- FluidAudio runs Parakeet TDT v3, Silero VAD, Sortformer and Kokoro on the Neural Engine [github-fluidinference-fluidaudio](../references/sources.md#github-fluidinference-fluidaudio).
- whisper.cpp can use Core ML or ANEForge encoders [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).
- mlx-audio runs on the Apple GPU through MLX rather than the Neural Engine [github-blaizzy-mlx-audio](../references/sources.md#github-blaizzy-mlx-audio) [github-ml-explore-mlx](../references/sources.md#github-ml-explore-mlx). It covers Whisper turbo, Qwen3-ASR (8-bit), Parakeet v2 and v3, Canary, and both Nemotron models [github-blaizzy-mlx-audio](../references/sources.md#github-blaizzy-mlx-audio); parakeet-mlx defaults to `mlx-community/parakeet-tdt-0.6b-v3` [github-senstella-parakeet-mlx](../references/sources.md#github-senstella-parakeet-mlx).

### Qualcomm and Intel

- Whisper-Small is published as QNN context binaries and precompiled QNN ONNX (float) (verified) [hf-qualcomm-whisper-small](../references/sources.md#hf-qualcomm-whisper-small). On Snapdragon X Elite the encoder takes 118 ms and the decoder 10.4 ms per token (makers' claim) [hf-qualcomm-whisper-small](../references/sources.md#hf-qualcomm-whisper-small).
- sherpa-onnx, the ONNX Runtime QNN execution provider and ExecuTorch's Qualcomm backend are other Qualcomm routes (verified) [github-k2-fsa-sherpa-onnx](../references/sources.md#github-k2-fsa-sherpa-onnx) [onnxruntime-docs-execution-providers](../references/sources.md#onnxruntime-docs-execution-providers) [github-pytorch-executorch](../references/sources.md#github-pytorch-executorch).
- Intel NPUs are reached through OpenVINO and OpenVINO GenAI's Whisper pipeline (verified) [github-openvinotoolkit-openvino](../references/sources.md#github-openvinotoolkit-openvino) [github-openvinotoolkit-openvino-genai](../references/sources.md#github-openvinotoolkit-openvino-genai).

## Which runtime runs which ASR family

Key: ✓ = documented by the runtime or by the model's maker. c = community code. – = not found. n/r = not recorded in the notes. Sources as in the sections above.

| Family | NeMo | NeMo-Speech.cpp | Transformers | vLLM | llama.cpp | whisper.cpp | transcribe.cpp | sherpa-onnx | Transformers.js | MLX (mlx-audio) | Core ML | RKNN | micro-root |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Canary-1B-v2 | ✓ | – (1B and 1B-flash only) | ✓ | ✓ | – | – | c | – (180m-flash only) | – | c | – | – | ✓ (own) |
| Parakeet TDT 0.6B v3 | ✓ | ✓ (offline) | ✓ | plugin | – | – | c | ✓ (int8) | ✓ (family) | c | c (FluidAudio) | – | – |
| Nemotron streaming | ✓ | ✓ | – | plugin (3.5) | – | – | c | ✓ (560 ms int8) | – | c | – | – | – |
| Whisper | – | n/r | ✓ | ✓ | – | ✓ | c | ✓ | ✓ | c | c (WhisperKit) | ✓ (base, zoo) | ✓ (medium, tiny.en) |
| Qwen3-ASR | – | n/r | ✓ | ✓ (incl. realtime) | ✓ | – | c | listed | – | c | – | – | ✓ (own) |

## Sources

[llama-cpp-docs-multimodal](../references/sources.md#llama-cpp-docs-multimodal) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal) [github-ggml-org-llama-cpp-prs](../references/sources.md#github-ggml-org-llama-cpp-prs) [ollama-docs-audio](../references/sources.md#ollama-docs-audio) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp) [github-nvidia-nemo-speech-cpp](../references/sources.md#github-nvidia-nemo-speech-cpp) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark) [github-handy-computer-transcribe-cpp](../references/sources.md#github-handy-computer-transcribe-cpp) [transcribe-cpp-docs-canary](../references/sources.md#transcribe-cpp-docs-canary) [onnxruntime-docs-execution-providers](../references/sources.md#onnxruntime-docs-execution-providers) [onnxruntime-docs-web](../references/sources.md#onnxruntime-docs-web) [github-k2-fsa-sherpa-onnx](../references/sources.md#github-k2-fsa-sherpa-onnx) [sherpa-onnx-docs-nemo-transducer](../references/sources.md#sherpa-onnx-docs-nemo-transducer) [sherpa-onnx-docs-nemo-canary](../references/sources.md#sherpa-onnx-docs-nemo-canary) [sherpa-onnx-nemo-index](../references/sources.md#sherpa-onnx-nemo-index) [sherpa-onnx-nemo-transducer](../references/sources.md#sherpa-onnx-nemo-transducer) [github-istupakov-onnx-asr-models](../references/sources.md#github-istupakov-onnx-asr-models) [hf-istupakov-onnx-files](../references/sources.md#hf-istupakov-onnx-files) [github-huggingface-transformers-js](../references/sources.md#github-huggingface-transformers-js) [hf-onnx-community-whisper-large-v3-turbo](../references/sources.md#hf-onnx-community-whisper-large-v3-turbo) [github-nvidia-tensorrt](../references/sources.md#github-nvidia-tensorrt) [nvidia-tensorrt-model-connect-nemotron](../references/sources.md#nvidia-tensorrt-model-connect-nemotron) [nvidia-tensorrt-edge-llm-nemotron35](../references/sources.md#nvidia-tensorrt-edge-llm-nemotron35) [tensorrt-llm-docs-supported-models](../references/sources.md#tensorrt-llm-docs-supported-models) [nvidia-riva-support-matrix](../references/sources.md#nvidia-riva-support-matrix) [nvidia-nim-speech-asr-models](../references/sources.md#nvidia-nim-speech-asr-models) [nvidia-nim-asr-support-matrix](../references/sources.md#nvidia-nim-asr-support-matrix) [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech) [hf-transformers-doc-parakeet](../references/sources.md#hf-transformers-doc-parakeet) [hf-transformers-doc-canary](../references/sources.md#hf-transformers-doc-canary) [hf-transformers-doc-qwen3-asr](../references/sources.md#hf-transformers-doc-qwen3-asr) [vllm-docs-supported-models](../references/sources.md#vllm-docs-supported-models) [github-opennmt-ctranslate2](../references/sources.md#github-opennmt-ctranslate2) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary) [github-pytorch-executorch](../references/sources.md#github-pytorch-executorch) [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo) [sherpa-onnx-docs-rknn](../references/sources.md#sherpa-onnx-docs-rknn) [github-airockchip-rknn-llm](../references/sources.md#github-airockchip-rknn-llm) [github-argmaxinc-whisperkit](../references/sources.md#github-argmaxinc-whisperkit) [github-fluidinference-fluidaudio](../references/sources.md#github-fluidinference-fluidaudio) [github-blaizzy-mlx-audio](../references/sources.md#github-blaizzy-mlx-audio) [github-ml-explore-mlx](../references/sources.md#github-ml-explore-mlx) [github-senstella-parakeet-mlx](../references/sources.md#github-senstella-parakeet-mlx) [hf-qualcomm-whisper-small](../references/sources.md#hf-qualcomm-whisper-small) [github-openvinotoolkit-openvino](../references/sources.md#github-openvinotoolkit-openvino) [github-openvinotoolkit-openvino-genai](../references/sources.md#github-openvinotoolkit-openvino-genai)

## Open questions

- Two reads of sherpa-onnx disagree on the Nemotron streaming models: its NeMo index lists 560 ms int8 packages of both, while the model docs read for the runtime survey showed streaming Nemotron only in third-party app descriptions. The table follows the index.
- Whether sherpa-onnx has Qwen3-ASR, or any RKNN build of the core models; the pre-trained models page was read only up to 100,000 characters.
- Which Canary version the NIM profile "Canary 1b Multilingual" is.
- Whether NeMo-Speech.cpp's converter accepts the Canary-1B v2 checkpoint.

Last verified: 2027-01-01
