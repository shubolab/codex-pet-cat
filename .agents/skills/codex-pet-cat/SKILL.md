---
name: codex-pet-cat
description: 在本机 Codex 桌面端安装或验证一一、小米和幺零的 v2 桌宠包。支持单只安装、同时安装和备份更新。
---

# 安装一一、小米和幺零

在运行 Codex 桌面端的电脑上执行。若用户只提供了仓库链接，先在临时目录浅克隆 `https://github.com/shubolab/codex-pet-cat.git`。进入仓库的 `.agents/skills/codex-pet-cat`，使用本机 Python 3.9 或更新版本，无需安装依赖。

只有用户要求安装时才运行安装器。只想看效果时，展示仓库 README 中的 GIF。只做文件校验时，运行 `python3 -B scripts/verify_package.py --all`，确认 `ok` 为 `true`。

## 一次安装

```sh
python3 -B scripts/install.py all --open-settings
```

三只都装用 `all`。单独安装时，一一用 `yiyi`，小米用 `xiaomi`，幺零用 `yaoling`。Windows 可用 `py -3` 替换 `python3`。

- 沿用桌面端的 `CODEX_HOME`，默认是 `~/.codex`。安装器先在临时目录试装，再将所选包写入本机配置下的 `pets` 目录并复验。一一的目录名为 `codex-cat-yiyi`，小米为 `codex-cat-xiaomi`，幺零为 `codex-cat-yaoling`。
- 已有相同版本会原位保留。遇到同名不同内容时，整批停止。仅在用户同意备份更新后追加 `--backup` 重试，保留并告知用户输出的 `backup_pet` 路径。
- 退出码为 0 且每只猫都输出了本机的 `installed_pet` 路径才算文件安装成功。向用户报告这些路径，给出[打开设置](codex://settings)链接，提示进入 **Pets（宠物）→ Refresh（刷新）**，选一只猫，再在聊天中输入 `/pet`。打开设置的请求无法证明界面已经显示宠物。
- 如需复查某只猫，用 `python3 -B scripts/verify_package.py 目录路径`，将目录路径替换为对应的 `installed_pet` 值。完成后只清理本次临时克隆。
