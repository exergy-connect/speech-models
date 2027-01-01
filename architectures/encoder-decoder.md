# Encoder-decoder (attention) recognizers

This page covers attention encoder-decoder (AED) speech recognizers: NVIDIA Canary (FastConformer encoder, Transformer decoder), OpenAI Whisper (Transformer encoder and decoder) and the first-generation Moonshine models. The streaming Moonshine models are on [streaming.md](streaming.md).

## How it works

An encoder reads the audio. An attention decoder then writes text one token at a time, attending to the whole encoded input. Unlike CTC, it does not assume that output tokens are conditionally independent (verified) [arxiv-1508-01211](../references/sources.md#arxiv-1508-01211).

### Canary: FastConformer encoder and Transformer decoder

- Canary-1B v2 has 978M parameters: a FastConformer encoder with 32 layers and a Transformer decoder with 8 layers, with a tokenizer of 16,384 tokens (verified) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [hf-nvidia-canary-1b-v2-config](../references/sources.md#hf-nvidia-canary-1b-v2-config). It covers 25 mainly European languages (verified) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128).
- A task prompt selects transcription or translation and the language: NVIDIA's examples always pass `source_lang` and `target_lang` (verified) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2); see [multilingual.md](multilingual.md).
- The FastConformer encoder downsamples 8x, from 10 ms to 80 ms frames, and uses 2.9x fewer encoder multiply-accumulates than Conformer. Encoder throughput is 2.8x higher at equal or better LibriSpeech WER (RNN-T test-other: 4.99 against 5.19). Limited-context attention lets it handle audio up to 11 hours (verified) [arxiv-2305-05084](../references/sources.md#arxiv-2305-05084).
- Timestamps do not come from the decoder. They come from the NeMo Forced Aligner with an auxiliary CTC model (verified) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128) [hf-transformers-doc-canary](../references/sources.md#hf-transformers-doc-canary). That auxiliary `timestamps_asr_model` is packed in the .nemo file and can be removed to save memory (makers' claim) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2).

### Whisper: Transformer encoder and decoder

- Whisper reads fixed 30-second log-mel windows. For long audio it shifts the window using its own predicted timestamps, with beam search (5 beams) and temperature fallback (verified) [arxiv-2212-04356](../references/sources.md#arxiv-2212-04356).
- Special tokens select language, task and timestamps; the tokenizer has 100 language codes (verified) [github-openai-whisper-tokenizer](../references/sources.md#github-openai-whisper-tokenizer).
- Whisper large-v3-turbo keeps 32 encoder layers but has 4 decoder layers, with 128 mel bins (verified) [hf-openai-whisper-large-v3-turbo-config](../references/sources.md#hf-openai-whisper-large-v3-turbo-config). OpenAI gives two parameter counts, 809M and 798M (verified that both appear) [github-openai-whisper](../references/sources.md#github-openai-whisper) [github-openai-whisper-model-card](../references/sources.md#github-openai-whisper-model-card).
- Word timestamps take the cross-attention weights of designated alignment heads, median-filter them and run dynamic time warping (verified) [github-openai-whisper-timing](../references/sources.md#github-openai-whisper-timing).

### Moonshine

Moonshine drops the fixed window: it uses rotary position embeddings and is trained without zero-padding, so compute follows the actual audio length. The makers report 5x less compute than Whisper tiny.en on a 10 s clip, with no WER loss (makers' claim) [arxiv-2410-15608](../references/sources.md#arxiv-2410-15608).

## Effect on latency, accuracy, memory and stability

| Aspect | Effect | Evidence |
|---|---|---|
| Latency | The decoder runs once per output token. On the Open ASR Leaderboard, Conformer-based models with LLM or Transformer decoders average RTFx 758, against 201 for Whisper-based ones. | verified [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961) |
| Accuracy | Conformer encoders with Transformer decoders hold the best average WER on the Open ASR Leaderboard. The makers say Canary-1B-v2 beats Whisper-large-v3 on English while running 10x faster. | verified [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961); makers' claim [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128) |
| Memory | Encoder, decoder and a decoder KV cache that grows with the output. whisper.cpp lists, as disk then memory: tiny 75 MiB and ~273 MB, medium 1.5 GiB and ~2.1 GB, large 2.9 GiB and ~3.9 GB. micro-root's Q8_0 GGUF of Canary-1B v2 is 1,044,813,184 bytes. | verified [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme) |
| Stability | No frame-synchronous output: streaming means re-decoding overlapping audio, so earlier words can change until committed (see [streaming.md](streaming.md)). | verified, as the mechanism of Whisper-Streaming [arxiv-2307-14743](../references/sources.md#arxiv-2307-14743) |

### Hallucination

Attention decoders can produce text that is not in the audio. About 1% of Whisper transcriptions in one study held hallucinated phrases, more often for speakers with long pauses (independent measurement) [arxiv-2402-08021](../references/sources.md#arxiv-2402-08021). Canary-1B-v2 was trained with non-speech audio to reduce hallucination (makers' claim) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128).

### Streaming use

- Whisper large-v3-turbo has a 30 s receptive field and is not real-time out of the box (verified) [hf-openai-whisper-large-v3-turbo](../references/sources.md#hf-openai-whisper-large-v3-turbo). whisper.cpp's stream example re-runs transcription every 0.5 s over a sliding window (verified) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp).
- Canary-1B v2 is offline. Long audio is chunked dynamically with 1 s overlap, which turns on for audio longer than 40 s (verified) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2).
- [micro-root](../systems/micro-root.md) builds live previews on Canary by decoding the audio so far, starting 624 ms after voice onset and then every 384 ms. This is micro-root's own scheme, not a model feature (verified) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary).

## Models in the data

| Architecture | Models |
|---|---|
| FastConformer AED | [Canary-180M-Flash](../models/canary-180m-flash.md), [Canary-1B-Flash](../models/canary-1b-flash.md), [Canary-1B v2](../models/canary-1b-v2.md) |
| Transformer AED (Whisper) | [Whisper tiny](../models/whisper-tiny.md), [Whisper tiny.en](../models/whisper-tiny-en.md), [Whisper base](../models/whisper-base.md), [Whisper small](../models/whisper-small.md), [Whisper medium](../models/whisper-medium.md), [Whisper large-v3](../models/whisper-large-v3.md), [Whisper large-v3-turbo](../models/whisper-large-v3-turbo.md), [Distil-Whisper distil-large-v3.5](../models/distil-large-v3-5.md) |
| Moonshine AED | [Moonshine Tiny](../models/moonshine-tiny.md), [Moonshine Base](../models/moonshine-base.md) |

## Sources

[arxiv-1508-01211](../references/sources.md#arxiv-1508-01211) [arxiv-2305-05084](../references/sources.md#arxiv-2305-05084) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128) [hf-transformers-doc-canary](../references/sources.md#hf-transformers-doc-canary) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [hf-nvidia-canary-1b-v2-config](../references/sources.md#hf-nvidia-canary-1b-v2-config) [hf-nvidia-canary-180m-flash](../references/sources.md#hf-nvidia-canary-180m-flash) [hf-nvidia-canary-1b-flash](../references/sources.md#hf-nvidia-canary-1b-flash) [arxiv-2212-04356](../references/sources.md#arxiv-2212-04356) [arxiv-2307-14743](../references/sources.md#arxiv-2307-14743) [arxiv-1706-03762](../references/sources.md#arxiv-1706-03762) [hf-openai-whisper-large-v3-turbo](../references/sources.md#hf-openai-whisper-large-v3-turbo) [hf-openai-whisper-large-v3-turbo-config](../references/sources.md#hf-openai-whisper-large-v3-turbo-config) [github-openai-whisper](../references/sources.md#github-openai-whisper) [github-openai-whisper-model-card](../references/sources.md#github-openai-whisper-model-card) [github-openai-whisper-tokenizer](../references/sources.md#github-openai-whisper-tokenizer) [github-openai-whisper-timing](../references/sources.md#github-openai-whisper-timing) [arxiv-2410-15608](../references/sources.md#arxiv-2410-15608) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961) [arxiv-2402-08021](../references/sources.md#arxiv-2402-08021) [github-ggml-org-whisper-cpp](../references/sources.md#github-ggml-org-whisper-cpp) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme) [micro-root-t480-canary](../references/sources.md#micro-root-t480-canary)

## Open questions

- No source gives a revision rate (words changed after display) for Whisper or Canary used in streaming.
- The size gap between micro-root's Q8_0 Canary file and transcribe.cpp's (about 95 MB) is probably the missing auxiliary CTC timestamp model, but the tensor lists were not compared; see [../inference/gguf.md](../inference/gguf.md).

Last verified: 2027-01-01
