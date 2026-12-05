# 词阶 · Word Ladder

人教版小学 / 初中 / 高中全 24 册、共 **5680** 词的英语词汇学习工具。同一套词库与页面逻辑，产出两种交付物：

| 交付物 | 目录 | 说明 |
| --- | --- | --- |
| 网页版 | [`web/`](web/) | 单文件 HTML，可部署到任意静态托管；线上地址 <https://word-ladder-8mf.pages.dev> |
| 安卓 App | [`android/`](android/) | 原生壳 + 同款页面，包名 `com.wordladder.app`，当前 1.9.1（versionCode 9） |

两个版本共用一份页面模板与词库，但**各自独立管理**：网页版的构建、音频、部署在 `web/`；安卓的源码、资源、签名打包在 `android/`。

## 目录

```
.
├── web/                网页版（构建源 + 线上产物 + 11360 条发音音频）
│   ├── index.html      构建产物（单文件，含内联词库）
│   ├── privacy.html    隐私政策与用户协议（线上同址 /privacy.html）
│   ├── src/            模板 app.html、词库 words_final.json、构建与音频合成脚本
│   └── audio/us|uk/    5680 词 × 英美双版发音（64 kbps 单声道，文件名即词条下标）
│
└── android/            安卓 App
    ├── src/MainActivity.java   WebView 壳：隐私弹窗、原生 TTS 桥、原生音频桥
    ├── AndroidManifest.xml     包名 / 版本号 / 权限
    ├── res/                    图标等资源
    ├── build.sh                无 Gradle 的命令行打包脚本
    └── dist/                   已签名的发版 APK
```

## 快速开始

网页版：

```bash
cd web/src && python3 build.py      # 产物写到 web/index.html
```

安卓 App：见 [`android/README.md`](android/README.md)。

## 数据与素材来源

- 词条、音标、释义、例句：人教版 24 册教材词表整理，按册去重后 5680 词
- 发音音频：Kokoro-82M（Apache-2.0）离线合成，24 kHz 单声道 64 kbps mp3，共 11360 条
- 页面：原生 JavaScript，无框架、无外部 CDN 依赖
