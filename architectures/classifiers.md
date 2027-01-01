# Classifiers around the recognizer: VAD, turn detection, diarization

This page covers the small models that sit around a speech recognizer in a voice pipeline: voice activity detectors (VAD), end-of-turn detectors and speaker diarization models. They do not write transcripts, but they decide when the recognizer runs, when a turn ends and who spoke, so they shape end-to-end latency.

## How they work

- **Voice activity detector.** A small frame-level classifier that marks speech and non-speech in short chunks, used to gate ASR, cut silence before transcription and find pauses (per the architecture record). Silero VAD takes under 1 ms per 30+ ms chunk on one CPU thread, at 8 or 16 kHz, under the MIT licence (makers' claim) [github-snakers4-silero-vad](../references/sources.md#github-snakers4-silero-vad). TEN VAD takes 16 kHz input with 10 or 16 ms hops (verified) [github-ten-framework-ten-vad](../references/sources.md#github-ten-framework-ten-vad).
- **End-of-turn detector.** A classifier that decides whether a speaker has finished, run once the VAD reports silence. Smart Turn classifies up to 8 s of 16 kHz audio, covers 23 languages and takes about 10 ms on some CPUs (makers' claim) [github-pipecat-ai-smart-turn](../references/sources.md#github-pipecat-ai-smart-turn). LiveKit's text turn detector instead reads the last turns of the transcript; it is fine-tuned from Qwen2.5-0.5B-Instruct and now deprecated in favour of an audio model (verified) [hf-livekit-turn-detector](../references/sources.md#hf-livekit-turn-detector) [docs-livekit-turn-detector](../references/sources.md#docs-livekit-turn-detector).
- **Speaker diarization.** Models that answer who spoke when: pipelines such as pyannote community-1 (local segmentation, embeddings and clustering), or end-to-end models such as NVIDIA Sortformer, which also has streaming versions (verified) [github-pyannote-pyannote-audio](../references/sources.md#github-pyannote-pyannote-audio) [github-blaizzy-mlx-audio](../references/sources.md#github-blaizzy-mlx-audio). pyannote community-1's "exclusive" output gives one speaker at a time, so each transcript word can be given exactly one speaker (verified) [hf-pyannote-speaker-diarization-community-1](../references/sources.md#hf-pyannote-speaker-diarization-community-1).

## Effect on latency, accuracy, memory and stability

### Latency

The classifiers themselves are fast; the waits they impose are what count.

| Component | Figure | Evidence |
|---|---|---|
| Silero VAD v5, ONNX, one thread, 16 kHz | 189 µs per chunk | makers' claim [github-snakers4-silero-vad-wiki-performance](../references/sources.md#github-snakers4-silero-vad-wiki-performance) |
| TEN VAD, Intel Xeon Gold 6348 | RTF 0.0086 (Silero VAD 0.0127 on the same CPU) | makers' claim [github-ten-framework-ten-vad](../references/sources.md#github-ten-framework-ten-vad) |
| Smart Turn | about 10 ms on some CPUs; about 65 ms after silence in its cloud test | makers' claim [github-pipecat-ai-smart-turn](../references/sources.md#github-pipecat-ai-smart-turn) |
| LiveKit text turn detector | about 50-160 ms per turn on CPU | makers' claim [docs-livekit-turn-detector](../references/sources.md#docs-livekit-turn-detector) |
| faster-whisper's VAD filter | by default removes only silences longer than 2 s | verified [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper) |

Streaming diarizers set their latency by configuration: Sortformer v2.1 has 1.04 s and 30.4 s configurations (RTF 0.093 and 0.002 at batch 1), and Nemotron 3 Diarization goes down to 0.32 s of input latency (makers' claim) [hf-nvidia-diar-streaming-sortformer-4spk-v2-1](../references/sources.md#hf-nvidia-diar-streaming-sortformer-4spk-v2-1) [hf-nvidia-nemotron-3-diarization](../references/sources.md#hf-nvidia-nemotron-3-diarization).

### Accuracy

| Model | Figure | Evidence |
|---|---|---|
| Silero VAD v6 | ROC-AUC 0.97 on 31.25 ms chunks, 17 h multi-domain validation set | makers' claim [github-snakers4-silero-vad-wiki-quality](../references/sources.md#github-snakers4-silero-vad-wiki-quality) |
| TEN VAD | ROC-AUC 0.93 on the same set | independent measurement (by Silero) [github-snakers4-silero-vad-wiki-quality](../references/sources.md#github-snakers4-silero-vad-wiki-quality) |
| Smart Turn v3.2 (CPU, int8) | 92.63% accuracy over 23 languages, 31,527 samples | makers' claim [hf-smart-turn-v3-2-cpu-benchmark](../references/sources.md#hf-smart-turn-v3-2-cpu-benchmark) |
| pyannote community-1 | DER 17.0% AMI IHM, 20.2% DIHARD 3 full (no collar, overlap scored) | makers' claim [github-pyannote-pyannote-audio](../references/sources.md#github-pyannote-pyannote-audio) |
| Sortformer v2.1 | DER 20.21% DIHARD III full at 1.04 s latency | makers' claim [hf-nvidia-diar-streaming-sortformer-4spk-v2-1](../references/sources.md#hf-nvidia-diar-streaming-sortformer-4spk-v2-1) |
| Nemotron 3 Diarization | DER 13.18% DIHARD III full at 1.04 s latency, with NVIDIA's reference RTTMs (Sortformer v2.1: 19.60) | makers' claim [hf-nvidia-nemotron-3-diarization](../references/sources.md#hf-nvidia-nemotron-3-diarization) |

A VAD gives only a speech probability per window, so it cannot tell a finished sentence from a thinking pause; that is the job of the turn detector (per the data record) [github-snakers4-silero-vad](../references/sources.md#github-snakers4-silero-vad).

### Memory

These are small models: Silero VAD v6 has about 0.26M parameters, TEN VAD about 0.076M, Smart Turn v3.2 about 8M, Sortformer v2.1 117M and Nemotron 3 Diarization 99.2M (per the data records). LiveKit's text turn detector needs under 500 MB of RAM (makers' claim) [hf-livekit-turn-detector](../references/sources.md#hf-livekit-turn-detector).

### Stability

Diarization labels can be revised by offline pipelines after more audio is seen; streaming diarizers keep speaker identities consistent with a speaker cache (Sortformer v2.1's arrival-order speaker cache) (makers' claim) [hf-nvidia-diar-streaming-sortformer-4spk-v2-1](../references/sources.md#hf-nvidia-diar-streaming-sortformer-4spk-v2-1). No source measures label revisions.

### Where they are bundled

whisper.cpp (Silero v6.2.0 as ggml), faster-whisper (as a filter) and CTranslate2 all bundle Silero VAD (verified) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper) [github-opennmt-ctranslate2](../references/sources.md#github-opennmt-ctranslate2). Sortformer, including streaming v2.1, is listed in mlx-audio (verified) [github-blaizzy-mlx-audio](../references/sources.md#github-blaizzy-mlx-audio).

## Models in the data

| Architecture | Models |
|---|---|
| Voice activity detector | [Silero VAD v6](../models/silero-vad-v6.md), [TEN VAD](../models/ten-vad.md) |
| End-of-turn detector | [Smart Turn v3.2](../models/smart-turn-v3-2.md), [LiveKit turn-detector (multilingual v0.4.1)](../models/livekit-turn-detector-multilingual.md) |
| Speaker diarization | [pyannote speaker-diarization-community-1](../models/pyannote-speaker-diarization-community-1.md), [pyannote segmentation-3.0](../models/pyannote-segmentation-3-0.md), [Streaming Sortformer 4spk v2.1](../models/diar-streaming-sortformer-4spk-v2-1.md), [Nemotron 3 Diarization](../models/nemotron-3-diarization.md) |

## Sources

[github-snakers4-silero-vad](../references/sources.md#github-snakers4-silero-vad) [github-snakers4-silero-vad-wiki-quality](../references/sources.md#github-snakers4-silero-vad-wiki-quality) [github-snakers4-silero-vad-wiki-performance](../references/sources.md#github-snakers4-silero-vad-wiki-performance) [github-ten-framework-ten-vad](../references/sources.md#github-ten-framework-ten-vad) [github-pipecat-ai-smart-turn](../references/sources.md#github-pipecat-ai-smart-turn) [hf-smart-turn-v3-2-cpu-benchmark](../references/sources.md#hf-smart-turn-v3-2-cpu-benchmark) [hf-livekit-turn-detector](../references/sources.md#hf-livekit-turn-detector) [docs-livekit-turn-detector](../references/sources.md#docs-livekit-turn-detector) [github-pyannote-pyannote-audio](../references/sources.md#github-pyannote-pyannote-audio) [hf-pyannote-speaker-diarization-community-1](../references/sources.md#hf-pyannote-speaker-diarization-community-1) [hf-nvidia-diar-streaming-sortformer-4spk-v2-1](../references/sources.md#hf-nvidia-diar-streaming-sortformer-4spk-v2-1) [hf-nvidia-nemotron-3-diarization](../references/sources.md#hf-nvidia-nemotron-3-diarization) [github-blaizzy-mlx-audio](../references/sources.md#github-blaizzy-mlx-audio) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp) [github-systran-faster-whisper](../references/sources.md#github-systran-faster-whisper) [github-opennmt-ctranslate2](../references/sources.md#github-opennmt-ctranslate2)

## Open questions

- No source measures how often streaming diarizers relabel speakers.
- The DER figures above use different reference labels and collars, so they are not directly comparable across makers.

Last verified: 2027-01-01
