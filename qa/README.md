# 动作预览与检查记录

[三只猫一起看](cats.gif) · [一一逐帧图](yiyi/contact.png) · [小米逐帧图](xiaomi/contact.png) · [幺零逐帧图](yaoling/contact.png)

| 动作 | 一一 | 小米 | 幺零 |
| --- | --- | --- | --- |
| 待机 | [GIF](yiyi/idle.gif) | [GIF](xiaomi/idle.gif) | [GIF](yaoling/idle.gif) |
| 向右跑 | [GIF](yiyi/running-right.gif) | [GIF](xiaomi/running-right.gif) | [GIF](yaoling/running-right.gif) |
| 向左跑 | [GIF](yiyi/running-left.gif) | [GIF](xiaomi/running-left.gif) | [GIF](yaoling/running-left.gif) |
| 抬爪 | [GIF](yiyi/waving.gif) | [GIF](xiaomi/waving.gif) | [GIF](yaoling/waving.gif) |
| 跳跃 | [GIF](yiyi/jumping.gif) | [GIF](xiaomi/jumping.gif) | [GIF](yaoling/jumping.gif) |
| 待机 → 跳跃 → 待机 | [GIF](yiyi/idle-jump-idle.gif) | [GIF](xiaomi/idle-jump-idle.gif) | [GIF](yaoling/idle-jump-idle.gif) |
| 沮丧 | [GIF](yiyi/failed.gif) | [GIF](xiaomi/failed.gif) | [GIF](yaoling/failed.gif) |
| 等待 | [GIF](yiyi/waiting.gif) | [GIF](xiaomi/waiting.gif) | [GIF](yaoling/waiting.gif) |
| 工作 | [GIF](yiyi/running.gif) | [GIF](xiaomi/running.gif) | [GIF](yaoling/running.gif) |
| 审阅 | [GIF](yiyi/review.gif) | [GIF](xiaomi/review.gif) | [GIF](yaoling/review.gif) |
| 环视 | [GIF](yiyi/look.gif) | [GIF](xiaomi/look.gif) | [GIF](yaoling/look.gif) |
| 全部 | [GIF](yiyi/all.gif) | [GIF](xiaomi/all.gif) | [GIF](yaoling/all.gif) |

## 图集检查

三份无损 WebP 均为 1536 × 2288 像素。每份图集含 57 张动作帧、16 张方向帧、1 张静止帧和 14 个透明空格。逐格检查了透明边距，解码像素和打包输入一致。

| 检查 | 一一 | 小米 | 幺零 |
| --- | ---: | ---: | ---: |
| 跳跃最高离地 | 44 px | 47 px | 42 px |
| 落地与待机脚底的高度差 | 0 px | 0 px | 0 px |
| 方向帧的脚底高度变化 | 0 px | 0 px | 0 px |

一一使用 [v02i 母版](../BUILDING.md#从原模型重渲染) 重新渲染了全部 73 帧。新图集每格的透明边距至少为 5 像素，跳跃五帧的离地高度依次为 0、26、44、14 和 0 像素。逐帧核对了安装包与单猫预览、三猫合辑中的动作。

一一的 39 根骨骼已做姿态检查。左右小跑使用两个不同的机位。环视时，头部相对于待机姿势的朝向投影依次落在对应的 16 个方向内，四个脚掌的骨骼端点保持不动。

幺零招手时抬左前爪，等待时换右前爪。跳跃五帧的离地高度依次为 0、25、42、13 和 0 像素。用公开版母版核对了幺零全部 73 帧的骨骼端点和相机矩阵，均与制作图集时的记录一致。16 个注视方向的脚掌位置保持不变。左右小跑从两侧分别渲染，保留左右腿的花纹差异。

首版的一一和小米各做过 14 组随机左右、上下盲测，三份独立判断按多数票合并，全部方向对比通过。扫描水平透明间隙时，两只猫的方向帧都触发了提醒。对照逐帧图确认，一一的间隙在双耳、四肢与尾巴之间，小米的间隙在上翘的尾尖与身体之间。保留了这些自然轮廓。

## 安装与预览检查

安装测试使用临时配置，覆盖三只一起装、单独安装、已有一一和小米时补装幺零、重复安装、备份更新和失败回滚。另从旧版三猫安装包单独升级了一一，检查了旧版备份、小米和幺零的文件均保持原样。设置调用用模拟程序检查。

更新一一后，在 WebKit 的 320、390、750 和 1180 像素宽度下检查了离线预览页的九种动作、十六方向跟随、逐帧操作和日夜切换。指针事件使用模拟输入。桌面端实际播放节奏由客户端决定。
