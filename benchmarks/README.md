# Benchmarks

This folder holds the evaluation method and the recorded results for the models in [models/](../models/README.md). It also sets out why a single ranking of these models should not be read as holding everywhere.

## What is here

| Page | Content | Written |
|---|---|---|
| [methodology.md](methodology.md) | A reproducible method for comparing ASR models on identical audio and hardware, and how to record the results in the data | by hand |
| [published-results.md](published-results.md) | Figures from the models' makers, leaderboards and third parties | generated from `xframe/data` |
| [micro-root-measurements.md](micro-root-measurements.md) | Figures measured on [micro-root](../systems/micro-root.md)'s own boards, and this collection's estimates | generated from `xframe/data` |

## Four kinds of evidence, kept apart

Every result in the data carries an `evidence` value, and the pages never mix them in one ranking:

| `evidence` | Meaning |
|---|---|
| `published` | The makers' own figure, or a leaderboard's |
| `independent` | Measured by a third party, such as a runtime's porter or another lab |
| `micro_root` | Measured on micro-root's hardware |
| `estimate` | Worked out in this collection, to be replaced by a measurement |

A quantized or converted file is not the model card's checkpoint, so each result also records precision and runtime. For Canary-1B-v2 on LibriSpeech test-clean, transcribe.cpp measured 1.92% (F32) and 1.91% (Q8_0) with greedy decoding, against the card's self-reported 2.18%, and puts the gap down to scoring differences (independent measurement) [transcribe-cpp-docs-canary](../references/sources.md#transcribe-cpp-docs-canary).

## Rankings are not universal

A figure holds for one test set version, one text normalizer, one precision, one runtime and one piece of hardware. Change any of them and the order of models can change. Examples from the sources:

- **Test set version.** On 20 May 2026 the Open ASR Leaderboard dropped TED-LIUM and LibriSpeech from its default English average and added cleaned and new sets. The averages that model cards quote (Canary 7.15, Parakeet v3 6.34, Parakeet v2 6.05, Whisper turbo 7.83, Qwen 0.6B 6.42, Qwen 1.7B 5.76) come from the older eight-set average or from Hub eval metadata, and should not be compared with current leaderboard averages (verified) [hf-open-asr-leaderboard-versions](../references/sources.md#hf-open-asr-leaderboard-versions).
- **Hardware and batch size.** The leaderboard paper measured on an A100 80GB at batch 64 [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961); the December 2026 code runs on one H200 with different datasets in the English set [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard) [open-asr-leaderboard-submit-utils](../references/sources.md#open-asr-leaderboard-submit-utils). Published RTFx ranges from 3,380 for Parakeet v2 (batch 128, A100-class) to 166 for Qwen3-ASR-0.6B, measured in different setups, and says little about single-stream use on a CPU (verified) [hf-nvidia-parakeet-tdt-0.6b-v2](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v2) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b).
- **Implementation on the same hardware.** On one laptop CPU with transcribe.cpp and Q8_0, an 11.0 s clip took 696 ms on Parakeet v2 and 9.85 s on Whisper turbo (independent measurement) [transcribe-cpp-parakeet-tdt-0.6b-v2](../references/sources.md#transcribe-cpp-parakeet-tdt-0.6b-v2) [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo); that order reflects one runtime's CPU kernels as much as the models.
- **Quantization.** Q4_K_M costs at most about 0.2 WER points on test-clean for most core models, but Qwen3-ASR-1.7B goes from 1.62% to 1.81% (independent measurement) [github-transcribe-cpp](../references/sources.md#github-transcribe-cpp) [transcribe-cpp-qwen3-asr-1.7b](../references/sources.md#transcribe-cpp-qwen3-asr-1.7b); see [../inference/gguf.md](../inference/gguf.md).
- **Audio conditions.** Shortening Nemotron Speech Streaming EN's chunk from 1.12 s to 0.08 s raises its average WER from 6.93% to 8.43%, but AMI meeting audio goes from 11.73% to 18.29% (makers' claim) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b). Whisper overtook LibriSpeech-trained models only below about 10 dB SNR of pub noise (verified) [arxiv-2212-04356](../references/sources.md#arxiv-2212-04356).
- **Streaming against offline.** Qwen3-ASR-0.6B's LibriSpeech other WER goes from 4.55% offline to 6.27% streaming (makers' claim) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- **Language.** The Open ASR multilingual track scores each model only on the languages it supports: Parakeet v3 on 6, Qwen3-ASR-1.7B on 8 (verified) [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard).
- **Normalization.** The Open ASR normalizer comes from Whisper's, which its authors warn may be tuned to Whisper's output style (verified) [open-asr-leaderboard-normalizer](../references/sources.md#open-asr-leaderboard-normalizer) [arxiv-2212-04356](../references/sources.md#arxiv-2212-04356).
- **Board settings.** Rockchip's NPU figures assume maximum NPU frequency and exclude pre- and post-processing (makers' claim) [github-airockchip-rknn-model-zoo](../references/sources.md#github-airockchip-rknn-model-zoo).

## Open questions

- The current Open ASR Leaderboard rows could not be read: the results CSV would not load and the Space renders no table for the fetcher.
- Which datasets make up the current English average; the Space computes it from a version-specific list that was not read [hf-space-open-asr-leaderboard-app](../references/sources.md#hf-space-open-asr-leaderboard-app).

Last verified: 2027-01-01
