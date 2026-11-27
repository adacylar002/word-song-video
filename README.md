# 单词唱成歌 · Word Song Video

把一组英语单词编成一首能跟唱的歌，再做成带英中字幕的竖屏漫画 MV。也可以带上已有的歌，让画面跟着实唱走。

[![点击播放五个单词的双语漫画样片](demo/cover.jpg)](https://github.com/adacylar002/word-song-video/releases/latest/download/five-words.mp4)

**[听 22 秒原声样片](https://github.com/adacylar002/word-song-video/releases/latest/download/five-words.mp4)** · **[下载 WorkBuddy 技能包](https://github.com/adacylar002/word-song-video/releases/latest/download/word-song-video.zip)**

样片把 looksmaxxing、moneymaxxing、sleepmaxxing、tokenmaxxing、cozymaxxing 唱成一段漫画。换成你想教的词，就能开始下一首。

## 在 WorkBuddy 中开始

1. 下载上面的技能包，在 WorkBuddy 的「技能 → 添加技能 → 上传技能」选择 ZIP。
2. 开一个对话，告诉它想教哪些词。例如「把 jump、clap、spin 写成一首小学生能跟唱的英语歌，一词一句，先给我看歌词。」
3. 确认歌词和曲风，再选择上传录音或接入 Beatra 作曲。有现成的歌，可以直接拖入并说「用这首歌做漫画视频，字幕按实唱配上中文。」
4. 提供已有插画，或按提示确认补图。完成后在工作区的作品目录打开 MP4。

## 运行条件与费用

本地合成需要 Python 3.10+、Pillow 10.1+、可从命令行运行的 FFmpeg 和 ffprobe（支持 libx264 和 AAC），以及中文字体。可以先请 WorkBuddy 检查这些依赖。双语字幕缺字时，可指定本地中文字体。

使用自有录音可以跳过在线作曲。选择 Beatra 需要连接自己的账号；提交前会列明要发送的歌词、曲风和预计积分。使用外部服务转写或补图时会先确认材料和费用。

[视频合成说明](references/rendering.md) · [Beatra 接入说明](references/beatra.md)
