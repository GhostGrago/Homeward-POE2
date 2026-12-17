<p align="center">
  <img src="docs/banner-zh.jpg" alt="Homeward 归途 —— 把你的 BD 攻略放在游戏旁边" width="100%">
</p>

<p align="center">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-243443?style=flat-square&logo=windows&logoColor=f7cc86">
  <img alt="Standalone x64" src="https://img.shields.io/badge/Standalone-x64-243443?style=flat-square&logo=python&logoColor=f7cc86">
  <img alt="国服 1.0 已实测" src="https://img.shields.io/badge/%E5%9B%BD%E6%9C%8D-1.0%20%E5%B7%B2%E5%AE%9E%E6%B5%8B-b8833f?style=flat-square&labelColor=101720">
  <img alt="10 职业" src="https://img.shields.io/badge/%E8%81%8C%E4%B8%9A-10%20%E4%B8%AA-b8833f?style=flat-square&labelColor=101720">
</p>

<p align="center"><a href="README.md">English</a> &nbsp;·&nbsp; <b>简体中文</b></p>

**Homeward（归途）** 是《流放之路2》的 Windows 小助手，窗口置顶在游戏旁边。导入你正在跟的 BD 攻略，它会按你的等级和所在区域显示当前该做的事——技能、装备、天赋；进图时再弹出半透明参考地图。全部本地运行：不用登录，不用账号，也不用买 AI 服务。

已适配 **国服 1.0 正式版《流放之路：降临》**（2026 年 12 月 12 日上线）。

## 功能

| | |
| --- | --- |
| 📜 **攻略逐步提示** | 攻略整理成一个小 JSON 包导入（链接或 PDF 可以交给 AI 转换）。自动跳到你当前等级的最新步骤，当前区域有专属步骤时优先显示。 |
| 🧭 **自动识别区域和等级** | 本地读取游戏的 `Client.txt`：进入的区域、国服官方区域名、角色升级记录。国际服和**国服 1.0 客户端**都支持。 |
| 🗺️ **参考地图** | **第 1–4 章** 共 61 个区域、301 张布局参考图，进图自动弹出半透明窗口。可翻看不同布局，也可以点 **匹配** 和屏幕上的大地图比对（实验功能）。 |
| ⚔️ **1.0 全部 10 个职业** | 战士、游侠、女猎手、女术士、佣兵、武僧、德鲁伊、女巫、决斗者、暗影，另有「自定义」。每个职业保存一份当前攻略。 |
| 🔊 **语音提示（可选）** | 进入可识别区域 10 秒后，用 Windows 系统语音读出步骤标题。 |
| 🧾 **WeGame 快照（国服可选）** | 在程序里粘贴 WeGame 角色分享链接，一次性查看装备和技能，只读不存。 |

<table>
  <tr>
    <td align="center"><img src="docs/demo-witch.png" width="360" alt="攻略面板"><br><sub>攻略面板 —— 红谷 · 10 级</sub></td>
    <td align="center"><img src="docs/map-zh.png" width="300" alt="参考地图窗口"><br><sub>参考地图窗口</sub></td>
  </tr>
</table>

## 三步上手

