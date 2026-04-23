import json
import os
import re
import urllib.request
from dataclasses import dataclass
from typing import Dict, List
from urllib.parse import quote


@dataclass
class WriterConfig:
    api_key: str
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"

    @classmethod
    def from_env(cls) -> "WriterConfig":
        api_key = os.getenv("LLM_API_KEY", "").strip()
        if not api_key:
            raise ValueError("缺少 LLM_API_KEY 环境变量")
        return cls(
            api_key=api_key,
            base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
        )


def _chat_completion(config: WriterConfig, messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
    url = f"{config.base_url}/chat/completions"
    payload = {
        "model": config.model,
        "messages": messages,
        "temperature": temperature,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {config.api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    return raw["choices"][0]["message"]["content"]


def expand_keywords(keyword: str, config: WriterConfig, max_items: int = 12) -> List[str]:
    system = "你是SEO关键词策略师，输出稳定、可执行的关键词簇。"
    user = f"""
围绕产品关键词“{keyword}”，输出不超过{max_items}个中文关键词（包含核心词、长尾词、场景词、同义词）。
仅输出JSON数组字符串，不要输出其他内容。例如：["词1","词2"]
""".strip()
    raw = _chat_completion(
        config,
        [{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=0.4,
    )

    try:
        data = json.loads(raw)
        if isinstance(data, list):
            cleaned = [str(x).strip() for x in data if str(x).strip()]
            return cleaned[:max_items] if cleaned else [keyword]
    except json.JSONDecodeError:
        pass

    fallback = [k.strip(" -•\t") for k in re.split(r"[\n,，]", raw) if k.strip()]
    return (fallback[:max_items] if fallback else [keyword])


def generate_internal_links(domain: str, keywords: List[str], limit: int = 6) -> List[Dict[str, str]]:
    domain = (domain or "").strip().rstrip("/")
    if not domain:
        return []

    if not domain.startswith(("http://", "https://")):
        domain = f"https://{domain}"

    links = []
    for kw in keywords[:limit]:
        slug = quote(kw.replace(" ", "-"))
        links.append({"anchor": kw, "url": f"{domain}/blog/{slug}"})
    return links


def build_draft_prompt(
    keyword: str,
    audience: str,
    tone: str,
    length: int,
    brand_name: str,
    expanded_keywords: List[str],
    internal_links: List[Dict[str, str]],
) -> List[Dict[str, str]]:
    system = (
        "你是一位资深SEO内容策略师和中文商业写作者。"
        "输出必须有真实写作感、具体细节、自然过渡，避免AI腔。"
    )
    keyword_layout = "\n".join([f"- {k}" for k in expanded_keywords]) if expanded_keywords else "- 无"
    links_layout = "\n".join([f"- [{x['anchor']}]({x['url']})" for x in internal_links]) if internal_links else "- 无"

    user = f"""
请围绕关键词“{keyword}”写一篇面向“{audience}”的中文SEO文章，目标长度约{length}字，语气为“{tone}”。
品牌名：{brand_name or '未指定'}。

关键词布局建议（需自然融入，避免堆砌）：
{keyword_layout}

可用站内链接（请在合适段落内自然插入2-4个）：
{links_layout}

必须满足：
1) 输出 Markdown。
2) 包含：
   - SEO Title（60字符内）
   - Meta Description（155字符内）
   - Slug
   - H1标题
   - 引言
   - 至少5个H2（必要处加H3）
   - FAQ（3-5问）
   - 结尾CTA
3) 明确覆盖搜索意图：是什么、为什么、怎么做、如何选型、常见误区。
4) 若给了品牌名，内容中要自然提及品牌价值，不要硬广。
5) 提供可执行建议，尽量给出步骤、对比、清单。
""".strip()
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def build_humanize_prompt(article_markdown: str) -> List[Dict[str, str]]:
    system = "你是专业编辑，请把文章改写得更像真人写作，保留SEO结构。"
    user = f"""
请改写以下文章，要求：
- 保留原有SEO结构（标题层级、FAQ、CTA）。
- 减少机械重复和模板化句式。
- 增加自然过渡、场景化表达、适度口语化。
- 不要捏造数据；如有不确定表述请使用保守措辞。
- 输出仍为Markdown。

原文：
{article_markdown}
""".strip()
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def detect_ai_signals(text: str) -> Dict[str, object]:
    repetitive_phrases = ["总的来说", "值得一提的是", "首先", "其次", "最后", "综上所述"]
    hits = sum(text.count(p) for p in repetitive_phrases)

    sentences = [s for s in re.split(r"[。！？!?]", text) if s.strip()]
    if not sentences:
        return {"score": 0, "risk": "low", "signals": ["空文本"]}

    avg_len = sum(len(s) for s in sentences) / len(sentences)
    tokens = re.findall(r"\w+", text)
    unique_ratio = len(set(tokens)) / max(len(tokens), 1)

    score = 0
    signals = []
    if hits >= 6:
        score += 30
        signals.append("固定过渡词重复较多")
    if avg_len < 18:
        score += 20
        signals.append("句子长度过于平均且偏短")
    if unique_ratio < 0.35:
        score += 25
        signals.append("词汇多样性偏低")

    risk = "high" if score >= 50 else "medium" if score >= 25 else "low"
    if not signals:
        signals.append("未发现明显模板化风险")

    return {"score": min(score, 100), "risk": risk, "signals": signals}


def build_report(article: str, detector_result: Dict[str, object], expanded_keywords: List[str]) -> str:
    signals_md = "\n".join([f"- {s}" for s in detector_result["signals"]])
    kws = "、".join(expanded_keywords) if expanded_keywords else "无"
    report = f"""
---

## 关键词布局
{kws}

## AI检测报告
- 风险等级：**{detector_result['risk']}**
- 风险分数：**{detector_result['score']} / 100**
- 触发信号：
{signals_md}
""".strip()
    return f"{article}\n\n{report}\n"


def run_pipeline(
    keyword: str,
    audience: str,
    tone: str,
    length: int,
    config: WriterConfig,
    brand_name: str = "",
    domain: str = "",
) -> str:
    expanded = expand_keywords(keyword, config)
    internal_links = generate_internal_links(domain, expanded)
    draft = _chat_completion(
        config,
        build_draft_prompt(keyword, audience, tone, length, brand_name, expanded, internal_links),
        temperature=0.8,
    )
    humanized = _chat_completion(config, build_humanize_prompt(draft), temperature=0.9)
    detection = detect_ai_signals(humanized)
    return build_report(humanized, detection, expanded)
