# 动作预览与检查记录

[两只猫一起看](cats.gif) · [一一逐帧图](yiyi/contact.png) · [小米逐帧图](xiaomi/contact.png)

| 动作 | 一一 | 小米 |
| --- | --- | --- |
| 待机 | [GIF](yiyi/idle.gif) | [GIF](xiaomi/idle.gif) |
| 向右跑 | [GIF](yiyi/running-right.gif) | [GIF](xiaomi/running-right.gif) |
| 向左跑 | [GIF](yiyi/running-left.gif) | [GIF](xiaomi/running-left.gif) |
| 抬爪 | [GIF](yiyi/waving.gif) | [GIF](xiaomi/waving.gif) |
| 跳跃 | [GIF](yiyi/jumping.gif) | [GIF](xiaomi/jumping.gif) |
| 待机 → 跳跃 → 待机 | [GIF](yiyi/idle-jump-idle.gif) | [GIF](xiaomi/idle-jump-idle.gif) |
| 沮丧 | [GIF](yiyi/failed.gif) | [GIF](xiaomi/failed.gif) |
| 等待 | [GIF](yiyi/waiting.gif) | [GIF](xiaomi/waiting.gif) |
| 工作 | [GIF](yiyi/running.gif) | [GIF](xiaomi/running.gif) |
| 审阅 | [GIF](yiyi/review.gif) | [GIF](xiaomi/review.gif) |
| 环视 | [GIF](yiyi/look.gif) | [GIF](xiaomi/look.gif) |
| 全部 | [GIF](yiyi/all.gif) | [GIF](xiaomi/all.gif) |

## 首版检查

两份无损 WebP 均为 1536 × 2288 像素。每份图集含 57 张动作帧、16 张方向帧、1 张静止帧和 14 个透明空格。逐格检查了透明边距，解码像素和打包输入一致。每只猫的方向帧都做了 14 组随机左右、上下盲测，三份独立判断按多数票合并，全部方向对比通过。

| 检查 | 一一 | 小米 |
| --- | ---: | ---: |
| 跳跃最高离地 | 43 px | 47 px |
| 落地与待机脚底的高度差 | 0 px | 0 px |
| 方向帧的脚底高度变化 | 0 px | 0 px |

扫描水平透明间隙时，两只猫的方向帧都触发了提醒。对照逐帧图确认，一一的间隙在双耳、四肢与尾巴之间，小米的间隙在上翘的尾尖与身体之间。保留了这些自然轮廓。

安装测试使用临时配置，覆盖两只一起装、单独安装、重复安装、备份更新和失败回滚。设置调用用模拟程序检查。离线预览页在 Chromium 的 320、375、750、1180 像素宽度下检查了九种动作、十六方向跟随、暂停和逐帧操作。桌面端实际播放节奏由客户端决定。
