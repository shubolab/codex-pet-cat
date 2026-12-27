# 一一和小米 · Codex 桌宠

一一额头上有一小道橘斑，转身时能看见橘色环纹尾。小米戴着白围脖，忙起来会伸出两只白爪，轮流踩奶。

![一一和小米抬爪、跳跃、追着指针转头和小跑的动画合辑](qa/cats.gif)

**Blender 建模仓库**　[一一 · blender_cat_YIYI](https://github.com/shubolab/blender_cat_YIYI) · [小米 · blender_cat_XIAOMI](https://github.com/shubolab/blender_cat_XIAOMI) · [桌宠使用的模型版本](BUILDING.md#从原模型重渲染)

## 一句话安装

在安装了 Codex 桌面端的电脑上打开**本地聊天**，复制发送下面这句话。

```text
请按 https://github.com/shubolab/codex-pet-cat 的安装说明，在这台电脑上运行仓库自带的安装脚本，把一一和小米都装到本机 Codex 桌面端。逐只校验安装结果，成功后帮我打开设置。
```

在 **设置 → Pets（宠物）** 里点一下 **Refresh（刷新）**，选中一只猫，回到聊天输入 `/pet` 就能叫它出来。两只可以同时安装，随时切换。

- **只装一只**时，将「一一和小米都」换成「一一」或「小米」。
- **更新旧版**时，可以加一句「如果同名版本不同，请先备份再更新」。相同版本会保留在原处。

[安装技能](.agents/skills/codex-pet-cat/SKILL.md) · [终端安装和校验](BUILDING.md#install) · [桌宠使用指南](https://learn.chatgpt.com/docs/pets#use-a-floating-pet)

## 看它们动起来

| 一一 · 抬爪 | 小米 · 蹲跳 | 一一 · 等你回应 | 小米 · 踩奶 |
| :---: | :---: | :---: | :---: |
| ![一一抬爪打招呼](qa/yiyi/waving.gif) | ![小米蹲下起跳](qa/xiaomi/jumping.gif) | ![一一歪头等回应](qa/yiyi/waiting.gif) | ![小米轮流踩奶](qa/xiaomi/running.gif) |
| **小米 · 向右跑** | **一一 · 向左跑** | **小米 · 审阅** | **一一 · 环视四周** |
| ![小米向右跑](qa/xiaomi/running-right.gif) | ![一一向左跑](qa/yiyi/running-left.gif) | ![小米低头左右查看](qa/xiaomi/review.gif) | ![一一顺时针看向十六个方向](qa/yiyi/look.gif) |

[下载 ZIP](https://github.com/shubolab/codex-pet-cat/archive/refs/heads/main.zip) 并解压，双击 [preview.html](preview.html) 就能离线预览。选「看指针」，在画面上移动鼠标或滑动手指，两只猫会分别看向你指的位置。也可以暂停后用左右方向键逐帧看。

| 名字 | 动作合辑 | 全部姿势 | 分动作 GIF |
| --- | --- | --- | --- |
| 一一 · Yiyi | [GIF](qa/yiyi/all.gif) | [逐帧图](qa/yiyi/contact.png) | [查看](qa/yiyi) |
| 小米 · Xiaomi | [GIF](qa/xiaomi/all.gif) | [逐帧图](qa/xiaomi/contact.png) | [查看](qa/xiaomi) |

每只猫由独立的 Blender 模型渲染，包含 9 种动作、16 个注视方向和 1 张正面静止帧。GIF 取自安装包的透明图集，背景和播放节奏只用于预览。实际动作由 Codex 触发。

[全部 GIF 和检查记录](qa/README.md) · [制作和验证方法](BUILDING.md) · [安装流程参考 QQ 企鹅桌宠](https://github.com/shubolab/qq-pet-codex)

## Install in English

Paste this into a local chat in the Codex desktop app.

```text
Follow the installation instructions at https://github.com/shubolab/codex-pet-cat and run the bundled installer on this computer to install both cats, Yiyi and Xiaomi, in my local Codex desktop profile. Verify each installation and open Settings.
```

For one cat, ask for Yiyi or Xiaomi by name. Go to **Settings → Pets → Refresh**, choose 一一 (Yiyi) or 小米 (Xiaomi), then type `/pet` in chat.
