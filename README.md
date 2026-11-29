# 卫戍协议倒转小工具

明日方舟 PC 客户端的卫戍协议自动买卖工具。通过框选姓名添加任意目标干员，自动完成免费刷新、检索、双击买入、选中卖出和金币拖拽收取。

**[下载最新版 EXE / Windows 发行包](https://github.com/Melonpeel6/garrison-protocol-reversal-tool/releases/latest)** · [反馈问题](https://github.com/Melonpeel6/garrison-protocol-reversal-tool/issues)

![运行面板](docs/preview.jpg)

## 下载使用

在上方下载页面的 **Assets** 中选择 `.exe` 直接使用，或下载 `win64.zip` 解压后使用；GitHub 自动生成的 `Source code` 是开发源码。双击 **卫戍协议倒转小工具.exe**。程序包含 Python 运行环境和离线识别模型，无需另装 Python。游戏 PC 客户端需要管理员输入权限，启动时允许 Windows 系统权限提示。

1. 打开**目标干员**页，填写一个显示名称，点击**添加并框选**。在 1.8 秒内切回游戏，在静态截图上框选商店卡片底部的干员姓名。
2. 重复添加其他目标。点击列表的**启用**列，可以同时勾选多个；选中一行后，可以重新框选或移出列表。
3. 打开**点位与设置**，设置新买入干员的固定卖出位置，以及金币要拖入的场上干员位置。首次使用必须确认这两个点位。
4. 确认商店已展开、FREE 标记清楚可见。必要时重新框选 FREE、地面金币模板和右下角金币余额数字区域。
5. 按 **F8**，两秒内切回游戏。**F8** 暂停或重新开始，**F9** 停止。切出游戏也会停止。

显示名称只是模板的标签，检索使用实际框选的图像，不依赖预设名单或姓名 OCR。建议只框选姓名，避开职业图标、鼠标指针、头像和动画边框。

## 自动流程

```text
检查 FREE → 检索所有启用目标 → 双击一张目标卡片
                               ↓
重新检查当前商店 ← 收取地面金币 ← 点击固定位置并按 X 卖出
        ↓
没有目标时按 D 刷新，继续检索
```

- 同一商店存在多个目标时，逐张买卖，处理完后再刷新。
- 非乌有干员卖出后没有地面金币，也会继续循环。
- 收金币时按住金币、平滑拖到指定干员身上、松开，再检查原位置的图标是否消失。
- 买入、卖出或拖拽结果未确认时暂停；F9 或切出游戏会中止操作并释放鼠标。
- 默认连续循环。取消**连续循环**可改为单轮；其他单步选项位于设置页。
- 默认累计刷新上限为 200 次，贯穿本次运行，不在每轮完成后重置。可在设置页调整。
- 自动模式按 D 后商店没有变化时，等待延迟画面后自动重试，每次最多尝试 3 次（首次加 2 次重试）。每次重试前检查 FREE 和前台状态；所有尝试计入累计刷新上限。连续失败后暂停。“仅测试一次 D 刷新”仍只按一次。

## 金币余额

运行面板独立显示**当前金币余额**和**本次变化**，读取游戏右下角的数字。变化值为当前余额减去本次启动时的余额，因此买入过程中可能暂时为负。

余额通过本地离线模型识别，图像不会上传。识别失败时显示读取状态，保留上次确认的数值与时间；余额只用于展示，不决定买卖动作。区域偏移时，在设置页重新框选数字即可。

## 文件与数据

配置、姓名模板和日志保存在 EXE 所在文件夹。旧版 `wuyou.png` 自动导入为一个可启停的目标，原文件保持保留。

| 文件 | 内容 |
| --- | --- |
| `operator_targets.json` | 目标列表、标签和启用状态 |
| `operator_templates/` | 用户框选的姓名模板 |
| `helper_settings.json` | 卖出、拖入点位及运行设置 |
| `helper.log` / `startup.log` | 操作和启动诊断，追加保存 |
| `diagnostics/latest_*` | 连续模式最近一轮的结果截图 |
| `diagnostics/时间_*` | 失败时保留的独立截图 |

移出列表或重新框选不会删除旧模板图像。公开源码包和 `.gitignore` 排除了个人配置、模板、运行日志及完整游戏截图。

## 开发与构建

本次 Windows 发行使用 Python 3.13 x64 构建。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe build_release.py
```

构建输出：

- `dist/卫戍协议倒转小工具.exe`：单文件程序。
- `release/*-win64.zip`：EXE、使用说明及第三方许可证。
- `release/*-source.zip`：可公开的源码、资源和测试。
- `release/SHA256SUMS.txt`：发行文件校验值。

`requirements-lock.txt` 记录本次实际验证的完整依赖版本，可用于复现环境。

只读界面预览：

```powershell
python wuyou_helper.py --preview
```

预览禁用游戏输入、全局快捷键和配置写入。打包程序也支持 `--preview`。

发行自检：

```powershell
.\卫戍协议倒转小工具.exe --self-test --report selftest.json
```

自检验证 Tk、图像处理和内置离线 OCR，不操作游戏。

## 适用布局

当前按 1680×1004 的游戏客户区坐标归一化，支持相近宽高比下移动、缩放窗口。换布局、画质或姓名样式后需重新框选模板和点位。工具不判断金币余额是否足够、整备区是否有空位或是否会合成；请为新买入的干员留出固定位置。

## 许可证与致谢

项目代码采用 [MIT](LICENSE) 许可证。输入与拖拽流程参考 [MAA Win32 控制器](https://github.com/MaaAssistantArknights/MaaAssistantArknights/blob/dev-v2/src/MaaCore/Controller/Win32Controller.cpp)；数字识别使用 [RapidOCR](https://github.com/RapidAI/RapidOCR) 和 [ONNX Runtime](https://github.com/microsoft/onnxruntime)。第三方依赖遵循各自许可证，发行包附带 `third_party_licenses`。
