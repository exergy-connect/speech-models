# CTC recognizers

This page covers recognizers trained with Connectionist Temporal Classification (CTC): FastConformer CTC, the non-autoregressive SenseVoice encoder, and wav2vec 2.0 models with a CTC head (MMS, Omnilingual ASR CTC).

## How it works

The model predicts a token for each frame, including a blank symbol. Decoding collapses repeated tokens and blanks, in one pass with no autoregressive loop. Output tokens are treated as conditionally independent of each other (verified, as stated in [arxiv-1508-01211](../references/sources.md#arxiv-1508-01211)). The original CTC paper [graves-2006-ctc](../references/sources.md#graves-2006-ctc) is listed but was not read, because its PDF host blocked the fetch.

- **FastConformer CTC.** A FastConformer encoder (8x downsampling to 80 ms frames) [arxiv-2305-05084](../references/sources.md#arxiv-2305-05084) with a linear layer that gives per-frame token probabilities including a blank (per the architecture record).
- **SenseVoice.** An encoder-only, non-autoregressive model that emits all output tokens in one pass, with extra prompt tokens for language, emotion and audio events (per the architecture record) [github-funaudiollm-sensevoice](../references/sources.md#github-funaudiollm-sensevoice) [arxiv-2407-04051](../references/sources.md#arxiv-2407-04051).
- **wav2vec 2.0.** A convolutional feature encoder and Transformer pre-trained without labels, then fine-tuned with a CTC head. It reaches 4.8/8.2 WER on LibriSpeech clean/other with 10 minutes of labels (verified, as stated in the paper) [arxiv-2006-11477](../references/sources.md#arxiv-2006-11477).

## Effect on latency, accuracy, memory and stability

| Aspect | Effect | Evidence |
|---|---|---|
| Latency | The fastest family on the Open ASR Leaderboard: FastConformer CTC Large reaches RTFx 6400. SenseVoiceSmall's makers say it is more than 5x faster than Whisper-Small and 15x faster than Whisper-Large. | verified [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961); makers' claim [github-funaudiollm-sensevoice](../references/sources.md#github-funaudiollm-sensevoice) |
| Accuracy | Conditional independence means no language model inside the decoder. On the same cache-aware streaming encoder, the CTC head is less accurate than the RNN-T head at every latency: 7.1% against 6.3% WER at 1360 ms. | verified [arxiv-1508-01211](../references/sources.md#arxiv-1508-01211) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279) |
| Memory | No decoder and no KV cache; only the encoder and a linear output layer are held. | from the architecture, not a measurement |
| Stability | In the cache-aware streaming setting, CTC revisions come only from look-ahead. | verified [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279) |

### Timestamps and forced alignment

CTC forced alignment runs a Viterbi path over frame-wise CTC emissions for a known transcript. CTC outputs are "spiky", so a label's activation may not cover its whole duration, and torchaudio offered a `<star>` token for untranscribed stretches. The `forced_align` API was deprecated in torchaudio 2.8 and removed in 2.9 (verified) [docs-pytorch-audio-ctc-forced-alignment](../references/sources.md#docs-pytorch-audio-ctc-forced-alignment). Canary-1B v2 uses an auxiliary CTC model for its timestamps (verified) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128); see [encoder-decoder.md](encoder-decoder.md).

## Models in the data

| Architecture | Models |
|---|---|
| FastConformer CTC | no standalone model in the data; the CTC head of the [cache-aware streaming models](transducer.md) and Canary's timestamp model use it |
| Non-autoregressive CTC (SenseVoice) | [SenseVoice-Small](../models/sensevoice-small.md) |
| wav2vec 2.0 with CTC head | [MMS-1B-all](../models/mms-1b-all.md), [Omnilingual ASR CTC 300M v2 (omniASR_CTC_300M_v2)](../models/omniasr-ctc-300m-v2.md) |

## Sources

[graves-2006-ctc](../references/sources.md#graves-2006-ctc) [arxiv-1508-01211](../references/sources.md#arxiv-1508-01211) [arxiv-2305-05084](../references/sources.md#arxiv-2305-05084) [arxiv-2510-06961](../references/sources.md#arxiv-2510-06961) [arxiv-2312-17279](../references/sources.md#arxiv-2312-17279) [arxiv-2006-11477](../references/sources.md#arxiv-2006-11477) [arxiv-2407-04051](../references/sources.md#arxiv-2407-04051) [github-funaudiollm-sensevoice](../references/sources.md#github-funaudiollm-sensevoice) [hf-facebook-mms-1b-all](../references/sources.md#hf-facebook-mms-1b-all) [github-facebookresearch-omnilingual-asr](../references/sources.md#github-facebookresearch-omnilingual-asr) [docs-pytorch-audio-ctc-forced-alignment](../references/sources.md#docs-pytorch-audio-ctc-forced-alignment) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128)

## Open questions

- The original CTC paper (Graves et al., 2006) could not be fetched and was not read.
- No source gives peak memory or revision rates for CTC models in streaming use.

Last verified: 2027-01-01
