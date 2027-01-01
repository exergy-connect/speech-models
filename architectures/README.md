# Architectures

This folder explains the model architectures behind the profiles in [models/](../models/README.md): how each one turns audio or text into output, and what that means for latency, accuracy, memory and the stability of interim transcripts. Each architecture record in `xframe/data/architectures.json` points to one page here; two pages, [streaming.md](streaming.md) and [multilingual.md](multilingual.md), cut across the families.

## Architecture records

| Architecture | Group | Streaming | Page |
|---|---|---|---|
| FastConformer encoder with Transformer decoder (AED) | encoder-decoder | offline | [encoder-decoder.md](encoder-decoder.md) |
| Transformer encoder-decoder (Whisper) | encoder-decoder | chunked | [encoder-decoder.md](encoder-decoder.md) |
| Moonshine encoder-decoder | encoder-decoder | offline | [encoder-decoder.md](encoder-decoder.md) |
| Moonshine streaming encoder-decoder | encoder-decoder | native | [streaming.md](streaming.md) |
| FastConformer RNN-Transducer | transducer | chunked | [transducer.md](transducer.md) |
| FastConformer Token-and-Duration Transducer (TDT) | transducer | chunked | [transducer.md](transducer.md) |
| Cache-aware streaming FastConformer (hybrid CTC/RNN-T) | transducer | native | [transducer.md](transducer.md) |
| FastConformer CTC | CTC | chunked | [ctc.md](ctc.md) |
| Non-autoregressive encoder with CTC (SenseVoice) | CTC | offline | [ctc.md](ctc.md) |
| wav2vec 2.0 with CTC head | CTC | offline | [ctc.md](ctc.md) |
| Speech LLM (audio encoder + language model) | speech LLM | chunked | [speech-llm.md](speech-llm.md) |
| Causal streaming speech LLM (Voxtral Realtime) | speech LLM | native | [streaming.md](streaming.md) |
| Thinker-Talker omni model | speech LLM | native | [speech-llm.md](speech-llm.md) |
| Decoder-only Transformer | decoder-only | not applicable | [decoder-only.md](decoder-only.md) |
| Mixture-of-experts Transformer | decoder-only | not applicable | [decoder-only.md](decoder-only.md) |
| Hybrid linear attention (Gated DeltaNet + gated attention) | decoder-only | not applicable | [decoder-only.md](decoder-only.md) |
| Hybrid short-convolution and attention | decoder-only | not applicable | [decoder-only.md](decoder-only.md) |
| Codec language model TTS | codec LM | not applicable | [codec-language-model.md](codec-language-model.md) |
| Full-duplex codec language model (Moshi-style) | codec LM | native | [codec-language-model.md](codec-language-model.md) |
| Delayed streams modeling over codec tokens (Kyutai STT) | codec LM | native | [streaming.md](streaming.md) |
| VITS | TTS acoustic model | not applicable | [tts.md](tts.md) |
| StyleTTS 2 | TTS acoustic model | not applicable | [tts.md](tts.md) |
| Voice activity detector | classifier | native | [classifiers.md](classifiers.md) |
| End-of-turn detector | classifier | chunked | [classifiers.md](classifiers.md) |
| Speaker diarization model | classifier | offline | [classifiers.md](classifiers.md) |

"Streaming" is the value in the data: *native* means the model emits output as audio arrives; *chunked* means it is run on overlapping windows or chunks; *offline* means it reads a whole utterance.

## How the choice shows up

- **Latency.** Attention decoders run once per output token, while CTC and TDT models skip that loop: on the Open ASR Leaderboard FastConformer CTC Large reaches RTFx 6400 and Parakeet TDT 0.6B v2 RTFx 3390, against an average of 201 for Whisper-based models (verified) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961).
- **Accuracy.** Conformer encoders with Transformer or LLM decoders hold the best average WER on that leaderboard (verified) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961); a CTC head is less accurate than an RNN-T head on the same streaming encoder at every latency, 7.1% against 6.3% WER at 1360 ms (verified) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279).
- **Memory.** An encoder-decoder holds encoder, decoder and a KV cache that grows with the output, and a speech LLM adds a whole LLM decoder and its cache; whisper.cpp lists about 3.9 GB of memory for Whisper large (verified) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp) [arxiv-2310-13289](../references/sources.md#arxiv-2310-13289).
- **Interim-transcript stability.** Models that re-decode a growing buffer (Whisper, Canary, Qwen3-ASR) can change words already shown and need a commit policy such as local agreement; cache-aware transducers process each frame once and mostly append, though no source measures their revision rate (verified mechanism, open question on figures) [arxiv-2307-14743](../references/sources.md#arxiv-2307-14743) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).

## Open questions

- No source in this collection gives revision rates (words changed after display) for any of these architectures.
- No source gives peak memory for speech LLMs on commodity hardware.

Last verified: 2027-01-01
