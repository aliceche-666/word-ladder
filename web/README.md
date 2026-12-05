# 词阶 · 网页版

单文件 HTML，数据内联，双击即用。线上部署在 Cloudflare Pages：<https://word-ladder-8mf.pages.dev>

## 内容

| 路径 | 说明 |
| --- | --- |
| `index.html` | 构建产物，约 1.6MB，可直接部署（含整份词库） |
| `privacy.html` | 隐私政策与用户协议，线上同址 `/privacy.html`（华为审核用） |
| `audio/us/<i>.mp3`、`audio/uk/<i>.mp3` | 5680 词 × 英美双版发音，24kHz 单声道 64kbps，文件名是词条在 `words_final.json` 里的下标 |
| `icon-192.png`、`icon-512.png` | 站内图标（favicon / apple-touch-icon） |

## 构建源

`src/` 下：

- `app.html` —— 页面模板（样式、逻辑、`__DATA__` 占位符都在这里）
- `words_final.json` —— 词库，5680 词的音标、词性释义、例句、搭配、册索引
- `build.py` —— 把词库注入模板，输出到 `../index.html`
- `extract.py` —— 从教材词库 zip 抽取并去重
- `gen_audio.py` / `gen128.py` —— Kokoro-82M 批量合成发音（可断点续跑；`gen128.py` 为 64kbps 版本）

```bash
cd src && python3 build.py
```

## 部署

```bash
npx wrangler pages deploy . --project-name word-ladder --branch main
```

`audio/` 有 11360 个小文件，全量上传约 30 秒，后续只传变更。

## 发音源

三档，逐级回退：

1. **内置标准音**（默认）：`audio/{us|uk}/<i>.mp3`；在安卓 App 内该路径会改写成线上绝对地址，按需加载
2. **在线真人**：有道词典公开发音接口，单词级有效，长句会失败并回退
3. **系统语音**：浏览器语音合成；安卓 WebView 无此能力，由原生桥接接管

倍速 0.5× / 0.85× / 1×；安卓端因使用原生播放器，档位为 0.55 / 0.75 / 1.0，听感差异更明显。
