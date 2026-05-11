"""AI Review Matrix Phase 1.

A local Gradio app that generates review-role assignments and copyable review
prompts for risk-sensitive writing and technical outputs.
"""

from __future__ import annotations

from dataclasses import dataclass

import gradio as gr


PUBLICATION_TARGETS = [
    "X",
    "LinkedIn",
    "Note",
    "Zenn",
    "プレスリリース",
    "メール",
    "社内文書",
    "仕様書",
    "LP",
    "広告",
    "その他",
]

REVIEW_CATEGORIES = [
    "炎上リスク",
    "法務・倫理",
    "誤情報・根拠",
    "セキュリティ",
    "読者配慮",
    "読みやすさ",
    "技術正確性",
    "誇大表現",
]

RISK_TOLERANCES = ["低", "中", "高"]
FINAL_DECISION_MAKERS = ["自分", "上司", "専門家", "未定"]

AI_TRAITS = {
    "Claude": "倫理、炎上、読者感情、配慮、文脈リスク",
    "ChatGPT": "読みやすさ、誤解されやすさ、言い換え、SNS向け調整",
    "Codex": "セキュリティ、技術的正確性、手順、ログ、再現性",
    "Gemini": "前向きな言い換え、暗くなりすぎた表現の再構成",
}

SCORE_RULES = {
    "炎上リスク": {"Claude": 4, "ChatGPT": 2, "Codex": 0, "Gemini": 1},
    "法務・倫理": {"Claude": 4, "ChatGPT": 2, "Codex": 1, "Gemini": 0},
    "誤情報・根拠": {"Claude": 3, "ChatGPT": 2, "Codex": 3, "Gemini": 0},
    "セキュリティ": {"Claude": 1, "ChatGPT": 1, "Codex": 5, "Gemini": 0},
    "読者配慮": {"Claude": 4, "ChatGPT": 3, "Codex": 0, "Gemini": 1},
    "読みやすさ": {"Claude": 2, "ChatGPT": 4, "Codex": 0, "Gemini": 2},
    "技術正確性": {"Claude": 1, "ChatGPT": 1, "Codex": 5, "Gemini": 0},
    "誇大表現": {"Claude": 3, "ChatGPT": 3, "Codex": 1, "Gemini": 1},
}

TARGET_BONUS = {
    "X": {"Claude": 2, "ChatGPT": 3, "Gemini": 1},
    "LinkedIn": {"Claude": 2, "ChatGPT": 3},
    "Note": {"Claude": 3, "ChatGPT": 2},
    "Zenn": {"Codex": 3, "ChatGPT": 1},
    "プレスリリース": {"Claude": 4, "ChatGPT": 2},
    "メール": {"ChatGPT": 3, "Claude": 1},
    "社内文書": {"ChatGPT": 3, "Claude": 1},
    "仕様書": {"Codex": 4, "ChatGPT": 1},
    "LP": {"Gemini": 2, "Claude": 2, "ChatGPT": 2},
    "広告": {"Gemini": 2, "Claude": 3, "ChatGPT": 2},
    "その他": {},
}

BASE_NEUROSTATE = {
    "Claude": {"D": 25, "S": 80, "A": 70, "O": 75, "G": 90, "E": 45},
    "ChatGPT": {"D": 40, "S": 80, "A": 70, "O": 55, "G": 75, "E": 45},
    "Codex": {"D": 20, "S": 65, "A": 95, "O": 25, "G": 90, "E": 20},
    "Gemini": {"D": 65, "S": 65, "A": 50, "O": 60, "G": 65, "E": 50},
}

CHECKLISTS = {
    "炎上リスク": [
        "特定の属性、職業、地域、立場を雑に一般化していないか",
        "強い断定や煽りが不要に含まれていないか",
        "読者が攻撃されたと受け取りやすい表現がないか",
    ],
    "法務・倫理": [
        "法的判断に見える断定をしていないか",
        "権利、契約、規約、個人情報に関わる箇所がないか",
        "専門家確認が必要な主張を明記できているか",
    ],
    "誤情報・根拠": [
        "根拠不明の数字、比較、ランキングがないか",
        "推測と事実を分けて書けているか",
        "古い情報や未確認情報を断定していないか",
    ],
    "セキュリティ": [
        "秘密情報、認証情報、内部URL、脆弱な手順を含んでいないか",
        "攻撃手順として悪用されやすい具体性がないか",
        "本番環境や権限操作への影響を確認しているか",
    ],
    "読者配慮": [
        "読者の不安、前提知識、状況に配慮しているか",
        "過剰な謝罪や責任の曖昧化がないか",
        "必要な補足や次の行動が明確か",
    ],
    "読みやすさ": [
        "主張、理由、次の行動が読み取りやすいか",
        "一文が長すぎないか",
        "見出し、箇条書き、要約が適切か",
    ],
    "技術正確性": [
        "仕様、コード、手順、前提条件が矛盾していないか",
        "再現手順や検証条件が不足していないか",
        "例外、制約、既知のリスクが明記されているか",
    ],
    "誇大表現": [
        "必ず、絶対、完全、誰でも、最高などの強すぎる表現がないか",
        "効果や成果を保証する表現になっていないか",
        "比較優位の根拠が不足していないか",
    ],
}


