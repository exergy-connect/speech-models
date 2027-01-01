# Text-to-speech acoustic models: VITS and StyleTTS 2

This page covers the non-autoregressive text-to-speech models in the data: VITS (used by Piper voices) and StyleTTS 2 (used by Kokoro). Codec-language-model TTS (Orpheus, CSM, Chatterbox, Kyutai TTS) is on [codec-language-model.md](codec-language-model.md).

## How it works

- **VITS.** A parallel end-to-end TTS model that combines a conditional variational autoencoder, normalizing flows, adversarial training and a stochastic duration predictor, and produces the waveform without a separate vocoder (verified) [arxiv-2106-06103](../references/sources.md#arxiv-2106-06103). Piper voices are VITS models exported to ONNX Runtime; each voice is an `.onnx` plus `.onnx.json` file (verified) [github-piper1-gpl-voices](../references/sources.md#github-piper1-gpl-voices).
- **StyleTTS 2.** A non-autoregressive model that samples a speaking style with a diffusion model and is trained adversarially against a frozen 12-layer WavLM discriminator; it is reported to exceed ground-truth recordings on LJSpeech (makers' claim; the fetched copy held the conclusion and appendix, not the abstract) [arxiv-2306-07691](../references/sources.md#arxiv-2306-07691). Kokoro-82M uses StyleTTS 2 with ISTFTNet, decoder only, and v1.0 has 54 voices in 8 languages (verified) [hf-hexgrad-kokoro-82m](../references/sources.md#hf-hexgrad-kokoro-82m).

## Effect on latency, memory and quality

Both families generate a whole utterance in parallel rather than token by token, so cost scales with the length of the output rather than with a decoding loop (from the architecture descriptions above).

Speed on small CPUs, as real-time factor (RTF, seconds of compute per second of audio; below 1 is faster than real time):

| Model | Hardware | Runtime | RTF | Evidence |
|---|---|---|---:|---|
| Piper en_US-lessac-medium | Raspberry Pi 4 Model B, 4 threads (1 thread) | sherpa-onnx | 0.357 (0.774) | independent measurement [sherpa-onnx-docs-vits](../references/sources.md#sherpa-onnx-docs-vits) |
| Kokoro multi-lang v1.0 | Raspberry Pi 4 Model B, 4 threads (1 thread) | sherpa-onnx | 3.191 (7.635) | independent measurement [sherpa-onnx-docs-kokoro](../references/sources.md#sherpa-onnx-docs-kokoro) |

So on that board Piper runs faster than real time and Kokoro does not. [micro-root](../systems/micro-root.md) synthesizes a 557-frame Piper utterance in 131.2 ms on the T480 CPU (verified, per the architecture record) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme).

Model sizes: the sherpa-onnx Piper lessac-medium voice is listed at 61 MB [sherpa-onnx-docs-vits](../references/sources.md#sherpa-onnx-docs-vits); Kokoro multi-lang v1.0 `model.onnx` is 310 MB [sherpa-onnx-docs-kokoro](../references/sources.md#sherpa-onnx-docs-kokoro).

Kokoro cannot clone voices; it offers only preset voices (per the data record) [hf-hexgrad-kokoro-82m](../references/sources.md#hf-hexgrad-kokoro-82m).

## Stability

Not applicable: these models produce audio, not interim transcripts. For streaming speech output from text that is still arriving, see Kyutai TTS on [codec-language-model.md](codec-language-model.md).

## Models in the data

| Architecture | Models |
|---|---|
| VITS | [Piper en_US-lessac-medium](../models/piper-en-us-lessac-medium.md) |
| StyleTTS 2 | [Kokoro-82M v1.0](../models/kokoro-82m.md) |

## Sources

[arxiv-2106-06103](../references/sources.md#arxiv-2106-06103) [arxiv-2306-07691](../references/sources.md#arxiv-2306-07691) [hf-hexgrad-kokoro-82m](../references/sources.md#hf-hexgrad-kokoro-82m) [github-piper1-gpl-voices](../references/sources.md#github-piper1-gpl-voices) [sherpa-onnx-docs-tts](../references/sources.md#sherpa-onnx-docs-tts) [sherpa-onnx-docs-vits](../references/sources.md#sherpa-onnx-docs-vits) [sherpa-onnx-docs-kokoro](../references/sources.md#sherpa-onnx-docs-kokoro) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme)

## Open questions

- No quality comparison (listening test or intelligibility WER) of Piper and Kokoro on the same set was found.
- The StyleTTS 2 title and abstract were not in the fetched text.

Last verified: 2027-01-01
