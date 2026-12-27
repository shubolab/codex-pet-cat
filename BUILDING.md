# 安装与制作

<a id="install"></a>

## 从终端安装

安装只用 Git 和 Python 3.9 以上版本的标准库。macOS 可将整段命令贴进终端。

```sh
python3 - <<'PYTHON'
from pathlib import Path
from subprocess import run
from sys import executable
from tempfile import TemporaryDirectory

with TemporaryDirectory() as checkout:
    run(["git", "clone", "--depth", "1", "https://github.com/shubolab/codex-pet-cat.git", checkout], check=True)
    script = Path(checkout) / ".agents/skills/codex-pet-cat/scripts/install.py"
    run([executable, "-B", script, "all", "--open-settings"], check=True)
PYTHON
```

已有本地仓库时，在仓库根目录运行下面的命令。Windows 可将 `python3` 换成 `py -3`。

```sh
python3 -B .agents/skills/codex-pet-cat/scripts/verify_package.py --all
python3 -B .agents/skills/codex-pet-cat/scripts/install.py all --open-settings
```

| 参数 | 宠物 | 本机目录 |
| --- | --- | --- |
| `yiyi` | 一一 | `$CODEX_HOME/pets/codex-cat-yiyi` |
| `xiaomi` | 小米 | `$CODEX_HOME/pets/codex-cat-xiaomi` |
| `yaoling` | 幺零 | `$CODEX_HOME/pets/codex-cat-yaoling` |
| `all` | 三只 | 以上三个目录 |

`CODEX_HOME` 默认是 `~/.codex`。安装器先在临时配置中试装，再复制所选的 `pet.json` 和 `spritesheet.webp`。它按仓库内的 SHA-256 清单复验文件，成功后逐只输出 `installed_pet` 路径。进入 **设置 → Pets → Refresh** 选猫，回到聊天输入 `/pet`。

相同版本会保留在原处。例如，已装有同版的一一和小米时，运行 `all` 只会补装幺零。若同名目录内容不同，整批安装会停止。希望保留旧版并更新时，追加 `--backup`。请记录输出的 `backup_pet` 路径，旧目录完整保存在 `pets/.backups` 下。

## 检查安装器

以下测试只用临时配置，覆盖单只与整套安装、重复执行、冲突备份、损坏文件、失败回滚及设置调用顺序。

```sh
python3 -B -m unittest discover -s tests -v
```

## 从现有图集导出预览