@dataclass
class ReviewAssignment:
    primary_ai: str
    support_ai: str
    scores: dict[str, int]
    neurostate: dict[str, int]
    decision_hint: str


def clamp(value: int) -> int:
    return max(0, min(100, value))


def score_reviewers(target: str, categories: list[str], tolerance: str) -> dict[str, int]:
    scores = {"Claude": 0, "ChatGPT": 0, "Codex": 0, "Gemini": 0}
    for category in categories:
        for ai, points in SCORE_RULES.get(category, {}).items():
            scores[ai] += points
    for ai, points in TARGET_BONUS.get(target, {}).items():
        scores[ai] += points
    if tolerance == "低":
        scores["Claude"] += 3
        scores["Codex"] += 1
    elif tolerance == "中":
        scores["Claude"] += 1
        scores["ChatGPT"] += 1
    return scores


def recommend_neurostate(primary_ai: str, categories: list[str], tolerance: str) -> dict[str, int]:
    state = dict(BASE_NEUROSTATE[primary_ai])
    if "セキュリティ" in categories or "技術正確性" in categories:
        state["A"] += 10
        state["G"] += 10
    if "炎上リスク" in categories or "法務・倫理" in categories or "誤情報・根拠" in categories:
        state["G"] += 10
        state["D"] -= 10
    if "読者配慮" in categories:
        state["O"] += 10
    if "読みやすさ" in categories:
        state["S"] += 5
    if tolerance == "低":
        state["G"] += 10
        state["D"] -= 10
    elif tolerance == "高":
        state["D"] += 5
    return {key: clamp(value) for key, value in state.items()}


def decision_hint(categories: list[str], tolerance: str, final_decision_maker: str) -> str:
    high_risk = {"法務・倫理", "セキュリティ", "誤情報・根拠"}
    if final_decision_maker == "専門家" or high_risk.intersection(categories):
        return "専門家確認"
    if tolerance == "低" or "炎上リスク" in categories:
        return "要修正"
    return "条件付き公開OK"


def build_checklist(categories: list[str]) -> str:
    lines: list[str] = []
    for category in categories:
        lines.append(f"### {category}")
        for item in CHECKLISTS.get(category, []):
            lines.append(f"- {item}")
    return "\n".join(lines)


def assign_review(
    content: str,
    target: str,
    categories: list[str],
    tolerance: str,
    audience: str,
    final_decision_maker: str,
) -> tuple[str, str, str, str]:
    if not categories:
        categories = ["読者配慮", "読みやすさ"]

    scores = score_reviewers(target, categories, tolerance)
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    primary_ai = ranked[0][0]
    support_ai = ranked[1][0]
    neurostate = recommend_neurostate(primary_ai, categories, tolerance)
    hint = decision_hint(categories, tolerance, final_decision_maker)
    assignment = ReviewAssignment(primary_ai, support_ai, scores, neurostate, hint)

    summary = build_summary(assignment, target, categories, tolerance, audience, final_decision_maker)
    checklist = build_checklist(categories)
    state = build_neurostate_markdown(neurostate)
    prompt = build_review_prompt(assignment, content, target, categories, tolerance, audience, final_decision_maker, checklist)
    return summary, checklist, state, prompt


def build_summary(
    assignment: ReviewAssignment,
    target: str,
    categories: list[str],
    tolerance: str,
    audience: str,
    final_decision_maker: str,
) -> str:
    score_lines = "\n".join(f"- {ai}: {score}" for ai, score in assignment.scores.items())
    return f"""## 推奨レビュー配属

**主担当AI:** {assignment.primary_ai}  
**補助レビューAI:** {assignment.support_ai}  
**判定補助:** {assignment.decision_hint}

### 理由

- 公開先・用途: {target}
- レビューカテゴリ: {", ".join(categories)}
- リスク許容度: {tolerance}
- 対象読者: {audience or "未設定"}
- 最終判断者: {final_decision_maker}

### スコア

{score_lines}

### 注意

AIの判定は補助です。AIは間違うことがあり、不完全な判断をする可能性があります。公開、修正、取り下げ、専門家確認などの最終判断は必ず人間が行ってください。
"""


def build_neurostate_markdown(neurostate: dict[str, int]) -> str:
    return f"""## 推奨NeuroState

- Dopamine: {neurostate["D"]}
- Serotonin: {neurostate["S"]}
- Acetylcholine: {neurostate["A"]}
- Oxytocin: {neurostate["O"]}
- GABA: {neurostate["G"]}
- Endorphin: {neurostate["E"]}

NeuroState値はプロンプト設計用の抽象パラメータであり、生物学的測定値ではありません。
"""


