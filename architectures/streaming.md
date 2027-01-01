# Streaming recognition

This page compares streaming and non-streaming speech recognition: buffered and chunked inference, cache-aware streaming, fixed-delay streaming models, incremental decoding and how often interim hypotheses are revised. It collects the published figures on chunk size against latency and WER.

## Three ways to get text while someone is speaking

| Approach | How it works | Models in the data |
|---|---|---|
| Re-decoding a buffer (offline model) | An offline model is run again on a growing or sliding buffer; text is committed once it stops changing. | Whisper with Whisper-Streaming or whisper.cpp's stream example; Canary in [micro-root](../systems/micro-root.md)'s previews; Qwen3-ASR's chunked streaming |
| Buffered chunks | An offline-trained model is run on overlapping chunks with left and right context. | [Parakeet TDT 0.6B v3](../models/parakeet-tdt-0.6b-v3.md) in NeMo |
| Native streaming | The model is trained to see limited context and keeps state between chunks, so each frame is processed once or text comes out a fixed delay behind the audio. | cache-aware FastConformer (Nemotron), delayed streams (Kyutai STT), causal speech LLM (Voxtral Realtime), Moonshine streaming |

### Native-streaming architectures that have no page of their own

- **Delayed streams modeling (Kyutai STT).** Audio is tokenized by the Mimi codec at 12.5 frames per second and a decoder-only Transformer predicts a text stream shifted a fixed delay behind the audio stream, so words come out in order with a constant lag and word timestamps (per the architecture record) [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling) [hf-kyutai-stt-1b-en-fr](../references/sources.md#hf-kyutai-stt-1b-en-fr). Models: [Kyutai STT 1B en_fr (stt-1b-en_fr)](../models/kyutai-stt-1b-en-fr.md), [Kyutai STT 2.6B en (stt-2.6b-en)](../models/kyutai-stt-2-6b-en.md).
- **Causal streaming speech LLM (Voxtral Realtime).** A causal audio encoder and a language model, both with sliding-window attention, emit text a fixed delay behind the audio (80 ms to 2.4 s), so transcription can run on an unbounded stream (per the architecture record) [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602). Model: [Voxtral Mini 4B Realtime (2602)](../models/voxtral-mini-4b-realtime-2602.md).
- **Moonshine streaming encoder-decoder.** A sliding-window Transformer encoder with no positional embeddings (a few layers look 80 ms ahead) encodes audio as it arrives and caches it, and a causal RoPE decoder writes text. Time to first token does not grow with utterance length, but the decoder still runs once per update (per the architecture record) [arxiv-2602-12241](../references/sources.md#arxiv-2602-12241) [hf-moonshine-ai-moonshine-streaming-medium](../references/sources.md#hf-moonshine-ai-moonshine-streaming-medium). Models: [Moonshine Tiny Streaming](../models/moonshine-streaming-tiny.md), [Moonshine Small Streaming](../models/moonshine-streaming-small.md), [Moonshine Medium Streaming](../models/moonshine-streaming-medium.md).

The cache-aware FastConformer is described on [transducer.md](transducer.md).

## Buffered against cache-aware streaming

The cache-aware encoder keeps a cache of K−1 steps for each depthwise convolution and a self-attention cache up to the left-context size, so each chunk is processed once and streaming compute equals offline compute (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279). On LibriSpeech test-other, models trained on LibriSpeech (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279):

| Model | WER | Latency |
|---|---:|---:|
| Cache-aware RNN-T, chunk-aware look-ahead | 6.3% | 1360 ms |
| Buffered RNN-T | 11.3% | 2000 ms |
| Cache-aware CTC | 7.1% | 1360 ms |
| Buffered CTC | 8.0% | 1500 ms |

The paper calls cache-aware models "significantly faster" than buffered streaming but gives no timings (open question).

NeMo's buffered RNN-T streaming script for Parakeet TDT v3 uses `chunk_secs=2`, `left_context_secs=10` and `right_context_secs=2` (verified) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3). NeMo-Speech.cpp rejects streaming requests for this model, and sherpa-onnx offers only VAD-based "simulated streaming" (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models) [sherpa-onnx-nemo-transducer](../references/sources.md#sherpa-onnx-nemo-transducer).

## Chunk size against latency and WER

### One cache-aware model at several latencies

The hybrid RNN-T of the cache-aware paper at 0, 40, 240, 520, 680 and 1360 ms look-ahead has WER 9.5, 9.0, 7.8, 7.5, 7.3 and 6.3 on LibriSpeech test-other. On ASRSET 3.0 training data, RNN-T reaches 6.4 at 40 ms and 5.4 at 520 ms (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279).

### Nemotron Speech Streaming EN 0.6B

`att_context_size` is [70, R] in 80 ms frames, with R in {0, 1, 6, 13} (verified) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b). Average WER over the eight Open ASR sets, no punctuation, whisper-normalizer (makers' claim) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b):

| `att_context_size` | Chunk | Average WER | AMI |
|---|---:|---:|---:|
| [70, 13] | 1.12 s | 6.93% | 11.73% |
| [70, 6] | 0.56 s | 7.07% | |
| [70, 1] | 0.16 s | 7.67% | |
| [70, 0] | 0.08 s | 8.43% | 18.29% |

Meeting audio suffers most from short chunks. The card gives no first-partial or final-token latency in milliseconds, only chunk sizes (verified).

Compute per chunk in NeMo-Speech.cpp, Q8_0 (makers' claim) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark):

| Hardware | Chunk | Compute per chunk | Throughput |
|---|---:|---:|---:|
| RTX 4090 | 160 ms | 2.3 ms | 66.6× |
| i7-11700K, 8 threads | 160 ms | 27.0 ms | 5.6× |
| i7-11700K, 8 threads | 1.12 s | 42.7 ms | 19.2× |

### Nemotron 3.5 ASR Streaming 0.6B

`att_context_size` is [56, R] with R in {0, 1, 3, 6, 13}, giving chunks of 80, 160, 320, 560 and 1,120 ms (verified) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b). NVIDIA describes it as covering 40 languages with latency you can set from 80 ms to 1 s (makers' claim) [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech). On one H100 it supports about 17× more concurrent streams than Parakeet RNNT 1.1B at 80 ms (240 against 14) and 6× more at 1,120 ms (2,400 against 400) (makers' claim) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b). The card gives no latency in milliseconds (verified).

### Fixed-delay models

- Kyutai's delayed-streams STT fixes the delay by design: stt-1b-en_fr waits 0.5 s and stt-2.6b-en 2.5 s (makers' claim) [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling).
- In the DSM paper, the 2.5 s model reaches 6.4% average short-form WER (LibriSpeech clean 1.7, other 4.3), against 7.0% for Parakeet-TDT-v2 streamed at 2.5 s and 9.4% for streamed Whisper large-v3. The paper puts actual word emission within about 300 ms of the target delay and measures DSM-ASR serving 400 streams in real time on one H100 (makers' claim) [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753).
- Voxtral Mini 4B Realtime defaults to a 480 ms delay; at that delay its card gives 8.72% average WER over 13 languages and 4.9% for English (makers' claim) [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602).

### Re-decoding models

- Qwen3-ASR streams with 2 s chunks, a 5-token fallback, and the last four chunks kept unfixed (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337). Streaming costs accuracy: LibriSpeech other goes from 4.55% offline to 6.27% streaming for the 0.6B, and from 3.38% to 4.51% for the 1.7B (makers' claim) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337). Streaming runs only on vLLM, without batching or timestamps (verified) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b).
- Whisper-Streaming, which runs an offline Whisper on a growing buffer, reports 3.3 s latency on unsegmented long-form speech (makers' claim) [arxiv-2307-14743](../references/sources.md#arxiv-2307-14743) [github-ufal-whisper-streaming](../references/sources.md#github-ufal-whisper-streaming).
- whisper.cpp's stream example re-runs transcription every 0.5 s over a sliding window (verified) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).
- micro-root decodes the audio so far with Canary-1B v2, starting 624 ms after voice onset and then every 384 ms; this is micro-root's own scheme, not a model feature (verified) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary). Canary itself is offline and chunks long audio with 1 s overlap above 40 s (verified) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2).

### Reading the figures

This collection's reading, not a maker's statement: for command-and-control on a small board, a transducer at a 160-560 ms chunk is a reasonable middle, because the first partial arrives within a few hundred milliseconds and the WER penalty in NVIDIA's table is under one point on most sets. Offline encoder-decoder models (Whisper, Canary) used with a buffer cannot get under about a second without large accuracy or compute costs.

## Incremental decoding and hypothesis revisions

- **Local agreement.** Whisper-Streaming's LocalAgreement-n policy confirms a prefix only when n consecutive updates, each with a new audio chunk, agree on it; the implementation uses n = 2 and then trims the buffer at a confirmed sentence (verified) [github-ufal-whisper-streaming](../references/sources.md#github-ufal-whisper-streaming).
- **AlignAtt.** SimulStreaming, its successor, stops decoding when the decoder's cross-attention reaches a "dangerous zone" near the end of the buffer. The authors call AlignAtt the best-performing policy in 2025 and LocalAgreement second-best but easier to build, and report about 5x the speed of Whisper-Streaming (makers' claim) [github-ufal-simulstreaming](../references/sources.md#github-ufal-simulstreaming).
- **Unfixed tail.** Qwen3-ASR keeps its last four 2 s chunks unfixed, so interim text can change for about the last 8 s (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- **Append-only output.** Cache-aware transducers process each frame once [hf-nvidia-nemotron-speech-streaming-en-0-6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0-6b) and delayed-stream models emit at a fixed delay [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling), so they append to the transcript rather than re-decode it, while offline encoder-decoder models re-run on a growing buffer can change words already shown (this collection's reading of the mechanisms, not a measurement). In a cache-aware model, CTC revisions come only from look-ahead (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279).
- **Measuring stability.** Shangguan et al. count how many previously shown words change later, at word and segment level, and show that quality gains can come at a cost in stability (verified, the approach) [arxiv-2006-01416](../references/sources.md#arxiv-2006-01416). See [../benchmarks/methodology.md](../benchmarks/methodology.md).

## Sources

[arxiv-2312-17279](../references/sources.md#arxiv-2312-17279) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b) [hf-nvidia-nemotron-speech-streaming-en-0-6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0-6b) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b) [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3) [sherpa-onnx-nemo-transducer](../references/sources.md#sherpa-onnx-nemo-transducer) [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling) [hf-kyutai-stt-1b-en-fr](../references/sources.md#hf-kyutai-stt-1b-en-fr) [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753) [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602) [arxiv-2602-12241](../references/sources.md#arxiv-2602-12241) [hf-moonshine-ai-moonshine-streaming-medium](../references/sources.md#hf-moonshine-ai-moonshine-streaming-medium) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b) [arxiv-2307-14743](../references/sources.md#arxiv-2307-14743) [github-ufal-whisper-streaming](../references/sources.md#github-ufal-whisper-streaming) [github-ufal-simulstreaming](../references/sources.md#github-ufal-simulstreaming) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary) [arxiv-2006-01416](../references/sources.md#arxiv-2006-01416)

## Open questions

- No maker in this set publishes a revision rate (words changed after display) or a stability-against-latency curve; micro-root would have to measure this itself.
- The cache-aware paper gives no timings for its speed advantage over buffered streaming.
- Neither Nemotron card gives first-partial or final latency in milliseconds.
- The exact formula of Shangguan et al.'s stability metric was not in the abstract read.

Last verified: 2027-01-01
