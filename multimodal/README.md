# Language and multimodal models

This folder covers the language models that sit between speech in and speech out, and the models that combine text with audio, images and video. The pages are written by hand from the research notes and the xFrame data; every figure links to its entry in [../references/sources.md](../references/sources.md).

| Page | What it covers |
|---|---|
| [language-models.md](language-models.md) | Foundation and small language models as of 2027-01-01: parameters, active parameters, context, licence, tool-call format and smallest GGUF, with the measured figures for ARM boards, laptops and GPUs. |
| [audio-and-omni.md](audio-and-omni.md) | Speech-to-speech, real-time conversational and audio-understanding models (Moshi, Qwen2.5-Omni, Qwen3-Omni, Kimi-Audio, Step-Audio 2 mini, Ultravox, Gemma 3n and Gemma 4 audio, Phi-4-multimodal, Voxtral), their published latencies and deployment needs. |
| [tool-calling.md](tool-calling.md) | Tool calling and structured output: each family's format, grammar-constrained decoding in llama.cpp, vLLM structured outputs, and what that means for voice commands. |

## Where language, audio, image and video meet

The models in this collection join modalities in four ways:

- **Text-only language models** read and write text. In a voice system they need a recognizer in front and a speech synthesizer behind. Examples: Llama 3.2, Phi-4-mini, SmolLM3, LFM3, gpt-oss [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) [hf-microsoft-phi-4-mini-instruct](../references/sources.md#hf-microsoft-phi-4-mini-instruct) [hf-huggingfacetb-smollm3-3b](../references/sources.md#hf-huggingfacetb-smollm3-3b) [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) [hf-openai-gpt-oss-20b](../references/sources.md#hf-openai-gpt-oss-20b).
- **Language models with encoders for other inputs.** A vision or audio encoder turns its input into tokens for the language model; output stays text. Qwen3.5 and Qwen4 add a vision encoder [hf-qwen-qwen3-5-0-8b](../references/sources.md#hf-qwen-qwen3-5-0-8b) [hf-qwen-qwen4-35b-a3b](../references/sources.md#hf-qwen-qwen4-35b-a3b); Gemma 4 E2B and E4B take images, video and audio clips of up to 30 s [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card); Phi-4-multimodal takes images and audio [hf-microsoft-phi-4-multimodal-instruct](../references/sources.md#hf-microsoft-phi-4-multimodal-instruct). Speech LLMs such as Voxtral, Qwen3-ASR and Ultravox use the same pattern for audio [hf-mistralai-voxtral-mini-3b-2507](../references/sources.md#hf-mistralai-voxtral-mini-3b-2507) [arxiv-2601-21337](../references/sources.md#arxiv-2601-21337) [github-fixie-ai-ultravox](../references/sources.md#github-fixie-ai-ultravox). In llama.cpp the encoder is a separate `mmproj` file, which llama.cpp advises keeping at bf16 or q8 (verified) [github-ggml-org-llama-cpp-quantize](../references/sources.md#github-ggml-org-llama-cpp-quantize).
- **Thinker-talker omni models.** A "Thinker" language model reads text, images, audio and video, and a "Talker" turns its output into streaming speech, all in one checkpoint: Qwen2.5-Omni and Qwen3-Omni [github-qwenlm-qwen2-5-omni](../references/sources.md#github-qwenlm-qwen2-5-omni) [github-qwenlm-qwen3-omni](../references/sources.md#github-qwenlm-qwen3-omni). Kimi-Audio and Step-Audio 2 also produce audio tokens alongside text [github-moonshotai-kimi-audio](../references/sources.md#github-moonshotai-kimi-audio) [github-stepfun-ai-step-audio2](../references/sources.md#github-stepfun-ai-step-audio2).
- **Full-duplex codec language models.** Moshi models the user's and its own audio as parallel streams of Mimi codec tokens, with an inner text monologue, so it can listen while it speaks [github-kyutai-labs-moshi](../references/sources.md#github-kyutai-labs-moshi).

The further down this list, the fewer stages a voice system has, and the less published evidence there is for running it on commodity hardware: the omni and full-duplex models publish latency only for data-centre GPUs, and llama.cpp runs the omni models' audio input but not their speech output (verified) [github-ggml-org-llama-cpp-multimodal](../references/sources.md#github-ggml-org-llama-cpp-multimodal). [../speech/realtime-pipeline.md](../speech/realtime-pipeline.md) compares cascades with full-duplex systems, and [../systems/local-voice-assistant.md](../systems/local-voice-assistant.md) builds stacks from both.

## Open questions

- Which runtimes support audio input for Gemma 3n and Gemma 4, and at what CPU speed.
- No measured end-to-end voice-turn latency exists for any omni model in this collection.

Last verified: 2027-01-01
