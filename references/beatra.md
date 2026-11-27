# 使用 Beatra 获取歌曲

1. 检查当前环境能否调用 Beatra。尚未安装时引导接入官方 Skill 或 MCP，按官方流程让用户亲自登录并允许连接，授权后在同一作品继续。[安装与授权指南](https://docs.beatra.ai/zh/docs/install-skill)
2. 通过 `beatra.models.list` 查看当前支持自填歌词和人声的作曲模型（text_to_music）。告诉用户将发送哪些英文歌词和风格、使用哪个模型、预计消耗多少积分，等用户确认。
3. 以 `lyrics` 传定稿英文、`prompt` 传曲风。用同一 `client_request_id` 提交一次 `beatra.music.generate`，在作品目录记录返回的 `task_id`。中断后用 `beatra.tasks.get` 查询原任务；下载失败时重取原产物。[工具说明](https://docs.beatra.ai/en/docs/mcp-tools)
4. 将音频保存到作品目录，保留服务返回的同步歌词（如有），回到核歌步骤。连接受阻、用户取消授权或余额不足时说明具体原因，让用户选继续接入或改为上传。
