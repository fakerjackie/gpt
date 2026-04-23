import argparse
from pathlib import Path

from dotenv import load_dotenv

from src.seo_writer import WriterConfig, run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI SEO 文章撰写工具")
    parser.add_argument("--keyword", required=True, help="产品关键词")
    parser.add_argument("--audience", default="潜在购买用户", help="目标人群")
    parser.add_argument("--tone", default="专业、可信、易懂", help="写作语气")
    parser.add_argument("--length", type=int, default=1500, help="文章目标字数")
    parser.add_argument("--brand", default="", help="品牌名（可选）")
    parser.add_argument("--domain", default="", help="网站域名，用于自动生成站内链接（可选）")
    parser.add_argument("--count", type=int, default=1, help="生成篇数（>=1）")
    parser.add_argument("--output", default="article.md", help="输出文件路径；多篇时将自动编号")
    return parser.parse_args()


def _resolve_output_path(base_output: str, idx: int, total: int) -> Path:
    base = Path(base_output)
    if total <= 1:
        return base
    return base.with_name(f"{base.stem}_{idx}{base.suffix or '.md'}")


def main() -> None:
    load_dotenv()
    args = parse_args()
    if args.count < 1:
        raise ValueError("--count 必须 >= 1")

    config = WriterConfig.from_env()

    for i in range(1, args.count + 1):
        result = run_pipeline(
            keyword=args.keyword,
            audience=args.audience,
            tone=args.tone,
            length=args.length,
            config=config,
            brand_name=args.brand,
            domain=args.domain,
        )
        out = _resolve_output_path(args.output, i, args.count)
        out.write_text(result, encoding="utf-8")
        print(f"文章已生成({i}/{args.count}): {out}")


if __name__ == "__main__":
    main()
