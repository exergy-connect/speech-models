# Multilingual decoding, language identification and translation

This page compares how the core speech models handle more than one language: whether they identify the language themselves or need it as a prompt, and whether they translate as well as transcribe. It covers Canary, Parakeet, Whisper, Qwen3-ASR and the Nemotron streaming models.

## Summary

| Model | Languages | Language identification | Translation |
|---|---|---|---|
| [Canary-1B v2](../models/canary-1b-v2.md) | 25 European | prompt: `source_lang` and `target_lang` | 24 languages into English and English into 24 |
| [Parakeet TDT 0.6B v3](../models/parakeet-tdt-0.6b-v3.md) | the same 25 | automatic, no prompt (makers' claim) | none |
| [Parakeet TDT 0.6B v2](../models/parakeet-tdt-0.6b-v2.md) | English | not applicable | none |
| [Whisper large-v3-turbo](../models/whisper-large-v3-turbo.md) | 100 language codes | automatic, or pass a language | not trained for it |
| [Qwen3-ASR-0.6B](../models/qwen3-asr-0.6b.md) and [Qwen3-ASR-1.7B](../models/qwen3-asr-1.7b.md) | 52 languages and dialects (makers' claim) | output starts with "language X" | none |
| [Nemotron Speech Streaming EN 0.6B](../models/nemotron-speech-streaming-en-0.6b.md) | English | none | none |
| [Nemotron 3.5 ASR Streaming 0.6B](../models/nemotron-3.5-asr-streaming-0.6b.md) | 40 language-locales (makers' claim) | language prompt, or `auto` | none |

Sources for each row are in the sections below.

## Canary: prompt-based source and target language

- Canary-1B v2 covers 25 European languages and translates X→en and en→X (verified) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2).
- Language identification is not documented as automatic: NVIDIA's examples always pass `source_lang` and `target_lang` (verified) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2). NeMo-Speech.cpp and transcribe.cpp both require a language hint (verified) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models) [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2).
- The same prompt pair selects transcription or translation, so one model serves both tasks (per the architecture record) [hf-transformers-doc-canary](../references/sources.md#hf-transformers-doc-canary).
- Translation quality on FLEURS: X→en COMET 79.30 / BLEU 29.08; en→X COMET 84.56 / BLEU 29.4 (makers' claim) [hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2).
- For translation output, segment timestamps are recommended over word timestamps (verified) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128).
- [micro-root](../systems/micro-root.md) adds an `auto` mode that predicts the language from the encoded audio. This is micro-root's own feature, not NVIDIA's (verified) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme).

## Parakeet v3: automatic choice without a label

- Parakeet TDT 0.6B v3 covers the same 25 languages as Canary-1B v2 (verified) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3).
- NVIDIA says it detects the language automatically, with no prompt (makers' claim) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3).
- No API read returns the detected language (open question).
- It transcribes only; it does not translate.

## Whisper: language tokens, and turbo does not translate

- Whisper's decoder is prompted with special tokens for language, task and timestamps; the tokenizer has 100 language codes (verified) [github-openai-whisper-tokenizer](../references/sources.md#github-openai-whisper-tokenizer).
- Whisper large-v3-turbo identifies the language automatically, or takes one you pass (verified) [hf-openai-whisper-large-v3-turbo](../references/sources.md#hf-openai-whisper-large-v3-turbo).
- Turbo was **not trained for translation**: `--task translate` returns the original language (verified) [github-openai-whisper](../references/sources.md#github-openai-whisper). transcribe.cpp's turbo page says both that it does and that it does not translate (verified, as an error on that page) [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo).
- The older multilingual checkpoints, such as Whisper medium, translate to English; [micro-root](../systems/micro-root.md) runs Whisper medium for Arabic-to-English translation (per the data record) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme).

## Qwen3-ASR: language in the output

- Each model is an AuT audio encoder feeding a Qwen3 language model (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337), covering 52 languages and dialects (makers' claim) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- The output starts with "language X" and then the transcript, or "language None" when there is no speech (verified) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337).
- Language identification accuracy averages 96.8% (0.6B) and 97.9% (1.7B) over MLS, Common Voice, MLC-SLM and FLEURS (makers' claim) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b).
- llama.cpp recently merged fixes for language handling in `/v1/audio/transcriptions` (verified) [github-ggml-org-llama-cpp-prs](../references/sources.md#github-ggml-org-llama-cpp-prs).
- No translation.

## Nemotron streaming models

- Nemotron Speech Streaming EN is English only, with no language identification and no translation (verified) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b).
- Nemotron 3.5 ASR Streaming fuses a 128-slot one-hot language prompt into the decoder input. You can set `target_lang` or use `auto`; `auto` appends a tag such as `<en-US>` (verified) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b).
- Auto mode costs accuracy: at 80 ms chunks, the transcription-ready average goes from 10.38% to 11.14% (makers' claim) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b).
- NVIDIA describes it as covering 40 languages (makers' claim) [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech). No translation.

## Speech translation against transcription

Only Canary among these core models translates in both directions. Whisper's older multilingual checkpoints, such as tiny and medium, translate into English (per the data records) [hf-openai-whisper-medium](../references/sources.md#hf-openai-whisper-medium) [hf-openai-whisper-tiny](../references/sources.md#hf-openai-whisper-tiny), and turbo does not translate at all. A pipeline that needs translation from Parakeet, Qwen3-ASR or Nemotron output would have to add a separate text translation step (an inference from the rows above). TDT was also applied to speech translation in its paper, at 2.27x the speed of a conventional transducer with +1 BLEU on MUST-C (makers' claim) [arxiv-2304-06795](../references/sources.md#arxiv-2304-06795).

## Scoring across languages

The Open ASR multilingual track scores each model only on the languages it supports: Parakeet v3 on 6, Qwen3-ASR-1.7B on 8 (verified) [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard). Multilingual averages from different models therefore cover different language sets; see [../benchmarks/README.md](../benchmarks/README.md).

## Sources

[hf-nvidia-canary-1b-v2](../references/sources.md#hf-nvidia-canary-1b-v2) [hf-transformers-doc-canary](../references/sources.md#hf-transformers-doc-canary) [arxiv-2509-14128](../references/sources.md#arxiv-2509-14128) [github-nvidia-nemo-speech-cpp-asr-models](../references/sources.md#github-nvidia-nemo-speech-cpp-asr-models) [transcribe-cpp-canary-1b-v2](../references/sources.md#transcribe-cpp-canary-1b-v2) [micro-root-canary-readme](../references/sources.md#micro-root-canary-readme) [hf-nvidia-parakeet-tdt-0.6b-v3](../references/sources.md#hf-nvidia-parakeet-tdt-0.6b-v3) [github-openai-whisper-tokenizer](../references/sources.md#github-openai-whisper-tokenizer) [hf-openai-whisper-large-v3-turbo](../references/sources.md#hf-openai-whisper-large-v3-turbo) [github-openai-whisper](../references/sources.md#github-openai-whisper) [hf-openai-whisper-medium](../references/sources.md#hf-openai-whisper-medium) [hf-openai-whisper-tiny](../references/sources.md#hf-openai-whisper-tiny) [transcribe-cpp-whisper-large-v3-turbo](../references/sources.md#transcribe-cpp-whisper-large-v3-turbo) [micro-root-llm-readme](../references/sources.md#micro-root-llm-readme) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337) [hf-qwen-qwen3-asr-0.6b](../references/sources.md#hf-qwen-qwen3-asr-0.6b) [github-ggml-org-llama-cpp-prs](../references/sources.md#github-ggml-org-llama-cpp-prs) [hf-nvidia-nemotron-speech-streaming-en-0.6b](../references/sources.md#hf-nvidia-nemotron-speech-streaming-en-0.6b) [hf-nvidia-nemotron-3.5-asr-streaming-0.6b](../references/sources.md#hf-nvidia-nemotron-3.5-asr-streaming-0.6b) [github-nvidia-nemo-speech](../references/sources.md#github-nvidia-nemo-speech) [arxiv-2304-06795](../references/sources.md#arxiv-2304-06795) [github-huggingface-open-asr-leaderboard](../references/sources.md#github-huggingface-open-asr-leaderboard)

## Open questions

- Whether any Parakeet v3 API returns the language it detected.
- Whether NeMo-Speech.cpp's converter accepts the Canary-1B v2 checkpoint.

Last verified: 2027-01-01
