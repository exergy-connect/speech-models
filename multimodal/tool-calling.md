# Tool calling and structured output

This page covers how open-weight models expose tool calls, how runtimes constrain output to a grammar or JSON schema (llama.cpp's GBNF, vLLM's structured outputs), and what that means for a voice agent that turns speech into commands.

Labels: *(verified)* read in the source; *(makers' claim)* the makers' own figure; *(estimate)* this collection's reasoning, not a measurement.

## How the models expose tool calls

Each family uses its own format, and the runtime has to parse it (verified):

| Model family | Tool-call format | Source |
|---|---|---|
| gpt-oss | OpenAI's harmony format; browsing, Python and function calling built in; Structured Outputs supported | [hf-openai-gpt-oss-20b](../references/sources.md#hf-openai-gpt-oss-20b) [openai-introducing-gpt-oss](../references/sources.md#openai-introducing-gpt-oss) |
| Qwen3.5 | `qwen3_coder` tool-call parser and `qwen3` reasoning parser in vLLM and SGLang | [github-qwenlm-qwen3-5](../references/sources.md#github-qwenlm-qwen3-5) |
| Qwen4 | tools passed through the chat template; `reasoning_effort` off/low/high/xhigh | [hf-blog-qwen4](../references/sources.md#hf-blog-qwen4) |
| Phi-4-mini | tools as JSON in the system prompt, inside `<\|tool\|>` tokens | [hf-microsoft-phi-4-mini-instruct](../references/sources.md#hf-microsoft-phi-4-mini-instruct) |
| SmolLM3 | `xml_tools` (JSON inside `<tool_call>`) or `python_tools` (Python calls inside `<code>`) | [hf-huggingfacetb-smollm3-3b](../references/sources.md#hf-huggingfacetb-smollm3-3b) |
| LFM3 | XML blocks (`<tool_call>`, `<function=...>`, `<parameter=...>`) and deferred tool loading | [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) |
| Gemma 4 | "native structured tool use", no format given on the card | [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card) |
| Gemma 3 | function calling and structured output, per Google's launch post | [google-blog-gemma-3](../references/sources.md#google-blog-gemma-3) |
| Kimi K3 | earlier `reasoning_content` and `tool_calls` must be passed back each turn | [hf-moonshotai-kimi-k3](../references/sources.md#hf-moonshotai-kimi-k3) |
| Mistral 5 Nano | `mistral` parser with automatic tool choice | [hf-mistralai-nemochonk-nano](../references/sources.md#hf-mistralai-nemochonk-nano) |
| Step-Audio 2 | its own `step_audio_2` tool-call parser in StepFun's vLLM fork | [github-stepfun-ai-step-audio2](../references/sources.md#github-stepfun-ai-step-audio2) |

Among the audio models, Voxtral Mini 3B makes function calls from spoken requests [hf-mistralai-voxtral-mini-3b-2507](../references/sources.md#hf-mistralai-voxtral-mini-3b-2507), Step-Audio 2 documents tool calls through its parser, and Moshi's card says it cannot call tools [hf-kyutai-moshiko-pytorch-bf16](../references/sources.md#hf-kyutai-moshiko-pytorch-bf16). Phi-4-mini's card warns that it can invent function names or URLs, so calls must be validated [hf-microsoft-phi-4-mini-instruct](../references/sources.md#hf-microsoft-phi-4-mini-instruct).

## Published tool-call scores for small models

| Model | BFCL version | Score |
|---|---|---:|
| SmolLM3-3B, no thinking | not stated | 92.3 |
| LFM3-1.7B | V4 | 71.39 |
| Llama 3.2 3B | V2 | 67.0 |
| Qwen3.5-9B | V4 | 66.1 |
| Qwen3.5-4B | V4 | 50.3 |
| Llama 3.2 1B | V2 | 25.7 |
| Qwen3.5-0.8B | V4 | 25.3 |

All are makers' claims [hf-huggingfacetb-smollm3-3b](../references/sources.md#hf-huggingfacetb-smollm3-3b) [hf-liquidai-lfm3-1-7b](../references/sources.md#hf-liquidai-lfm3-1-7b) [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct) [hf-qwen-qwen3-5-9b](../references/sources.md#hf-qwen-qwen3-5-9b) [hf-qwen-qwen3-5-4b](../references/sources.md#hf-qwen-qwen3-5-4b) [hf-qwen-qwen3-5-0-8b](../references/sources.md#hf-qwen-qwen3-5-0-8b). BFCL versions differ, so these numbers rank models only loosely. Quantization moves them too: Meta's 4-bit SpinQuant build lowers BFCL V2 from 25.7 to 15.9 (1B) and from 67.0 to 60.1 (3B); QLoRA keeps more (23.7 and 63.5) (makers' claim) [hf-meta-llama-3-2-1b-instruct](../references/sources.md#hf-meta-llama-3-2-1b-instruct). Gemma 4 gives no IFEval or BFCL score [google-gemma-4-model-card](../references/sources.md#google-gemma-4-model-card).

## llama.cpp: grammars and tool calls

- **GBNF** is llama.cpp's grammar format for constraining output, for example to valid JSON. It works in the CLI, completion and server tools (verified) [github-ggml-org-llama-cpp-grammars](../references/sources.md#github-ggml-org-llama-cpp-grammars).
- **JSON Schema.** A subset is converted to GBNF. It can be passed as `json_schema` to completion endpoints, as `response_format` to `/chat/completions`, or with `--json` / `-j` on the command line (verified) [github-ggml-org-llama-cpp-grammars](../references/sources.md#github-ggml-org-llama-cpp-grammars).
- **Limits of the schema converter** (verified) [github-ggml-org-llama-cpp-grammars](../references/sources.md#github-ggml-org-llama-cpp-grammars):
  - `additionalProperties` defaults to false.
  - Nested `$ref`s are broken, and `properties` cannot be mixed with `anyOf`/`oneOf`.
  - `minimum`/`maximum` work only for integers.
  - There is no `uniqueItems`, `not` or `if`/`then`/`else`.
  - Unsupported features are skipped silently, so a schema can look enforced when part of it is not.
- **Tool calls.** `llama-server --jinja` supports OpenAI-style tool calls, with native handlers for Llama 3.x, Hermes/Qwen 2.5, Mistral Nemo, DeepSeek R1, GPT-OSS (Harmony) and others, and a "Generic" fallback for unrecognized templates that uses more tokens. Parallel tool calls are off by default (`parallel_tool_calls: true` turns them on) (verified) [github-ggml-org-llama-cpp-function-calling](../references/sources.md#github-ggml-org-llama-cpp-function-calling).
- The function-calling document does not list Qwen3.5, Qwen4, Gemma 4, LFM3 or SmolLM3 among the native handlers; their calls may go through the generic handler or through handlers the document has not caught up with.

## vLLM: structured outputs and tool choice

- **Structured outputs.** vLLM v0.34.0 constrains output by `choice`, `regex`, `json`, `grammar` or `structural_tag`, passed in `extra_body={"structured_outputs": ...}` or `response_format`. The backends are xgrammar and guidance, with `auto` as the default (verified) [vllm-docs-structured-outputs](../references/sources.md#vllm-docs-structured-outputs).
- The old `guided_*` fields were removed in v0.12.0, and LM Format Enforcer is deprecated (verified) [vllm-docs-structured-outputs](../references/sources.md#vllm-docs-structured-outputs).
- With reasoning models, structured output can be switched off unless reasoning is parsed out. Grammars that include tool-call boundaries need the real special-token ids (verified) [vllm-docs-structured-outputs](../references/sources.md#vllm-docs-structured-outputs).
- **Tool choice** (v0.33.0) (verified) [vllm-docs-tool-calling](../references/sources.md#vllm-docs-tool-calling):
  - `tool_choice: "required"` and a named function use structured outputs, so a parsable call is guaranteed, though not a good one. Mistral's official format is an exception.
  - `auto` parses calls from free text unless strict mode (`strict: true` or `--tool-strict-level`) is on, so arguments can be malformed.
  - Parsers include `openai` (gpt-oss), `llama3_json` (Llama 3.x, no parallel calls), `llama4_pythonic`, `mistral`, `kimi_k2` and `deepseek_v31`. No parser is listed for Phi-4-mini or LFM.

## What this means for a voice agent

A voice command passes through the recognizer before the model sees it, so the model's input already carries recognition errors, missing punctuation and, for some recognizers, output that still needs inverse text normalization, as Canary-180M-Flash's profile notes [hf-nvidia-canary-180m-flash](../references/sources.md#hf-nvidia-canary-180m-flash). The points below are this collection's reading of the facts above (estimate):

- **Constrain the output.** On a device, reliable tool calls come from the runtime constraining output to a schema more than from a model's BFCL score. A 1B model with a GBNF or JSON-schema grammar produces valid JSON every time; what the grammar cannot fix is a wrong choice of function or argument value.
- **Use enumerations where the set is closed.** Device names, rooms or modes written as an `enum` or `choice` constraint turn a misheard word into the nearest allowed value or a rejection, instead of a call to something that does not exist. This matters most for models that invent names, as Phi-4-mini's card warns.
- **Keep the schema inside the converter's subset.** Because llama.cpp skips unsupported JSON Schema features silently, validate the call again after decoding.
- **Watch the latency cost.** Thinking modes add tokens before the call; the Qwen3.5 and SmolLM3 cards show that thinking also changes instruction-following scores (SmolLM3 IFEval 76.7 without, 71.2 with; Qwen3.5-0.8B 52.1 without, 44.0 with) [hf-huggingfacetb-smollm3-3b](../references/sources.md#hf-huggingfacetb-smollm3-3b) [hf-qwen-qwen3-5-0-8b](../references/sources.md#hf-qwen-qwen3-5-0-8b). For short commands, thinking off is the faster starting point.
- **In micro-root**, which uses its own decoder rather than llama.cpp, the same idea applies: mask logits to the tokens a grammar allows, which needs a token-level grammar matcher in the engine. See [../systems/micro-root.md](../systems/micro-root.md).
- **Single-model alternatives.** Voxtral Mini 3B and Step-Audio 2 take speech in and emit calls directly, which removes the transcript hand-off but also removes the chance to inspect or correct the transcript; neither publishes a CPU path fast enough for a board (see [audio-and-omni.md](audio-and-omni.md)).

## Open questions

- Which llama.cpp handler parses tool calls for Qwen3.5, Qwen4, Gemma 4, LFM3 and SmolLM3.
- Gemma 4's tool-call format and score.
- Which BFCL version SmolLM3's 92.3 uses.
- Tool-call accuracy when the input is a recognizer's transcript rather than typed text; no source here measures it.
- Whether grammar-constrained decoding slows decoding measurably on CPU boards; no figure was found.

Last verified: 2027-01-01
