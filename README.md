# 单词唱成歌 · Word Song Video

给它几个想教的英语单词，把它们编成能跟唱的小歌，再配上漫画和中英字幕。你也可以带上自己录好的歌，直接从配画面开始。成片是可以在手机上播放的竖屏 MP4。

**[下载技能包（ZIP）](https://github.com/adacylar002/word-song-video/releases/latest/download/word-song-video.zip)** · **[下载 22 秒原声样片（MP4）](https://github.com/adacylar002/word-song-video/releases/latest/download/five-words.mp4)**

[![样片中的漫画角色正在刷腮红，字幕唱到 Glow up, feel fine!](demo/cover.jpg)](https://github.com/adacylar002/word-song-video/releases/latest/download/five-words.mp4)

这首样片唱了五个以 *-maxxing* 结尾的词。听到第 5 秒，留意 **Sleepmaxxing** 那一句：先唱 “Eight hours”，画面上写着「睡足八小时」；接着一句 “No phone!” 落下来，字幕也切成「手机？扣下！」。你可以用同样的方法，把下一课的单词放进动作和唱词里。

## 装好后，试着这样说

**手上有一组词，要给学生做跟唱练习**

> 把 jump、clap、spin 写成小学生能跟唱的英语歌。一词一句，唱到哪个动作，漫画里就演哪个动作。先给我看双语歌词。

你先选歌词和曲风，再决定用自己的录音，还是接入 Beatra 作曲。想让学生看清每个词，也可以说「这次做成词卡」。

**手上已经有歌，想配成一支漫画 MV**

> 用我上传的这首歌和这几张图做竖屏漫画。按实际唱出的词配中英字幕，最后一拍留给角色一个反应。

把音频和已有插画一起拖进对话。确认唱词后，助手会按录音安排镜头和字幕。素材与成片保存在工作区的独立作品目录。

## 怎么安装

这是一个以 `SKILL.md` 为入口的 Agent Skill。**WorkBuddy** 用户可以在「技能 → 添加技能 → 上传技能」中选择下载的 ZIP。

**使用其他支持本地 Agent Skills 的助手**，请先解压，按该助手的安装方式导入含 `SKILL.md` 的整个 `word-song-video` 文件夹。完整导出需要助手能读取素材、运行本地脚本并写入视频。已在本地验证音频检查和漫画导出，其他客户端的安装兼容性仍待实测。

## 运行条件与费用

- **本地导出**需要 Python 3.10+、Pillow 10.1+、FFmpeg（含 libx264、AAC）、ffprobe 和中文字体。首次使用可以先问助手「请检查这台电脑能否导出带中文字幕的 MP4，并告诉我缺什么」。[合成与字体说明](references/rendering.md)
- **使用已有歌曲**可以跳过在线作曲。选择 Beatra 时需要连接自己的账号，生成前会确认歌词、曲风和预计积分。需要外部转写或补图时，也会先确认发送的材料和费用。[Beatra 接入说明](references/beatra.md)
