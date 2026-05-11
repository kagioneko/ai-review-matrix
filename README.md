# AI Review Matrix

AI Review Matrix is a local prompt-generation tool for assigning review roles across risks such as public backlash, legal and ethical concerns, misinformation, security, reader empathy, and overstatement.

It does not connect to external AI APIs.
It does not send user input to any LLM or external service.
It only generates local, copy-and-paste review prompts.

These tools are small local-first experiments for designing AI workflows through semantic roles, not benchmarks or claims about model internals.

これらのツールは、AIモデルの内部構造を断定するものではなく、意味的な役割分担によってAIワークフローを設計するためのローカル実験です。

## Concept

The goal is not to ask an AI whether something is safe and then trust it blindly.

The goal is to separate review roles:

- Claude: ethics, public backlash, reader emotion, context risk
- ChatGPT: readability, ambiguity, rewriting, platform-oriented adjustment
- Codex: security, technical correctness, procedures, logs, reproducibility
- Gemini: positive reframing and lighter alternative wording

AI can help review, but humans remain responsible for final decisions.

## Human Final Decision

This tool only helps organize review perspectives.
AI outputs can be wrong, incomplete, outdated, or overly confident.

Do not treat the generated review result as a final judgment.
The final decision to publish, revise, reject, escalate, or consult an expert must always be made by a human.

日本語：

このツールは、査読観点の整理を補助するためのものです。
AIの出力は間違うことがあり、不完全だったり、古かったり、自信過剰だったりする可能性があります。

生成されたレビュー結果を最終判断として扱わないでください。
公開する、修正する、取り下げる、専門家に確認する、といった最終判断は必ず人間が行ってください。

## Phase 1 Features

- Local Gradio UI
- No external AI API connection
- Review target text input
- Publication target selector
- Review category checkboxes
- Risk tolerance selector
- Audience input
- Final decision maker selector
- Recommended primary review AI
- Support review AI
- Risk checklist
- Recommended NeuroState
- Copyable review prompt

## Security Policy

Do not commit secrets to this repository.

Never add:

- API keys
- OAuth client secrets
- Access tokens
- Passwords
- Account credentials
- SSH private keys
- `.env` files
- Cloud service credentials
- Personal authentication files

## Installation

Recommended setup using a virtual environment:

```bash
git clone https://github.com/kagioneko/ai-review-matrix.git
cd ai-review-matrix
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

On Windows PowerShell:

```powershell
git clone https://github.com/kagioneko/ai-review-matrix.git
cd ai-review-matrix
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Then open the local Gradio URL shown in the terminal.

## Related Projects

- [AI Role Assignment Matrix](https://github.com/kagioneko/ai-role-assignment-matrix): Assign AI models to business roles using semantic attractor and NeuroState hypotheses.
- [NeuroState Writing Mixer](https://github.com/kagioneko/neurostate-writing-mixer): Local prompt generator for designing writing paths with NeuroState parameters.
- [Multi-AI Tutor Prompts](https://github.com/kagioneko/neurostate-learning-prompts): Copy-and-paste prompt templates for learning workflows with multiple AI teacher roles.
- [AI Review Matrix](https://github.com/kagioneko/ai-review-matrix): Local prompt generator for review-role assignment across risk categories.

## Disclaimer

This tool is based on an external-observation hypothesis.
It does not claim to reveal the internal architecture, consciousness, or emotion of any AI model.
NeuroState values are prompt-design parameters, not biological measurements.

Important legal, accounting, hiring, medical, safety, and security decisions must be reviewed by a responsible human or qualified expert.

本ツールは外部観測ベースの仮説に基づくものです。
各AIモデルの内部構造・意識・感情を主張するものではありません。
NeuroState値はプロンプト設計用パラメータであり、生物学的測定値ではありません。

法務、経理、採用、医療、安全、セキュリティに関わる重要判断は、必ず責任者または専門家が確認してください。

## License

MIT License.

You are free to use, modify, fork, and extend this project.
Attribution is appreciated.

Fork it, modify it, extend it, or turn it into something weird.
