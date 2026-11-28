# 单词变漫画 MV · Word Song Video

给 AI 一组英语单词，做成能跟唱、带中英字幕的漫画 MV。也可以用你自己的歌曲。

## [⬇ 下载技能包（ZIP）](https://github.com/adacylar002/word-song-video/releases/latest/download/word-song-video.zip)

这是安装用的完整技能包，点上面的蓝色文字即可下载。

## 在 WorkBuddy 中开始

1. **下载**：点上方「下载技能包（ZIP）」。
2. **导入**：在电脑端 WorkBuddy 打开「专家·技能·连接器 → 技能」，点「添加技能 → 上传技能」，选择刚下载的 ZIP。
3. **说出需求**：新建对话，把下面这句话发给它；单词换成你自己的就行。

> 用「单词变漫画 MV」把 Looksmaxxing、Moneymaxxing、Sleepmaxxing、Tokenmaxxing、Cozymaxxing 做成英语跟唱漫画视频。歌词要简单，曲风要轻快俏皮。先给我歌词和推荐曲风，等我确认后再制作。

它会先和你确认歌词与曲风。音乐可以自己上传，也可以选择在线作曲。做好后，在工作区的作品目录找到 MP4。

[WorkBuddy 官方导入说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)

## 看看成品

[![漫画 MV 样片：Sleepmaxxing、Tokenmaxxing、Cozymaxxing，点击观看](demo/cover.jpg)](https://github.com/adacylar002/word-song-video/blob/main/demo/five-words.mp4)

[下载原声样片（MP4）](https://github.com/adacylar002/word-song-video/releases/latest/download/five-words.mp4)

<details>
<summary>我已经有一首歌，怎么做？</summary>

先上传歌曲，再说：

> 用我上传的这首歌做一支竖屏漫画 MV，按实际唱出的歌词配中英字幕。

有想用的插画，也可以一起上传。助手会和你核对歌词，再安排画面和字幕。

</details>

<details>
<summary>其他 AI 助手的安装方式</summary>

如果助手支持从 GitHub 安装 Agent Skills，可以把这句话发给它：

```text
请帮我安装「单词变漫画 MV」这个 Skill，仓库地址是 https://github.com/adacylar002/word-song-video
```

也可以使用上方技能包。助手支持上传 ZIP 时，直接选择下载的文件；如果要求导入文件夹，先解压，选择里面含有 `SKILL.md` 的整个 `word-song-video` 文件夹。

熟悉终端的用户可在项目目录运行以下命令，按提示选择要安装到哪个助手。需要 Node.js 22.20 或更高版本及 npx。

```sh
npx skills add adacylar002/word-song-video
```

</details>

<details>
<summary>导出环境与在线作曲说明</summary>

助手需要能读取音频和插画、运行本地脚本并保存视频。本地合成需要 Python 3.10+、Pillow 10.1+、FFmpeg（含 libx264 和 AAC）、ffprobe 和中文字体。第一次使用时可以问助手：「请检查这台电脑能否导出带中文字幕的 MP4。」[合成与字体说明](references/rendering.md)

使用自有录音可以跳过在线作曲。选择 Beatra 作曲时，需要连接自己的账号，生成前会确认歌词、曲风和预计积分。需要外部转写或补图时，也会先确认材料和费用。[Beatra 接入说明](references/beatra.md)

</details>
