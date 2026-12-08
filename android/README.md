# 词阶 · 安卓 App

包名 `com.wordladder.app`，最低 Android 5.0（API 21），目标 API 34。原生 WebView 壳 + 网页版页面，不依赖 Gradle，用命令行工具链直接打包。

## 当前版本

| 版本 | versionCode | 说明 |
| --- | --- | --- |
| 2.0 | 10 | 美式音标改用 cmudict 重建（e→eɪ/o→oʊ 等系统性偏差修正）；无音标词也提供发音按钮；整句朗读改走系统语音，点了必有声 |
| 2.1 | 11 | 阶段二修复：旧内核不再静默残页（明示提示 + 可选继续）；原生拉流失败改由 WebView 播放兜底（并修回调跨线程调用）；退后台停止发声；allowBackup=false；移除未使用的 ACCESS_NETWORK_STATE；WebView 销毁释放 |
| 2.2 | 12 | 在线真人模式下整句改走系统语音（修复点"读句子"无反应）；句子音色跟随所选英美音；美音音标全量按 cmudict 重建并统一长音符（ɑː/ɔː/ɜːr）；英式列修复 ASCII 冒号、乱码字符、词尾丢失；内嵌 6KB IPA 子集字体，修复安卓缺字形导致的方框/看不出长音符 |
| 2.2.1 | 13 | 121 条专名（人名地名缩写）全部补齐英美音标，5680 词无缺音标；修正 15 处单词拼写错误（overnignt→overnight、Jaez Wilson→Jabez Wilson 等） |
| 2.2.2 | 14 | 全库终审：修复 əː/ɒː 误记 34 条、ASCII 次重音 87 条、双元音记法 144 条、双主重音 30 条、残缺变体 11 条；修正 nearby/Thanksgiving/widespread 等重音错位；拼写再校 Catherine II、Teresa Lopez |
| 1.9.1 | 9 | 隐私政策与用户协议改写为"音频在线加载"口径；弹窗与关于面板同步 |
| 1.9 | 8 | 页头小图标改为矢量文字标志（修复图标文件缺失导致的破图） |
| 1.8 | 7 | 发音音频改为按需在线加载，安装包 122MB → 0.95MB |
| 1.7 | 6 | 内置音频升到 64 kbps（离线全量 119MB） |
| 1.6 | 5 | 补联网权限（在线真人此前实际从未生效）；原生音频播放，倍速档 0.55/0.75/1.0 |
| 1.5 | 4 | 提示文案修正、系统语音走原生 TTS |
| 1.4 | 3 | 新增反馈渠道（关于与反馈面板 + 页脚入口） |
| 1.3 | 2 | 首次启动隐私政策弹窗（华为首轮驳回的整改项） |
| 1.2 | 1 | 更换应用图标（阶梯版），换签名密钥 |

发版 APK 在 `dist/`，文件名 `词阶-<版本>.apk`。

## 关键实现

- **隐私弹窗**：自绘 `Dialog`，首次启动强制确认，结果存 `SharedPreferences`（`wl/privacy_agreed`），不同意直接退出
- **原生 TTS 桥**：`NativeTTS.speak(text, accent, rate)` / `stop()` / `available()`，Android WebView 不实现 Web Speech API，整句例句靠它朗读
- **原生音频桥**：`NativeAudio.playUrl(url, speed, seq)` / `playAsset(path, speed, seq)` / `stop()`，用 `MediaPlayer` + `PlaybackParams` 做变速不变调；失败时回调网页 `__wlAudioFail(seq)` 触发降级
- **音频来源**：不内置音频，页面加载 `https://word-ladder-8mf.pages.dev/audio/{us|uk}/<词条下标>.mp3`，播放过的由 WebView 缓存

## 打包

```bash
export JAVA_HOME=/path/to/jdk17
export BT=/path/to/build-tools
export AJAR=/path/to/platform-34/android.jar
export KS_PASS=你的签名口令
export KS=out/release.jks          # 签名文件不入库
./build.sh
```

脚本会从 `../web/` 取 `index.html` 与图标放进 `assets/`，`assets/` 与 `out/` 均不纳入版本库。

## 上架信息（华为 AGC）

- APPID 120103987，应用名「词阶」，分类 应用/教育，主标签「学习」
- 官网 <https://word-ladder-8mf.pages.dev>，隐私政策 <https://word-ladder-8mf.pages.dev/privacy.html>
- 客服邮箱 304507849@qq.com
