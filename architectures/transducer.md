# Transducers: RNN-T, TDT and cache-aware streaming

This page covers transducer recognizers: the RNN-Transducer (RNN-T), NVIDIA's Token-and-Duration Transducer (TDT) used by Parakeet, and the cache-aware streaming FastConformer used by the Nemotron streaming models. Chunk settings and latency figures are treated in more depth on [streaming.md](streaming.md).

## How it works

### RNN-T

An encoder, a prediction network over past tokens and a joint network emit a token or a blank at each encoder frame. The model learns the alignment itself, so none has to be supplied in advance (verified) [arxiv-1211-3711](../references/sources.md#arxiv-1211-3711) [hf-transformers-doc-parakeet](../references/sources.md#hf-transformers-doc-parakeet).

### TDT

The joint network also predicts how many frames to skip, so decoding jumps over blank frames instead of visiting each one. The paper's abstract reports these speed-ups against conventional transducers, with better accuracy (makers' claim) [arxiv-2304-06795](../references/sources.md#arxiv-2304-06795):

| Task | Speed-up |
|---|---:|
| ASR | up to 2.82x |
| Speech translation | 2.27x, with +1 BLEU on MUST-C |
| Intent classification and slot filling | 1.28x |

Tokens come with frame positions. TDT predicts a duration for each token, while RNN-T places each token at a single frame (verified) [hf-transformers-doc-parakeet](../references/sources.md#hf-transformers-doc-parakeet). Parakeet TDT 0.6B v3 lists word- and segment-level timestamps as a feature and returns char, word and segment timestamps from `transcribe(timestamps=True)` (makers' claim) [hf-nvidia-parakeet-tdt-0-6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0-6b-v3).

### Cache-aware streaming FastConformer

- The encoder is trained with limited left context and chunk-aware look-ahead.
- At inference it keeps a cache of K−1 steps for each depthwise convolution and a self-attention cache that grows up to the left-context size.
- Each chunk is processed once, so streaming and offline compute are equal for chunk-aware models.
- One encoder feeds both a CTC head and an RNN-T head.

All verified [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279). The Nemotron Speech Streaming EN card says the model caches every encoder self-attention and convolution state, so each frame is processed once with no overlapping computation, unlike buffered streaming (makers' claim) [hf-nvidia-nemotron-speech-streaming-en-0-6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0-6b).

## Effect on latency, accuracy, memory and stability

### Latency and throughput

- On the Open ASR Leaderboard, Parakeet TDT 0.6B v2 reaches RTFx 3390, ranked 10th on WER, and Parakeet CTC 1.1B RTFx 2730 (verified, as figures in the paper) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961).
- One cache-aware model runs at several latencies. The hybrid RNN-T at 0, 40, 240, 520, 680 and 1360 ms look-ahead has WER 9.5, 9.0, 7.8, 7.5, 7.3 and 6.3 on LibriSpeech test-other (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279).
- The paper calls cache-aware models "significantly faster" than buffered streaming but gives no timings (open question) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279).
- NeMo-Speech.cpp, Q8_0, 160 ms chunks, Nemotron Speech Streaming EN (makers' claim) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark):

  | Hardware | Compute per chunk | Throughput | LibriSpeech test-clean WER |
  |---|---:|---:|---:|
  | RTX 4090 | 2.3 ms | 66.6× | 2.66% |
  | i7-11700K, 8 threads | 27.0 ms | 5.6× | 3.00% (100-utterance subset) |

  At 1.12 s chunks the CPU needs 42.7 ms per chunk and runs at 19.2×.

### Accuracy

Cache-aware against buffered streaming on LibriSpeech test-other, models trained on LibriSpeech (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279):

| Model | WER | Latency |
|---|---:|---:|
| Cache-aware RNN-T, chunk-aware look-ahead | 6.3% | 1360 ms |
| Buffered RNN-T | 11.3% | 2000 ms |
| Cache-aware CTC | 7.1% | 1360 ms |
| Buffered CTC | 8.0% | 1500 ms |

On ASRSET 3.0 training data, RNN-T reaches 6.4 at 40 ms and 5.4 at 520 ms (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279).

### Memory

The weights of the current 0.6B models are small: NVIDIA's own Q8_0 GGUFs are 714 MB (Parakeet TDT 0.6B v3), 700 MB (Nemotron Speech Streaming EN) and 742 MB (Nemotron 3.5 ASR Streaming) (verified) [hf-nvidia-parakeet-tdt-0.6b-v3-files](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3-files) [hf-nvidia-nemotron-speech-streaming-en-0.6b-files](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b-files) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b-files](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b-files). The cache-aware encoder's state is bounded by the left context (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279). No source gives peak RAM at run time.

### Stability of interim transcripts

Transducer output is frame-synchronous. With a streaming encoder, greedy partial results should therefore mostly grow by appending (hypothesis, not a measurement). In a cache-aware model, CTC revisions come only from look-ahead (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279). No source measures revision rates for Parakeet or Nemotron.

Parakeet TDT itself has no native streaming: NeMo's buffered RNN-T script uses `chunk_secs=2`, `left_context_secs=10` and `right_context_secs=2` (verified) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3), NeMo-Speech.cpp rejects streaming requests for it (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models), and sherpa-onnx offers only VAD-based "simulated streaming" (verified) [sherpa-onnx-nemo-transducer](../references/sources.md#sherpa-onnx-nemo-transducer).

## Models in the data

| Architecture | Models |
|---|---|
| FastConformer TDT | [Parakeet TDT 0.6B v2](../models/parakeet-tdt-0.6b-v2.md), [Parakeet TDT 0.6B v3](../models/parakeet-tdt-0.6b-v3.md) |
| Cache-aware streaming FastConformer | [Nemotron Speech Streaming EN 0.6B](../models/nemotron-speech-streaming-en-0.6b.md), [Nemotron 3.5 ASR Streaming 0.6B](../models/nemotron-3.5-asr-streaming-0.6b.md) |
| FastConformer RNN-T | no model in the data uses plain RNN-T; Nemotron models use an RNN-T head on the cache-aware encoder |

## Sources

[arxiv-1211-3711](../references/sources.md#arxiv-1211-3711) [arxiv-2304-06795](../references/sources.md#arxiv-2304-06795) [arxiv-2305-05084](../references/sources.md#arxiv-2305-05084) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961) [hf-transformers-doc-parakeet](../references/sources.md#hf-transformers-doc-parakeet) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3) [hf-nvidia-parakeet-tdt-0.6b-v3-config](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3-config) [hf-nvidia-parakeet-tdt-0-6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0-6b-v3) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b) [hf-nvidia-nemotron-speech-streaming-en-0-6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0-6b) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b) [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models) [sherpa-onnx-nemo-transducer](../references/sources.md#sherpa-onnx-nemo-transducer) [github-transformers-docs-asr](../references/sources.md#github-transformers-docs-asr)

## Open questions

- No timings for the inference-time advantage of cache-aware over buffered streaming.
- No revision-rate figures for Parakeet or Nemotron partial transcripts.
- The Parakeet TDT v3 card does not say how its timestamps are computed; predicted token durations are the usual explanation, not verified in the TDT paper.
- The Parakeet v2 card read gives no streaming settings.

Last verified: 2027-01-01
