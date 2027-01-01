# Codec language models

This page covers models that treat speech as discrete tokens from a neural audio codec and model them with a language model: codec-LM text-to-speech (VALL-E, Orpheus, CSM, Chatterbox, Kyutai TTS) and full-duplex spoken dialogue (Moshi). Kyutai's delayed-streams speech recognizer, which also runs over codec tokens, is on [streaming.md](streaming.md).

## How it works

- **Codec-LM TTS.** Text-to-speech is treated as language modelling over codec tokens, prompted with a short recording of a speaker to clone the voice. VALL-E models codec tokens from text plus a short voice prompt and was trained on 60K hours of English (verified) [arxiv-2301-02111](../references/sources.md#arxiv-2301-02111).
- **Full-duplex (Moshi).** One model handles the user's and the system's audio as codec tokens. It predicts time-aligned text before audio ("Inner Monologue") and reports 160 ms theoretical and 200 ms practical latency (makers' claim) [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037). The theoretical figure is an 80 ms Mimi frame plus an 80 ms acoustic delay (makers' claim) [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi).

Models in the data, as their records describe them:

- Orpheus is a Llama-3.2-3B language model fine-tuned to emit SNAC audio tokens [github-canopyai-orpheus-tts](../references/sources.md#github-canopyai-orpheus-tts).
- CSM is a Llama-based backbone and small audio decoder that generate Mimi codes from text and the audio of earlier turns [github-sesameailabs-csm](../references/sources.md#github-sesameailabs-csm).
- Kyutai TTS 1.6B is built on delayed streams modelling and starts speaking after the first few words of text [hf-kyutai-tts-1-6b-en-fr](../references/sources.md#hf-kyutai-tts-1-6b-en-fr).
- Chatterbox is Resemble AI's 0.5B English zero-shot voice-cloning TTS; Chatterbox Turbo (350M) distils the speech-token-to-mel decoder to a single step [hf-resembleai-chatterbox](../references/sources.md#hf-resembleai-chatterbox) [hf-resembleai-chatterbox-turbo](../references/sources.md#hf-resembleai-chatterbox-turbo).

## Effect on latency, accuracy, memory and stability

### Latency

| Model | Time to first audio | Conditions | Evidence |
|---|---:|---|---|
| Kyutai TTS 1.6B | 150 ms | batch 1 (RTF 3.2) | makers' claim [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753) |
| Kyutai TTS 1.6B | 403 ms | batch 64 (RTF 2.1, throughput 137.3) | makers' claim [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753) |
| Orpheus 3B | ~200 ms (~100 ms with input streaming) | hardware not stated | makers' claim [github-canopyai-orpheus-tts](../references/sources.md#github-canopyai-orpheus-tts) |
| Moshi | 200 ms practical, 160 ms theoretical | overall dialogue latency | makers' claim [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037) |

### Accuracy of the generated speech

On the Kyutai DSM paper's English long-form dialogs and monologues set, WER of a recognizer run on the synthesized speech, and speaker similarity [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753):

| Model | WER | Speaker similarity | Evidence |
|---|---:|---:|---|
| Kyutai TTS | 1.72% | 80.90% (turn-by-turn) | makers' claim |
| Chatterbox | 1.95% | 66.92% | independent measurement (by Kyutai) |
| Orpheus 3B | 3.51% | 38.86% | independent measurement (by Kyutai) |
| CSM-1B | 3.82% | 74.44% | independent measurement (by Kyutai) |

Moshi's spoken question answering, paper Table 8: Spoken Web Questions 26.6%, Spoken LlaMA Questions 62.3%, Audio TriviaQA 22.8% (makers' claim) [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037).

### Memory

The models in the data range from 350M parameters (Chatterbox Turbo) to about 8B (Moshi) (per the data records). No source gives run-time memory.

### Stability

Codec-LM TTS output is audio, so transcript stability does not apply. In Moshi the inner text stream is predicted before the audio it belongs to [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037).

### Cascade or single model

These models replace the ASR, LLM and TTS stages of a cascade with one network. No independent, same-hardware comparison of their latency and WER against a cascaded pipeline was found (open question).

## Models in the data

| Architecture | Models |
|---|---|
| Codec-LM TTS | [Chatterbox](../models/chatterbox.md), [Chatterbox-Turbo](../models/chatterbox-turbo.md), [CSM-1B](../models/csm-1b.md), [Kyutai TTS 1.6B en_fr](../models/kyutai-tts-1-6b-en-fr.md), [Orpheus TTS 3B 0.1 (finetune-prod)](../models/orpheus-3b-0-1-ft.md) |
| Full-duplex codec LM | [Moshi (Moshiko)](../models/moshiko.md) |
| Delayed streams over codec tokens (ASR) | [Kyutai STT 1B en_fr (stt-1b-en_fr)](../models/kyutai-stt-1b-en-fr.md), [Kyutai STT 2.6B en (stt-2.6b-en)](../models/kyutai-stt-2-6b-en.md), on [streaming.md](streaming.md) |

## Sources

[arxiv-2301-02111](../references/sources.md#arxiv-2301-02111) [arxiv-2410-00037](../references/sources.md#arxiv-2410-00037) [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi) [arxiv-2509-08753](../references/sources.md#arxiv-2509-08753) [github-canopyai-orpheus-tts](../references/sources.md#github-canopyai-orpheus-tts) [github-sesameailabs-csm](../references/sources.md#github-sesameailabs-csm) [hf-kyutai-tts-1-6b-en-fr](../references/sources.md#hf-kyutai-tts-1-6b-en-fr) [hf-resembleai-chatterbox](../references/sources.md#hf-resembleai-chatterbox) [hf-resembleai-chatterbox-turbo](../references/sources.md#hf-resembleai-chatterbox-turbo)

## Open questions

- No same-hardware comparison of a full-duplex model against a cascaded ASR, LLM and TTS pipeline.
- No run-time memory figures for these models.

Last verified: 2027-01-01
