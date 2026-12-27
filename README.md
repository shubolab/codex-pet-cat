# 一一、小米和幺零 · Codex 桌宠

一一额头上有一小撮棕橘色的毛，转身时能看见橘色环纹尾。小米戴着白围脖，忙起来会伸出两只白爪，轮流踩奶。幺零是只银虎斑，招手用左爪，歪头等你时换右爪。

![一一、小米和幺零抬爪、跳跃、追着指针转头和小跑的动画合辑](qa/cats.gif)

**Blender 建模仓库**　[一一 · blender_cat_YIYI](https://github.com/shubolab/blender_cat_YIYI) · [小米 · blender_cat_XIAOMI](https://github.com/shubolab/blender_cat_XIAOMI) · [幺零 · blender_cat_YAOLING](https://github.com/shubolab/blender_cat_YAOLING) · [桌宠使用的模型版本](BUILDING.md#从原模型重渲染)

一一的桌宠用本地 **v02i** 模型重新渲染了全部动作。看[招手](qa/yiyi/waving.gif)时的眼角和额斑，或看[环视](qa/yiyi/look.gif)时眉弓到鼻尖的侧面轮廓。这个版本的 Blender 母版尚未公开，安装和预览都可以直接使用仓库里的图集。

## 一句话安装

在安装了 Codex 桌面端的电脑上打开**本地聊天**，复制发送下面这句话。

```text
请按 https://github.com/shubolab/codex-pet-cat 的安装说明，在这台电脑上运行仓库自带的安装脚本，把一一、小米和幺零都装到本机 Codex 桌面端。逐只校验安装结果，成功后帮我打开设置。
```

在 **设置 → Pets（宠物）** 里点一下 **Refresh（刷新）**，选中一只猫，回到聊天输入 `/pet` 就能叫它出来。三只可以同时安装，随时切换。

- **只装一只**时，将「一一、小米和幺零都」换成「一一」「小米」或「幺零」。
- **更新旧版**时，可以加一句「如果同名版本不同，请先备份再更新」。相同版本会保留在原处。

[安装技能](.agents/skills/codex-pet-cat/SKILL.md) · [终端安装和校验](BUILDING.md#install) · [桌宠使用指南](https://learn.chatgpt.com/docs/pets#use-a-floating-pet)

## 看它们动起来

| 一一 | 小米 | 幺零 |
| :---: | :---: | :---: |
| ![一一抬爪打招呼](qa/yiyi/waving.gif) | ![小米蹲下起跳](qa/xiaomi/jumping.gif) | ![幺零歪头抬爪等回应](qa/yaoling/waiting.gif) |
| ![一一向左跑](qa/yiyi/running-left.gif) | ![小米轮流踩奶](qa/xiaomi/running.gif) | ![幺零向右跑](qa/yaoling/running-right.gif) |
| ![一一顺时针看向十六个方向](qa/yiyi/look.gif) | ![小米低头左右查看](qa/xiaomi/review.gif) | ![幺零抬起带虎斑纹的左前爪](qa/yaoling/waving.gif) |

[下载 ZIP](https://github.com/shubolab/codex-pet-cat/archive/refs/heads/main.zip) 并解压，双击 [preview.html](preview.html) 就能离线预览。选「看指针」，在画面上移动鼠标或滑动手指，三只猫会分别看向你指的位置。也可以暂停后用左右方向键逐帧看。

| 名字 | 动作合辑 | 全部姿势 | 分动作 GIF |
| --- | --- | --- | --- |
| 一一 · Yiyi | [GIF](qa/yiyi/all.gif) | [逐帧图](qa/yiyi/contact.png) | [查看](qa/yiyi) |
| 小米 · Xiaomi | [GIF](qa/xiaomi/all.gif) | [逐帧图](qa/xiaomi/contact.png) | [查看](qa/xiaomi) |
| 幺零 · Yaoling | [GIF](qa/yaoling/all.gif) | [逐帧图](qa/yaoling/contact.png) | [查看](qa/yaoling) |

每只猫由独立的 Blender 模型渲染，包含 9 种动作、16 个注视方向和 1 张正面静止帧。GIF 取自安装包的透明图集，背景和播放节奏只用于预览。实际动作由 Codex 触发。

[全部 GIF 和检查记录](qa/README.md) · [制作和验证方法](BUILDING.md) · [安装流程参考 QQ 企鹅桌宠](https://github.com/shubolab/qq-pet-codex)

## Install in English

Paste this into a local chat in the Codex desktop app.

```text
Follow the installation instructions at https://github.com/shubolab/codex-pet-cat and run the bundled installer on this computer to install all three cats, Yiyi, Xiaomi and Yaoling, in my local Codex desktop profile. Verify each installation and open Settings.
```

For one cat, ask for Yiyi, Xiaomi or Yaoling by name. Go to **Settings → Pets → Refresh**, choose 一一 (Yiyi), 小米 (Xiaomi) or 幺零 (Yaoling), then type `/pet` in chat.