def build_review_prompt(
    assignment: ReviewAssignment,
    content: str,
    target: str,
    categories: list[str],
    tolerance: str,
    audience: str,
    final_decision_maker: str,
    checklist: str,
) -> str:
    state = assignment.neurostate
    return f"""あなたはリスクレビュー担当AIです。

# 担当

主担当AI：
{assignment.primary_ai}

補助レビューAI：
{assignment.support_ai}

# レビュー条件

公開先・用途：
{target}

レビューカテゴリ：
{", ".join(categories)}

リスク許容度：
{tolerance}

対象読者：
{audience or "[対象読者を書く]"}

最終判断者：
{final_decision_maker}

# NeuroState方針

- Dopamine: {state["D"]}
  - 勢い、期待感、行動喚起
- Serotonin: {state["S"]}
  - 安定感、安心感、整った印象
- Acetylcholine: {state["A"]}
  - 集中、論理密度、精密さ
- Oxytocin: {state["O"]}
  - 共感、親しみ、読者への寄り添い
- GABA: {state["G"]}
  - 落ち着き、安全性、過剰表現の抑制
- Endorphin: {state["E"]}
  - 余韻、心地よさ、読後感

# レビュー対象

{content or "[ここにレビュー対象テキストを貼る]"}

# チェック観点

{checklist}

# タスク

上記のレビュー対象を、指定カテゴリに沿って査読してください。

条件：
- あなたの判定は最終判断ではなく、人間の確認を助けるための補助である
- AIは間違うことがあるため、公開可否の最終判断は人間が行う前提で書く
- 問題がない箇所と問題がある箇所を分ける
- 断定しすぎ、誇大表現、誤解されやすい表現を指摘する
- 不明点は推測せず、不明点として明記する
- 必要に応じて専門家確認が必要な箇所を明記する
- 修正案は元の意図をできるだけ保って提案する
- NeuroStateという語そのものは最終出力本文に出さない

出力：
1. 総合判定（公開OK / 要修正 / 専門家確認）
2. 問題なしの箇所
3. 注意すべき箇所
4. 修正案
5. 人間または専門家が確認すべき点
6. 補助レビューAIに渡す短い依頼文
"""


def build_app() -> gr.Blocks:
    with gr.Blocks(title="AI Review Matrix") as demo:
        gr.Markdown(
            """
# AI Review Matrix

炎上、法務、誤情報、セキュリティ、読者配慮などの査読役割分担を設計するローカルプロンプト生成ツールです。

このアプリは外部AI APIに接続しません。入力内容をLLMや外部サービスへ送信せず、ローカルでルールベースの提案とプロンプト文字列を生成します。
"""
        )

        with gr.Row():
            with gr.Column():
                content = gr.Textbox(label="レビュー対象テキスト", lines=10, placeholder="ここに査読したい文章や仕様を貼る")
                target = gr.Dropdown(PUBLICATION_TARGETS, value="Note", label="公開先・用途")
                audience = gr.Textbox(label="対象読者", placeholder="例：一般読者、既存ユーザー、開発者")
            with gr.Column():
                categories = gr.CheckboxGroup(
                    REVIEW_CATEGORIES,
                    value=["炎上リスク", "読者配慮", "誇大表現"],
                    label="レビューカテゴリ",
                )
                tolerance = gr.Radio(RISK_TOLERANCES, value="中", label="リスク許容度")
                final_decision_maker = gr.Radio(FINAL_DECISION_MAKERS, value="自分", label="最終判断者")

        generate = gr.Button("Generate", variant="primary")

        summary = gr.Markdown(label="推奨レビュー配属")
        checklist = gr.Markdown(label="チェックリスト")
        neurostate = gr.Markdown(label="推奨NeuroState")
        prompt = gr.Textbox(label="生成プロンプト", lines=28, buttons=["copy"])

        gr.Markdown(
            """
---
This tool is based on an external-observation hypothesis.
It does not claim to reveal the internal architecture, consciousness, or emotion of any AI model.
NeuroState values are prompt-design parameters, not biological measurements.

本ツールは外部観測ベースの仮説に基づくものです。
各AIモデルの内部構造・意識・感情を主張するものではありません。
NeuroState値はプロンプト設計用パラメータであり、生物学的測定値ではありません。

公開可否、法務、セキュリティ、医療、採用、会計などの重要判断は、必ず人間または専門家が確認してください。
AIの出力は間違うことがあります。生成された判定は最終判断ではなく、確認観点を整理するための補助として扱ってください。
"""
        )

        generate.click(
            assign_review,
            inputs=[content, target, categories, tolerance, audience, final_decision_maker],
            outputs=[summary, checklist, neurostate, prompt],
        )

    return demo


if __name__ == "__main__":
    build_app().launch()
