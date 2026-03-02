# Amazon 商品抓取脚本

这是一个简单的 Python 脚本，用于抓取 `www.amazon.com` 搜索结果页中的商品信息（标题、ASIN、价格、评分、评论数、链接）。

## 功能

- 按关键字抓取 Amazon 搜索结果
- 支持多页抓取
- 导出 `JSON` 或 `CSV`

## 安装

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 使用

### 导出 JSON

```bash
python amazon_scraper.py --keyword "wireless mouse" --pages 2 --format json --output products.json
```

### 导出 CSV

```bash
python amazon_scraper.py --keyword "mechanical keyboard" --pages 3 --format csv --output products.csv
```

## 参数说明

- `--keyword`：搜索关键词（必填）
- `--pages`：抓取页数，默认 `1`
- `--format`：输出格式，可选 `json/csv`，默认 `json`
- `--output`：输出文件名
- `--delay`：每页之间延时秒数（默认 `1.5`）

## 注意事项

- Amazon 可能会启用反爬策略（例如验证码、封禁请求），抓取结果可能不稳定。
- 请遵守 Amazon 的使用条款与当地法律法规。
- 建议控制抓取频率，不要高并发请求。
