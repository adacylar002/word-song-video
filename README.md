# 单词唱成歌 · Word Song Video

想让学生一边唱 *jump、clap、spin*，一边跟着漫画做动作？把这节课的单词交给 AI 助手，用这个 Skill 编一首短歌、配上漫画和中英字幕，做成一支竖屏 MP4。已经有歌，也可以直接从录音开始。

**[下载 22 秒原声样片（MP4）](https://github.com/adacylar002/word-song-video/releases/latest/download/five-words.mp4)** · **[下载技能包（ZIP）](https://github.com/adacylar002/word-song-video/releases/latest/download/word-song-video.zip)**

[![漫画样片封面，点击打开完整 MP4 的仓库页面](demo/cover.jpg)](https://github.com/adacylar002/word-song-video/blob/main/demo/five-words.mp4)

## 安装

如果你的 AI 助手支持从 GitHub 安装 Agent Skills，把这句话复制到对话里：

```text
请帮我安装「单词唱成歌」这个 Skill，仓库地址是 https://github.com/adacylar002/word-song-video
```

**手动安装**也可以。[下载技能包](https://github.com/adacylar002/word-song-video/releases/latest/download/word-song-video.zip)，助手支持上传技能包时，直接选择 ZIP。如果助手要求导入文件夹，就先解压，选择里面含有 `SKILL.md` 的整个 `word-song-video` 文件夹。

<details>
<summary>用终端安装</summary>

在项目目录运行下面的命令，按提示选择要安装到哪个助手。需要 Node.js 22.20 或更高版本及 npx。

```sh
npx skills add adacylar002/word-song-video
```

</details>

## 装好后，试着这样说

**我有一组词**

> 把 jump、clap、spin 做成小学生能跟唱的漫画短歌。一词一句，唱到哪个动作，漫画里就演哪个动作。先给我看歌词。

换成你想教的词就行。确认歌词和曲风后，可以上传自己的录音，也可以选择在线作曲。

**我已经有一首歌**

> 用我上传的这首歌做一支竖屏漫画 MV，按实际唱出的歌词配中英字幕。

先上传歌曲就能开始。有想用的插画，也可以一起上传。助手会和你核对歌词，再安排画面和字幕。做好后，你可以在工作区的作品目录找到 MP4。

## 导出视频需要什么？

助手需要能读取音频和插画、运行本地脚本并保存视频。本地合成需要 Python 3.10+、Pillow 10.1+、FFmpeg（含 libx264 和 AAC）、ffprobe 和中文字体。第一次使用时可以问助手：「请检查这台电脑能否导出带中文字幕的 MP4。」[合成与字体说明](references/rendering.md)

使用自有录音可以跳过在线作曲。选择 Beatra 作曲时，需要连接自己的账号，生成前会确认歌词、曲风和预计积分。需要外部转写或补图时，也会先确认材料和费用。[Beatra 接入说明](references/beatra.md)
