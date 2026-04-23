# AI SEO 文章撰写工具（MVP）

一个可扩展的 Python 工具：根据产品关键词自动生成符合 Google SEO 的中文文章，并支持“关键词拓充布局”、“人类化改写”、“AI 痕迹检测”和“站内链接自动注入”。

现在同时提供：
- **CLI 模式**（本地命令行生成 Markdown）
- **API 模式**（可一键部署，HTTP 调用）
- **EXE 模式**（可打包为单文件执行程序）

## 功能

- 输入产品关键词，自动生成 SEO 文章（标题、Meta 描述、H1/H2/H3、正文、FAQ、CTA）。
- 自动关键词拓充（核心词 + 长尾词 + 场景词 + 同义词）并用于文章布局。
- 支持品牌名输入，内容会自然融入品牌信息（避免生硬广告化）。
- 输入网站域名后，一键生成站内链接并在正文中自然插入。
- 支持生成单篇或多篇文章。
- 二次“人类化改写”（降低模板化表达，增加口语化与自然过渡）。
- 内置 AI 痕迹启发式检测（可替换为第三方检测 API）。

## 一键部署（Docker）

前置：本机已安装 Docker + Docker Compose。

```bash
cp .env.example .env
# 编辑 .env，填写 LLM_API_KEY
./deploy.sh
```

启动后：
- 健康检查：`GET http://localhost:8000/health`
- 生成接口：`POST http://localhost:8000/generate`

示例请求：

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "智能空气炸锅",
    "audience": "家庭用户",
    "tone": "专业但亲切",
    "length": 1600,
    "brand": "CookPro",
    "domain": "www.example.com",
    "count": 2
  }'
```

## 封装 EXE（PyInstaller）

> 注意：Windows 的 `.exe` 需要在 Windows 环境构建。

### Windows

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build_exe.ps1
```

产物：`dist/ai_seo_writer.exe`

### Linux/macOS

```bash
./scripts/build_exe.sh
```

产物：`dist/ai_seo_writer`（平台可执行文件）

### EXE 使用示例

```bash
./dist/ai_seo_writer \
  --keyword "智能空气炸锅" \
  --audience "家庭用户" \
  --tone "专业但亲切" \
  --length 1600 \
  --brand "CookPro" \
  --domain "www.example.com" \
  --count 1 \
  --output out.md
```

## CLI 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

配置环境变量后运行：

```bash
python app.py \
  --keyword "智能空气炸锅" \
  --audience "家庭用户" \
  --tone "专业但亲切" \
  --length 1600 \
  --brand "CookPro" \
  --domain "www.example.com" \
  --count 3 \
  --output out.md
```

> 当 `--count 3` 时，将输出 `out_1.md`、`out_2.md`、`out_3.md`。

## 环境变量

| 变量名 | 说明 |
|---|---|
| `LLM_API_KEY` | 大模型 API Key |
| `LLM_BASE_URL` | OpenAI-compatible 接口地址（如 `https://api.openai.com/v1`） |
| `LLM_MODEL` | 生成模型名（默认 `gpt-4o-mini`） |

## 工作流

1. **关键词拓充**：基于输入关键词生成关键词簇（用于 SEO 布局）。
2. **SEO 草稿生成**：围绕关键词簇与品牌信息生产结构化文章。
3. **人类化改写**：按规则重写，增强“真人写作”风格。
4. **AI 痕迹检测**：输出分数与改进建议。

## 测试

```bash
python -m unittest discover -s tests -v
```
