# The real-time voice pipeline

This page follows audio through a complete interactive voice system, not the recognizer alone: capture and codecs, voice activity detection, streaming recognition, end-of-turn decisions, diarization, timestamps, noise, and the choice between a cascade and a full-duplex model. It says where each stage spends latency and which published figures exist for it.

Labels: *(verified)* read in the source (a file, a spec, a configuration table, code); *(makers' claim)* a figure or statement by the makers or a vendor, not reproduced here; *(independent measurement)* measured by someone other than the makers; *(estimate)* this collection's own reading for local deployment on commodity or embedded hardware.

## Stages and latency budget

A cascaded voice agent runs: audio capture and codec → network and jitter buffer → VAD → streaming ASR → end-of-turn decision → LLM → TTS → codec → playback.

Two published budgets:

| Stage | Third-party guide (worked example) | Twilio (illustrative) |
|---|---:|---:|
| Mic input | 40 ms | |
| Opus encoding | 21 ms | |
| Jitter buffer | 40 ms on each side | |
| Transcription and endpointing | 300 ms | STT 350 ms (upper limit 500 ms) |
| LLM time to first byte | 650 ms | 375 ms (upper limit 750 ms) |
| Sentence aggregation | 20 ms | |
| TTS time to first byte | 120 ms | 100 ms (upper limit 250 ms) |
| **Total** | **1,293 ms voice-to-voice** | **about 1.1 s mouth-to-ear; 1,400 ms ceiling** |

- The guide also counts small network and decode terms, calls 500 ms a typical human response time and sets 1,500 ms as the target to aim for (makers' claim, third-party guide) [primer-voice-ai-and-voice-agents](../references/sources.md#primer-voice-ai-and-voice-agents).
- Twilio's budget adds network, buffering and decoding, and Twilio reports its own ConversationRelay at p50 491 ms and p95 713 ms on internal benchmarks (makers' claim) [blog-twilio-voice-agent-latency](../references/sources.md#blog-twilio-voice-agent-latency).
- In both budgets the LLM's first token and the endpointing wait are the two largest terms. On a local board, cutting the end-of-turn wait and the LLM's first-token time matters more than a faster recognizer (estimate).

## Time to first partial transcript

Streaming recognizers trade the audio they wait for against accuracy. NVIDIA's cache-aware Nemotron Speech Streaming EN sets its chunk through `att_context_size` in 80 ms frames (verified, maker's table) [hf-nvidia-nemotron-speech-streaming-en-0-6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0-6b):

| `att_context_size` | Chunk | Average WER, Open ASR sets | AMI WER |
|---|---:|---:|---:|
| [70,13] | 1.12 s | 6.93% | 11.73% |
| [70,6] | 560 ms | 7.07% | |
| [70,1] | 160 ms | 7.67% | |
| [70,0] | 80 ms | 8.43% | 18.29% |

- The WER figures are NVIDIA's own runs, without punctuation, with whisper-normalizer (makers' claim). The hardest set moves most: meeting audio (AMI) loses far more than the average.
- The card says the model caches every encoder self-attention and convolution state, so each frame is processed once, unlike buffered streaming (makers' claim) [hf-nvidia-nemotron-speech-streaming-en-0-6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0-6b).
- Nemotron 3.5 ASR Streaming uses `att_context_size` [56, R] with chunks of 80, 160, 320, 560 and 1,120 ms (verified) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b). Neither card gives a first-partial latency in milliseconds, only chunk sizes.
- NeMo-Speech.cpp reports 27.0 ms of compute per 160 ms chunk for Nemotron EN at Q8_0 on an 8-thread i7-11700K, and 2.3 ms on an RTX 4090 (makers' claim) [github-nvidia-nemo-speech-cpp-benchmark](../references/sources.md#github-nvidia-nemo-speech-cpp-benchmark).
- Kyutai's delayed-streams STT fixes the delay by design: 0.5 s for stt-1b-en_fr and 2.5 s for stt-2.6b-en (verified) [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling). In the DSM paper the 2.5 s model reaches 6.4% average short-form WER, against 7.0% for Parakeet-TDT-v2 streamed at 2.5 s and 9.4% for streamed Whisper large-v3; actual word emission lands within about 300 ms of the target delay (makers' claim) [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753).
- Moonshine Streaming uses a sliding-window encoder with no positional embeddings; a few layers look 80 ms ahead and the encoding is cached as audio arrives (verified) [hf-moonshine-ai-moonshine-streaming-medium](../references/sources.md#hf-moonshine-ai-moonshine-streaming-medium). The Moonshine team notes that its decoder still runs on each update, so final latency grows with transcript length (makers' claim).
- Voxtral Mini 4B Realtime's delay runs from 80 ms to 2.4 s, 480 ms by default (verified); at 480 ms its FLEURS average is 8.72%, against 5.90% for the offline Transcribe 2.0 model [hf-mistralai-voxtral-mini-4b-realtime-2602](../references/sources.md#hf-mistralai-voxtral-mini-4b-realtime-2602).
- Whisper-Streaming, which re-runs offline Whisper on a growing buffer, reports 3.3 s latency on unsegmented long-form speech (makers' claim) [github-ufal-whisper-streaming](../references/sources.md#github-ufal-whisper-streaming).
- Qwen3-ASR streams with 2 s chunks and costs accuracy: LibriSpeech test-other goes from 4.55% offline to 6.27% streaming for the 0.6B (makers' claim); streaming runs only on vLLM (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b).
- Canary-1B v2 is offline. micro-root builds live previews on top of it by decoding the audio so far, starting 624 ms after voice onset and then every 384 ms; this is micro-root's own scheme, not a model feature (verified) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary).

For command-and-control on a small board, a transducer at a 160-560 ms chunk is the reasonable middle: the first partial arrives within a few hundred milliseconds and the WER penalty is under one point on average in NVIDIA's table. Offline encoder-decoder models used with a buffer cannot get under about a second without large accuracy or compute costs (estimate).

## Interim hypothesis revisions

- Whisper-Streaming's LocalAgreement-n policy confirms a prefix only when n consecutive updates, each with a new audio chunk, agree on it. The implementation uses n = 2 and then trims the buffer at a confirmed sentence (verified) [github-ufal-whisper-streaming](../references/sources.md#github-ufal-whisper-streaming).
- SimulStreaming, its successor, uses the AlignAtt policy: decoding stops when the decoder's cross-attention reaches a "dangerous zone" near the end of the buffer. The authors call AlignAtt the best-performing policy in 2025 and LocalAgreement second-best but easier to build, and report about 5× the speed of Whisper-Streaming (makers' claim) [github-ufal-simulstreaming](../references/sources.md#github-ufal-simulstreaming).
- Qwen3-ASR keeps its last four 2 s chunks unfixed, so interim text can change for about the last 8 s (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- Cache-aware transducers process each frame once [hf-nvidia-nemotron-speech-streaming-en-0-6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0-6b) and delayed-stream models emit at a fixed delay [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling), so they append to the transcript rather than re-decode it. Offline encoder-decoder models re-run on a growing buffer can change words already shown, which is why Whisper-Streaming needs an agreement policy (estimate; this collection's reading, not a maker's statement).

No maker in this set publishes a revision rate (words changed after display) or a stability-versus-latency curve.

## End-of-utterance detection

### Silence timeouts

- Silero VAD's `get_speech_timestamps` closes a segment after `min_silence_duration_ms` = 100 ms, with `threshold` 0.5 and 30 ms padding (verified, defaults) [github-snakers4-silero-vad-utils](../references/sources.md#github-snakers4-silero-vad-utils).
- A silence timeout used as the end-of-turn rule is usually much longer: the primer's basic Pipecat example uses `VAD_STOP_SECS = 0.8`, and Twilio describes fixed end-of-turn defaults around 500 ms (verified) [primer-voice-ai-and-voice-agents](../references/sources.md#primer-voice-ai-and-voice-agents) [blog-twilio-voice-agent-latency](../references/sources.md#blog-twilio-voice-agent-latency).

### Semantic turn models

| Model | Input | Size | Published accuracy | Published speed |
|---|---|---|---|---|
| [Smart Turn v3.2](../models/smart-turn-v3-2.md) | last up to 8 s of audio, after the VAD sees silence | 8M parameters (Whisper Tiny encoder); 8.68 MB int8 ONNX | 92.63% overall, 94.26% English; 79-86% for Vietnamese, Marathi, Bengali and Chinese | 12.6 ms on an AWS c7a.2xlarge, 94.8 ms on a t3.medium (v3.0 int8) |
| [LiveKit turn-detector multilingual v0.4.1](../models/livekit-turn-detector-multilingual.md) | up to six turns of transcript, 128 tokens | 490M; 396 MB int8 ONNX | true positive rate about 99.3% in all 14 languages; true negative rate 85.1% (Italian) to 96.3% (Hindi) | about 50-160 ms per turn on CPU |
| Kyutai stt-1b-en_fr | built into the recognizer | | | |

- Smart Turn figures are makers' claims on their own test set [hf-smart-turn-v3-2-cpu-benchmark](../references/sources.md#hf-smart-turn-v3-2-cpu-benchmark) [blog-daily-smart-turn-v3](../references/sources.md#blog-daily-smart-turn-v3). LiveKit figures are makers' claims [hf-livekit-turn-detector](../references/sources.md#hf-livekit-turn-detector) [docs-livekit-turn-detector](../references/sources.md#docs-livekit-turn-detector). LiveKit has since deprecated its text model in favour of an audio TurnDetector (v1 hosted, v1-mini local, 310-340 MB RAM per copy) [docs-livekit-turn-detector](../references/sources.md#docs-livekit-turn-detector).
- Kyutai's stt-1b-en_fr includes a semantic VAD that predicts when the user has finished (makers' claim) [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling).
- The primer recommends three layers: a VAD with a short (200 ms) trigger, a small audio-native turn model, and an LLM that can still decide to wait. It credits Smart Turn with decisions about 250 ms after the user pauses (makers' claim, third-party guide) [primer-voice-ai-and-voice-agents](../references/sources.md#primer-voice-ai-and-voice-agents).
- On a small board: a VAD with a short silence trigger and Smart Turn's int8 ONNX, with a longer silence timeout kept as a fallback. Text turn models depend on stable interim text and add a transcript round-trip; audio models avoid both (estimate).

## Voice activity detection

| VAD | Frame | Size | Speed (makers' claim) |
|---|---|---|---|
| [Silero VAD v6](../models/silero-vad-v6.md) | exactly 512 samples at 16 kHz (32 ms) or 256 at 8 kHz per call | 2.2 MB ONNX | v5 ONNX: 189 µs per chunk on one Threadripper 3960X thread, 165× real time [github-snakers4-silero-vad-wiki-performance](../references/sources.md#github-snakers4-silero-vad-wiki-performance) |
| [TEN VAD](../models/ten-vad.md) | 10 ms or 16 ms hops (160 or 256 samples at 16 kHz) | libraries of 277-731 KB | RTF 0.0086-0.057 across desktop and phone CPUs [github-ten-framework-ten-vad](../references/sources.md#github-ten-framework-ten-vad) |
| WebRTC VAD | 10, 20 or 30 ms at 8, 16, 32 or 48 kHz | | |

- Frame sizes: Silero (verified) [github-snakers4-silero-vad-utils](../references/sources.md#github-snakers4-silero-vad-utils); its wiki scores 31.25 ms chunks [github-snakers4-silero-vad-wiki-quality](../references/sources.md#github-snakers4-silero-vad-wiki-quality). WebRTC VAD (verified) [github-wiseman-py-webrtcvad](../references/sources.md#github-wiseman-py-webrtcvad).
- **The makers disagree on quality.** TEN's makers say Silero reacts several hundred milliseconds late at speech-to-silence transitions [github-ten-framework-ten-vad](../references/sources.md#github-ten-framework-ten-vad). Silero's own multi-domain benchmark puts Silero v6 ahead of TEN VAD (ROC-AUC 0.97 against 0.93; accuracy 0.92 against 0.87) [github-snakers4-silero-vad-wiki-quality](../references/sources.md#github-snakers4-silero-vad-wiki-quality). Neither measures the other's claim.
- Licences differ: Silero is MIT; TEN VAD is Apache 2.0 with Agora's additional conditions, which forbid use that competes with Agora's offerings [github-ten-framework-ten-vad](../references/sources.md#github-ten-framework-ten-vad).
- The VAD's frame length adds at most 10-32 ms; the hangover (silence) setting after it costs far more (estimate).

## Streaming audio ingestion and sample rates

- **Opus** codes narrowband (8 kHz) to fullband (48 kHz) audio in frames of 2.5 to 60 ms, at 6-510 kbit/s, with an algorithmic delay of 5 to 65.2 ms depending on mode (verified) [ietf-rfc6716](../references/sources.md#ietf-rfc6716). Over RTP, as in WebRTC, its timestamps always run at a 48,000 Hz clock whatever the real sampling rate, and the default packet time is 20 ms (verified) [ietf-rfc7587](../references/sources.md#ietf-rfc7587).
- **Model input is 16 kHz mono** for almost every model around the recognizer: Silero (8/16 kHz), TEN VAD, Smart Turn, pyannote, Sortformer and Nemotron 3 Diarization (verified) [github-snakers4-silero-vad-utils](../references/sources.md#github-snakers4-silero-vad-utils) [github-ten-framework-ten-vad](../references/sources.md#github-ten-framework-ten-vad) [github-pipecat-ai-smart-turn](../references/sources.md#github-pipecat-ai-smart-turn) [hf-pyannote-speaker-diarization-community-1](../references/sources.md#hf-pyannote-speaker-diarization-community-1) [hf-nvidia-diar-streaming-sortformer-4spk-v2-1](../references/sources.md#hf-nvidia-diar-streaming-sortformer-4spk-v2-1) [hf-nvidia-nemotron-3-diarization](../references/sources.md#hf-nvidia-nemotron-3-diarization). The data records 16 kHz input for the NVIDIA, Whisper and Qwen3-ASR recognizers too (see their [profiles](../models/README.md)), and 24 kHz for the Kyutai STT models [hf-kyutai-stt-1b-en-fr](../references/sources.md#hf-kyutai-stt-1b-en-fr).
- **Speech output comes at other rates**: 24 kHz for Kokoro, Orpheus (SNAC), the Mimi codec (Moshi, Kyutai TTS, CSM) and Qwen2.5-Omni, and 22,050 Hz for Piper medium voices (verified) [github-hexgrad-kokoro](../references/sources.md#github-hexgrad-kokoro) [github-orpheus-decoder](../references/sources.md#github-orpheus-decoder) [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi) [hf-sesame-csm-1b](../references/sources.md#hf-sesame-csm-1b) [hf-qwen-qwen2-5-omni-7b](../references/sources.md#hf-qwen-qwen2-5-omni-7b) [hf-piper-lessac-medium-model-card](../references/sources.md#hf-piper-lessac-medium-model-card). Kimi-Audio's README example also writes 24 kHz, taken here as an assumption [github-moonshotai-kimi-audio](../references/sources.md#github-moonshotai-kimi-audio).
- **Resampling is not neutral**: Silero notes that resampling through FFmpeg (torchcodec) instead of torchaudio changes its results by about 1e-3 (verified) [github-snakers4-silero-vad](../references/sources.md#github-snakers4-silero-vad).

A workable arrangement: decode WebRTC Opus to 48 kHz PCM, resample once to 16 kHz for VAD, turn model and ASR, and resample TTS output (24 or 22.05 kHz) up to 48 kHz for the encoder. Fix one resampler for the whole pipeline so measurements stay comparable (estimate).

## Speaker diarization: online and offline

| System | Mode | Speakers | DER (makers' claim) | Speed (makers' claim) |
|---|---|---|---|---|
| [pyannote speaker-diarization-community-1](../models/pyannote-speaker-diarization-community-1.md) | offline, clusters over the whole file (VBx on WeSpeaker embeddings) | any | 17.0% AMI IHM, 20.2% DIHARD 3, 11.2% VoxConverse; 44.6-46.8% on wild audio (AVA-AVD, Ego4D); no collar, overlap scored | one hour of AMI in 31 s on an H100 |
| [Streaming Sortformer 4spk v2.1](../models/diar-streaming-sortformer-4spk-v2-1.md) | streaming, 117M | 4 | DIHARD III 19.49% at 30.4 s latency to 20.21% at 1.04 s | |
| [Nemotron 3 Diarization](../models/nemotron-3-diarization.md) | streaming, 99.2M, released 2026-09-23 | 8 | DIHARD III 12.73% to 13.55% across 30.4, 1.04, 0.64 and 0.32 s settings, against 19.09-19.85% for Sortformer v2.1 under the same reference labels | |

- Sources: [github-pyannote-pyannote-audio](../references/sources.md#github-pyannote-pyannote-audio) [hf-nvidia-diar-streaming-sortformer-4spk-v2-1](../references/sources.md#hf-nvidia-diar-streaming-sortformer-4spk-v2-1) [hf-nvidia-nemotron-3-diarization](../references/sources.md#hf-nvidia-nemotron-3-diarization). The Nemotron 3 comparison uses NVIDIA's own reference labels, so its numbers do not line up with pyannote's.
- sherpa-onnx runs pyannote's segmentation model with its own embeddings and clustering, fp32 or int8, including a WebAssembly demo, and documents a stream-based diarization API (verified) [sherpa-onnx-docs-speaker-diarization](../references/sources.md#sherpa-onnx-docs-speaker-diarization) [github-k2-fsa-sherpa-onnx](../references/sources.md#github-k2-fsa-sherpa-onnx).
- Streaming Sortformer's card warns of degradation on noisy recordings [hf-nvidia-diar-streaming-sortformer-4spk-v2-1](../references/sources.md#hf-nvidia-diar-streaming-sortformer-4spk-v2-1).
- A single-user voice assistant usually needs no diarization. For meetings, run the offline pipeline after the fact; live labels need the NVIDIA models and, in practice, a GPU (estimate).

## Timestamp alignment

- **CTC forced alignment** runs a Viterbi path over frame-wise CTC emissions for a known transcript. torchaudio's tutorial notes that CTC outputs are "spiky", so a label's activation may not cover its whole duration, and offers a `<star>` token for untranscribed stretches. Its `forced_align` API was deprecated in torchaudio 2.8 and removed in 2.9 (verified) [docs-pytorch-audio-ctc-forced-alignment](../references/sources.md#docs-pytorch-audio-ctc-forced-alignment).
- **TDT.** Parakeet TDT 0.6B v3 lists word- and segment-level timestamps as a feature and returns char, word and segment timestamps from `transcribe(timestamps=True)` (makers' claim) [hf-nvidia-parakeet-tdt-0-6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0-6b-v3). The card does not say how they are computed.
- **Whisper.** `word_timestamps` takes the cross-attention weights of designated alignment heads, median-filters them and runs dynamic time warping (verified) [github-openai-whisper-timing](../references/sources.md#github-openai-whisper-timing). whisper.cpp gives word-level timestamps with `--max-len 1` [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).
- **Canary-1B v2** produces timestamps through an auxiliary `timestamps_asr_model` packed in its .nemo file, which can be removed to save memory (makers' claim) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2). For translation output, segment timestamps are recommended over word timestamps (verified) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128).
- **Kyutai STT** returns word-level timestamps directly (makers' claim) [github-kyutai-labs-delayed-streams-modeling](../references/sources.md#github-kyutai-labs-delayed-streams-modeling).
- **Words to speakers.** pyannote community-1's "exclusive" output gives one speaker at a time, so each transcript word can be given exactly one speaker (verified) [hf-pyannote-speaker-diarization-community-1](../references/sources.md#hf-pyannote-speaker-diarization-community-1).

## Noise robustness

| Model | Clean | 10 dB | 5 dB | 0 dB | -5 dB |
|---|---:|---:|---:|---:|---:|
| Canary-1B v2, LibriSpeech clean + MUSAN music and noise | 2.18% (SNR 100 dB) | 2.29% | 2.80% | 5.08% | 19.38% |
| Parakeet TDT 0.6B v3, average WER with MUSAN | 6.34% | 7.12% | 8.23% | 11.66% | 19.88% |

Both rows are makers' claims [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [hf-nvidia-parakeet-tdt-0-6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0-6b-v3), on different test sets, so the rows compare a model with itself, not with each other.

- Silero's noise-only test: v5 correctly finds no speech in 61% of ESC-50 environmental-noise files and 44% of private noisy calls; TEN VAD 42% and 47%; WebRTC 0% and 15% (makers' claim, Silero's own test) [github-snakers4-silero-vad-wiki-quality](../references/sources.md#github-snakers4-silero-vad-wiki-quality).
- Smart Turn v3.2 added cafe and office noise to its training and test data but gives no noisy-condition figures [blog-daily-smart-turn-v3-2](../references/sources.md#blog-daily-smart-turn-v3-2).
- The Whisper paper's abstract says its models approach human accuracy and robustness (makers' claim) [arxiv-2212-04356](../references/sources.md#arxiv-2212-04356).
- Both NVIDIA recognizers hold up to about 5 dB SNR and break down around 0 dB. A kitchen or car may reach that, so measure on the target microphone. False VAD triggers from non-speech noise are the more common failure in a home (estimate).

## Full-duplex and end-to-end models against cascades

| Approach | Published latency | Hardware | Trade-off |
|---|---|---|---|
| [Moshi](../models/moshiko.md), full duplex | 160 ms theoretical (80 ms Mimi frame + 80 ms acoustic delay); as low as 200 ms in practice | L4 GPU | spoken Web Questions 26.6% against 32.3% for its own Helium text model; cannot call tools |
| [Qwen3-Omni](../models/qwen3-omni-30b-a3b-instruct.md), thinker-talker | 234 ms theoretical end-to-end first packet, cold start | BF16 Instruct needs at least 78.85 GB of GPU memory | |
| Cascade TTS stage: [Kyutai TTS](../models/kyutai-tts-1-6b-en-fr.md) | 150 ms to first audio at batch 1 (403 ms at batch 64) | H100 | |
| Cascade TTS stage: [Orpheus](../models/orpheus-3b-0-1-ft.md) | about 200 ms, about 100 ms with input streaming | not named | |

All four rows are makers' claims [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi) [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037) [arxiv-2509-17765](../references/sources.md#arxiv-2509-17765) [github-qwenlm-qwen3-omni](../references/sources.md#github-qwenlm-qwen3-omni) [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753) [github-canopyai-orpheus-tts](../references/sources.md#github-canopyai-orpheus-tts); Moshi's lack of tool calling is from its card [hf-kyutai-moshiko-pytorch-bf16](../references/sources.md#hf-kyutai-moshiko-pytorch-bf16).

- Of the end-to-end models in this collection, only Step-Audio 2 documents tool calling, through its own vLLM parser (verified) [github-stepfun-ai-step-audio2](../references/sources.md#github-stepfun-ai-step-audio2). Ultravox gives text only and still needs a TTS (verified) [github-fixie-ai-ultravox](../references/sources.md#github-fixie-ai-ultravox).
- llama.cpp runs Qwen2.5-Omni, Qwen3-Omni and Ultravox 0.5 for audio input only, with no speech output, which turns them into an audio-in LLM stage of a cascade (verified) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal).
- Full-duplex and omni models reach the lowest published latencies only on data-centre GPUs. On commodity CPUs and ARM boards, a cascade of Silero or TEN VAD, a streaming transducer, Smart Turn, a small LLM and Piper is the only path with published CPU evidence: Piper runs at RTF 0.36 on a Raspberry Pi 4 with 4 threads, while Kokoro is slower than real time there (RTF 3.19) (independent measurement) [sherpa-onnx-docs-vits](../references/sources.md#sherpa-onnx-docs-vits) [sherpa-onnx-docs-kokoro](../references/sources.md#sherpa-onnx-docs-kokoro).

More on these models in [../multimodal/audio-and-omni.md](../multimodal/audio-and-omni.md) and on TTS in [tts.md](tts.md); [../systems/local-voice-assistant.md](../systems/local-voice-assistant.md) puts the stages together for three kinds of hardware.

## Open questions

- Revision rate and time to a stable partial for each streaming recognizer on the same audio; no maker publishes them.
- Silero against TEN VAD transition delay on the same recordings, at the same hop.
- Smart Turn v3.2 accuracy in noise, and its CPU time on an RK3588 board such as the Orange Pi 5B.
- CPU or NPU speed and CPU accuracy of any diarizer; no maker publishes them, and sherpa-onnx gives no accuracy figures for its pipeline.
- How Parakeet TDT computes its timestamps; the card does not say, and the TDT paper was not checked.
- Kokoro and Piper real-time factors on RK3588 boards (the published figures are for a Raspberry Pi 4).
- Licence review: Piper voice datasets, TEN VAD's Agora conditions and the LiveKit Model License all need a reading before they ship in a product.

Last verified: 2027-01-01