使用 Python 3.10+ 和 Pillow。此步骤读取安装包、校验图集，再更新 `qa/` 下的 GIF 与逐帧图，不需要 Blender。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-art.txt
.venv/bin/python scripts/previews.py
```

每张 v2 透明 WebP 为 1536 × 2288，按 8 列、11 行排列，每格 192 × 208。从零编号，第 0 行第 6 列另存正面静止姿势，其余 14 个空格保持透明。

| 行 | 状态 | 帧数 | 动作 |
| --- | --- | ---: | --- |
| 0 | idle | 6 | 轻轻转头、动耳、摆尾 |
| 1–2 | running-right / running-left | 8 + 8 | 左右两个机位的对角小跑 |
| 3 | waving | 4 | 一一和幺零抬左前爪，小米抬右前爪 |
| 4 | jumping | 5 | 蹲下、离地、收爪、伸爪、着地 |
| 5 | failed | 8 | 耳朵向两侧压低，低头摇头 |
| 6 | waiting | 6 | 歪头抬爪等回应 |
| 7 | running | 6 | 工作时两只前爪交替踩奶 |
| 8 | review | 6 | 低头左右查看 |
| 9–10 | look | 8 + 8 | 从正上方顺时针，每步 22.5° |

## 从原模型重渲染

三只桌宠使用 Blender 5.3.1 和 Cycles 渲染。一一使用本地精修的 v02i 母版。公开建模仓库的 [v02e](https://github.com/shubolab/blender_cat_YIYI/tree/75062618af9994bda4df85561d6318016613f5c2) 与本次渲染的脸部造型不同。只需安装或生成预览时，直接使用本仓库的 WebP 图集即可。

| 猫 | Blender 建模仓库 | 桌宠使用的源文件 | 环境变量 |
| --- | --- | --- | --- |
| 一一 | [blender_cat_YIYI](https://github.com/shubolab/blender_cat_YIYI) | `Yiyi_01A_v02i.blend`（本地母版，未发布） | `YIYI_BLEND` |
| 小米 | [blender_cat_XIAOMI](https://github.com/shubolab/blender_cat_XIAOMI) | [Xiaomi_02_v09.blend](https://github.com/shubolab/blender_cat_XIAOMI/blob/b5814d54a4da58369091f91c785d9bb0d3f38b45/Xiaomi_02_v09.blend) | `XIAOMI_BLEND` |
| 幺零 | [blender_cat_YAOLING](https://github.com/shubolab/blender_cat_YAOLING) | [Yaoling_03_v01.blend](https://github.com/shubolab/blender_cat_YAOLING/blob/5f8abeb4e6bcf66243ae00d151ee856dd88cadea/Yaoling_03_v01.blend) | `YAOLING_BLEND` |

一一 v02i 母版的 SHA-256 为 `6eb6bf47c08c3bd983b946371f6eb7cb372d86719c38d144d6ea44b922f37723`。持有这份母版时，将 `YIYI_BLEND` 设为文件的完整路径。在仓库根目录运行下列命令即可单独重做一一和包含它的预览，保留另外两只猫的安装包。

```sh
blender -b --disable-autoexec "$YIYI_BLEND" --python-exit-code 1 -P scripts/render.py -- build/v02i
.venv/bin/python scripts/pack.py build/v02i --cat yiyi
.venv/bin/python scripts/previews.py
.venv/bin/python -B .agents/skills/codex-pet-cat/scripts/verify_package.py --all
.venv/bin/python -B -m unittest discover -s tests -v
```

要重做全部三只猫，先备齐上表所列母版，将三个环境变量分别设为对应文件的完整路径，然后在本仓库根目录运行以下命令。

```sh
blender -b --disable-autoexec "$YIYI_BLEND" --python-exit-code 1 -P scripts/render.py -- build/renders
blender -b --disable-autoexec "$XIAOMI_BLEND" --python-exit-code 1 -P scripts/render.py -- build/renders
blender -b --disable-autoexec "$YAOLING_BLEND" --python-exit-code 1 -P scripts/render.py -- build/renders
.venv/bin/python scripts/pack.py build/renders
.venv/bin/python scripts/previews.py
.venv/bin/python -B .agents/skills/codex-pet-cat/scripts/verify_package.py --all
```

只重做幺零时，仅运行含 `"$YAOLING_BLEND"` 的渲染命令，再用 `.venv/bin/python scripts/pack.py build/renders --cat yaoling` 打包。随后照常生成预览并校验。幺零的默认渲染尺寸为 480 × 480 像素，每像素采样 5 次。一一和小米沿用 640 × 640 像素，每像素采样 8 次。

[渲染脚本](scripts/render.py) 只在内存中给骨架摆姿势，按肩、髋和脚掌位置算关节转角。脚本在内存里调整一一和幺零的小腿和爪部权重，避免抬爪时趾侧被躯干拉住。左右跑分别渲染，保留两侧花纹。转头时由颈部带动头和双耳，身体和脚掌保持原位。可以在渲染命令末尾加 `--only 4` 单独重渲跳跃，或加 `--only 4:2` 只看腾空的一帧。

[打包脚本](scripts/pack.py) 在同一机位共用缩放比例和裁切窗口，保留跳跃高度。编码后重新解码，检查帧数、边距、空格、重复姿势、着地位置及无损像素一致性，通过后才替换图集并重写校验和。不同硬件和 Blender 版本可能产生细微渲染差异。请再用预览页核对四肢、尾巴、看向和动作衔接。
