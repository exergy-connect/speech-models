# GGUF files for the core speech recognizers

This page lists the GGUF (and ggml) files that exist for the core speech-recognition models, separates files the makers publish from community conversions, gives the measured WER cost of each quantization level, and explains why [micro-root](../systems/micro-root.md)'s own `VOICE_Canary-1B-v2-Q8_0.gguf`-style file is not interchangeable with the others. Runtimes are on [runtimes.md](runtimes.md); quantization methods in general on [quantization.md](quantization.md).

## Official against community files

| Model | Official GGUF (maker) | Runtime for the official file | Community GGUF |
|---|---|---|---|
| [Canary-1B v2](../models/canary-1b-v2.md) | none | – | transcribe.cpp (F32 to Q4_K_M); micro-root's own Q8_0 |
| [Parakeet TDT 0.6B v3](../models/parakeet-tdt-0.6b-v3.md) | NVIDIA, `parakeet-tdt-0.6b-v3.q8_0.gguf`, 714 MB | NeMo-Speech.cpp | transcribe.cpp |
| [Parakeet TDT 0.6B v2](../models/parakeet-tdt-0.6b-v2.md) | none found | – | transcribe.cpp |
| [Nemotron Speech Streaming EN 0.6B](../models/nemotron-speech-streaming-en-0.6b.md) | NVIDIA, `nemotron-speech-streaming-en-0.6b.q8_0.gguf`, 700 MB | NeMo-Speech.cpp | transcribe.cpp |
| [Nemotron 3.5 ASR Streaming 0.6B](../models/nemotron-3.5-asr-streaming-0.6b.md) | NVIDIA, `nemotron-3.5-asr-streaming-0.6b.q8_0.gguf`, 742 MB | NeMo-Speech.cpp | transcribe.cpp |
| [Whisper large-v3-turbo](../models/whisper-large-v3-turbo.md) | ggml format (not GGUF) from ggerganov, whisper.cpp's author | whisper.cpp | transcribe.cpp |
| [Qwen3-ASR-0.6B](../models/qwen3-asr-0.6b.md), [Qwen3-ASR-1.7B](../models/qwen3-asr-1.7b.md) | ggml-org (llama.cpp's organization): decoder plus `mmproj` | llama.cpp | transcribe.cpp |

Sources: NVIDIA files (verified) [hf-nvidia-parakeet-tdt-0.6b-v3-files](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3-files) [hf-nvidia-nemotron-speech-streaming-en-0.6b-files](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b-files) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b-files](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b-files); NeMo-Speech.cpp (verified) [github-nvidia-nemo-speech-cpp](../references/sources.md#github-nvidia-nemo-speech-cpp); whisper.cpp files [hf-ggerganov-whisper-cpp](../references/sources.md#hf-ggerganov-whisper-cpp); ggml-org Qwen3-ASR files [hf-ggml-org-qwen3-asr-gguf](../references/sources.md#hf-ggml-org-qwen3-asr-gguf) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal); transcribe.cpp [github-transcribe-cpp](../references/sources.md#github-transcribe-cpp). The ggml-org and ggerganov files come from the runtime's makers, not the model's makers.

## NVIDIA's files and converter

- NeMo-Speech.cpp is NVIDIA's official local runtime, C++ on ggml, code under Apache-2.0 (verified) [github-nvidia-nemo-speech-cpp](../references/sources.md#github-nvidia-nemo-speech-cpp).
- The converter writes Q8_0 by default and can also write BF16, F16, Q6_K, Q5_K, Q4_K, NVFP4 and MXFP4. Tensors that do not align fall back to F16 (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models).
- In cache-aware RNN-T Q8_0 exports it keeps the pointwise-convolution weights in F16, because quantizing them caused long runs of blank output. GGUFs made before this fix must be regenerated from the .nemo file (verified) [github-nvidia-nemo-speech-cpp-conversion](../references/sources.md#github-nvidia-nemo-speech-cpp-conversion).
- Canary-1B v2 is not on NeMo-Speech.cpp's list; only Canary 1B and 1B-flash, through user conversion and offline only (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models).

## transcribe.cpp: quantization levels and their WER cost

transcribe.cpp (handy-computer) publishes F32, F16, Q8_0, Q6_K, Q5_K_M and Q4_K_M GGUFs for all eight core models, each page giving LibriSpeech test-clean WER per quantization [github-transcribe-cpp](../references/sources.md#github-transcribe-cpp). Q4_K_M costs at most about 0.2 WER points on test-clean, except for Qwen3-ASR-1.7B (1.62 → 1.81) (independent measurement, self-reported by the porter):

| Model | Q8_0 WER, size | Q4_K_M WER, size | Source |
|---|---|---|---|
| Canary-1B v2 | 1.91%, 1.14 GB | 1.91%, 735 MB | [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) |
| Parakeet v3 | 1.94% | 1.98%, 485 MB | [transcribe-cpp-parakeet-tdt-0.6b-v3](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v3) |
| Parakeet v2 | 1.69% | 1.72% | [transcribe-cpp-parakeet-tdt-0.6b-v2](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v2) |
| Nemotron EN | 2.31% | 2.38% | [transcribe-cpp-nemotron-speech-streaming-en-0.6b](../references/sources.md#transcribe-cpp-nemotron-speech-streaming-en-0.6b) |
| Whisper turbo | 2.01% | 2.04%, 536 MB | [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo) |
| Qwen3-ASR-0.6B | 2.11% | 2.26% | [transcribe-cpp-qwen3-asr-0.6b](../references/sources.md#transcribe-cpp-qwen3-asr-0.6b) |
| Qwen3-ASR-1.7B | 1.62% | 1.81% | [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b) |

For Canary-1B-v2 the F16 file is 1.97 GB at 1.92% WER, batch 1 (independent measurement) [transcribe-cpp-docs-canary](../references/sources.md#transcribe-cpp-docs-canary). transcribe.cpp measured 1.92% (F32) and 1.91% (Q8_0) with greedy decoding, against the card's self-reported 2.18%, and puts the gap down to scoring differences (independent measurement) [transcribe-cpp-docs-canary](../references/sources.md#transcribe-cpp-docs-canary).

Two errors on transcribe.cpp's own pages (verified):

- Its Canary family page calls Canary-1B v2 weights Apache-2.0; the v2 page and NVIDIA say CC-BY-4.0 [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2).
- Its Whisper turbo page says both that turbo does and does not translate; turbo does not [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo) [github-openai-whisper](../references/sources.md#github-openai-whisper).

## whisper.cpp files for Whisper turbo

ggml-format files published by ggerganov [hf-ggerganov-whisper-cpp](../references/sources.md#hf-ggerganov-whisper-cpp):

| File | Size |
|---|---:|
| f16 | 1.62 GB |
| q8_0 | 874 MB |
| q5_0 | 574 MB (547 MiB) |
| Core ML encoder, zipped | 1.17 GB |

## llama.cpp files for Qwen3-ASR

You need a decoder file plus an `mmproj` encoder file [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal) [hf-ggml-org-qwen3-asr-gguf](../references/sources.md#hf-ggml-org-qwen3-asr-gguf):

| Model | Decoder Q8_0 | mmproj Q8_0 |
|---|---:|---:|
| Qwen3-ASR-0.6B | 805 MB | 214 MB |
| Qwen3-ASR-1.7B | 2.17 GB | 356 MB |

llama.cpp advises keeping `mmproj` projectors at bf16 or q8, because their quality sets the quality of the LLM's input (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize).

## micro-root's own Canary GGUF

- micro-root converts the pinned safetensors with its own numpy-only converter into one Q8_0 GGUF of 1,044,813,184 bytes. Matrices are Q8_0; mel filters, convolutions, norms and biases stay f32; batch-norm is folded into the depthwise kernel (verified) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme).
- A prepacked MX150 variant of the same size is tagged `canary-mx150-v1`, so a portable loader will not misread it (verified) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme).
- micro-root runs the file with its own Zig code, not ggml (verified) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme).
- It is about 95 MB smaller than transcribe.cpp's Q8_0 (1.14 GB). The likely reason is that micro-root leaves out the auxiliary CTC timestamp model, which NVIDIA says can be removed to save memory [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2); the tensor lists were not compared (open question).

### Why it is not interchangeable

This collection's reading of the verified facts: a GGUF file is a container, and which tensors it holds, how they are named and how they are packed are chosen by the converter that wrote it and expected by the runtime that reads it. micro-root's file folds batch-norm into the depthwise kernel, keeps a specific set of tensors in f32, likely omits the timestamp model, and has a prepacked variant marked with its own tag; it is read by micro-root's Zig code rather than by ggml. A micro-root GGUF and a transcribe.cpp GGUF of the same model should therefore not be assumed interchangeable, and neither runs in llama.cpp, which has no FastConformer support (verified for micro-root's layout [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme) and for llama.cpp's model list [llama-cpp-docs-multimodal](../references/sources.md#llama-cpp-docs-multimodal); whether the two Canary layouts match is an open question). To move between runtimes, convert again from the original checkpoint with that runtime's own converter.

## Other formats, for comparison

- ONNX: istupakov's int8 Canary v2 export is about 1.03 GB and Parakeet v3 int8 about 660 MB (verified) [github-istupakov-onnx-asr-models](../references/sources.md#github-istupakov-onnx-asr-models) [hf-istupakov-onnx-files](../references/sources.md#hf-istupakov-onnx-files); sherpa-onnx's Parakeet TDT 0.6B v3 int8 encoder weights are 583 MB (verified) [sherpa-onnx-docs-nemo-transducer](../references/sources.md#sherpa-onnx-docs-nemo-transducer).
- CTranslate2: faster-whisper maps "turbo" to `mobiuslabsgmbh/faster-whisper-large-v3-turbo` (1.62 GB) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper) [hf-mobiuslabsgmbh-faster-whisper-large-v3-turbo](../references/sources.md#hf-mobiuslabsgmbh-faster-whisper-large-v3-turbo).
- Core ML: WhisperKit publishes a 626 MB compressed turbo build [github-argmaxinc-whisperkit](../references/sources.md#github-argmaxinc-whisperkit).

## Sources

[hf-nvidia-parakeet-tdt-0.6b-v3-files](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3-files) [hf-nvidia-nemotron-speech-streaming-en-0.6b-files](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b-files) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b-files](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b-files) [github-nvidia-nemo-speech-cpp](../references/sources.md#github-nvidia-nemo-speech-cpp) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models) [github-nvidia-nemo-speech-cpp-conversion](../references/sources.md#github-nvidia-nemo-speech-cpp-conversion) [github-transcribe-cpp](../references/sources.md#github-transcribe-cpp) [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) [transcribe-cpp-docs-canary](../references/sources.md#transcribe-cpp-docs-canary) [transcribe-cpp-parakeet-tdt-0.6b-v3](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v3) [transcribe-cpp-parakeet-tdt-0.6b-v2](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v2) [transcribe-cpp-nemotron-speech-streaming-en-0.6b](../references/sources.md#transcribe-cpp-nemotron-speech-streaming-en-0.6b) [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo) [transcribe-cpp-qwen3-asr-0.6b](../references/sources.md#transcribe-cpp-qwen3-asr-0.6b) [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [github-openai-whisper](../references/sources.md#github-openai-whisper) [hf-ggerganov-whisper-cpp](../references/sources.md#hf-ggerganov-whisper-cpp) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal) [hf-ggml-org-qwen3-asr-gguf](../references/sources.md#hf-ggml-org-qwen3-asr-gguf) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize) [llama-cpp-docs-multimodal](../references/sources.md#llama-cpp-docs-multimodal) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme) [github-istupakov-onnx-asr-models](../references/sources.md#github-istupakov-onnx-asr-models) [hf-istupakov-onnx-files](../references/sources.md#hf-istupakov-onnx-files) [sherpa-onnx-docs-nemo-transducer](../references/sources.md#sherpa-onnx-docs-nemo-transducer) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper) [hf-mobiuslabsgmbh-faster-whisper-large-v3-turbo](../references/sources.md#hf-mobiuslabsgmbh-faster-whisper-large-v3-turbo) [github-argmaxinc-whisperkit](../references/sources.md#github-argmaxinc-whisperkit)

## Open questions

- Whether micro-root's and transcribe.cpp's Canary GGUF layouts match, and whether the 95 MB gap is the timestamp model.
- Whether NeMo-Speech.cpp's converter accepts the Canary-1B v2 checkpoint.
- WER per quantization level has been measured only on LibriSpeech test-clean; no figures for other languages, noisy audio or the NVFP4 and MXFP4 outputs of NVIDIA's converter.

Last verified: 2027-01-01