1. **[下载 Homeward-POE2.exe](https://github.com/GhostGrago/Homeward-POE2/releases/latest/download/Homeward-POE2.exe)**（Windows x64，免装 Python）。[校验文件](https://github.com/GhostGrago/Homeward-POE2/releases/latest/download/SHA256SUMS.txt)
2. 双击 EXE，稍等几秒，点顶部 **简体中文**。首次导入攻略时默认打开内置示例目录。
3. 点 **Client.txt**：程序会自动找到正在运行的游戏日志（国服在 `WeGameApps\rail_apps\流放之路：降临(…)\logs`），之后自动记住。再点 **导入攻略** 导入你的 BD。

<details>
<summary><b>不开游戏，先试一分钟</b></summary>

1. **导入攻略** → 选 `examples/witch.json` → 确认。
2. 等级改成 **10**，点 **定位阶段**，会显示「换装前后对比」。
3. 再导入 `examples/monk.json`，等级设为 **2**，区域选 **g1_2**，看攻略和地图是否一起切换。切换语言不会翻译攻略正文。

</details>

## 让 AI 帮你装

把下面这段发给能操作你电脑文件的 AI（Claude Code、Codex 等）：

```text
请在我的 Windows 电脑上安装 https://github.com/GhostGrago/Homeward-POE2 ，按仓库里的 AGENTS.md 操作。
先问我语言、区服、职业、等级和我跟的攻略，再把攻略链接或 PDF 整理成本地攻略包，验证后和我一起预览。
需要 WeGame 时教我在程序里粘贴，不要在聊天里要分享链接、密码或验证码。
```

AI 会先问几个问题，帮你整理攻略并用 EXE 校验，再带你导入。想自己动手的话，照着 [`examples/witch.json`](examples/witch.json) 和 [格式说明](AGENTS.md#pack-format) 写 JSON 即可。

## 各部分怎么连起来

| 来源 | 程序做什么 |
| --- | --- |
| **攻略包（JSON）** | 显示等级已达到的最新步骤，当前区域有专属步骤时优先；否则显示通用步骤。不解析 PoB、不同步攻略网站——攻略包是你自己掌控的摘要。 |
| **Client.txt** | 自动从运行中的游戏（WeGame / 国际服 / Steam）找到并记住。只读末尾 128 KiB：区域 ID、国服区域名、升级记录。连接后跟随第一个出现的角色；要换角色点 **断开** 再连一次。 |
| **参考地图** | 进入有布局图的区域时弹出。**匹配** 只在本地比对一次当前屏幕上的中央大地图，不保存截图，不是实时定位。 |
| **WeGame（仅国服）** | 只把分享码发给 WeGame，查询一次角色、装备和技能。不保存、不要密码、不后台轮询。 |

## 当前状态

- **已用国服 1.0 客户端实测。** 区域下拉框里的国服官方名称（如「红谷」）从你自己的日志学习，走过一次就会显示；未走过的区域暂显示港台译名。
- **地图覆盖第 1–4 章**，1.0 新增的第 5–6 章暂无参考图。
- 不包含：市集查价、物品过滤器、第三方攻略。

<details>
<summary><b>本地数据与常见问题</b></summary>

- 设置和攻略保存在 `%LOCALAPPDATA%\HomewardPOE2`（旧版的 `GuituCommunity` 文件夹会自动迁移过来）。分享链接和快照不会写入硬盘。
保留 EXE 即可，设置与攻略保存在本机。更新时退出旧版，再运行新版 EXE。源码开发者可安装 Python 3.12 x64（含 Tk）并运行 `start.cmd`。
- 识别不到区域：确认连的是你正在玩的那个客户端的 `Client.txt`（国服 WeGame 和国际服的日志是分开的）。
- 运行测试：`.venv\Scripts\python.exe -m unittest discover -s tests`
- 请勿提交个人攻略、日志或分享链接。

</details>

## 后续计划

- [ ] 第 5–6 章参考地图
- [x] 单文件 `.exe`，免装 Python
- [ ] 全局快捷键显示 / 隐藏面板和地图
- [ ] 记住地图窗口位置和透明度
- [ ] 跑图过程中持续自动匹配布局

欢迎在 [Issues](https://github.com/GhostGrago/Homeward-POE2/issues) 提建议或反馈问题。

## 从源码构建

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pyinstaller==6.22.3
.\.venv\Scripts\python.exe build-windows.py
```

`dist/Homeward-POE2.exe` · `dist/SHA256SUMS.txt` · `Homeward-POE2.exe --licenses`

## 致谢

地图布局与区域数据来自 [Exile-UI](https://github.com/Lailloken/Exile-UI)，索引工具改编自 [poe2-leveling-overlay](https://github.com/Lechkolion/poe2-leveling-overlay)，繁体名称来自 [poe2-quest-helper](https://github.com/SwordFeng2003/poe2-quest-helper)，区域解析参考 [poe2overlay](https://github.com/maluramichael/poe2overlay)，详见 [授权说明](notices/maps-LICENSE.txt)。

非官方玩家项目，与 Grinding Gear Games 及腾讯无关。
