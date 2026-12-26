# 潮汐商港 · Harbor

Minecraft Java 26.2 多人地产桌游。1–8 位真人可与人机同桌，合计 2–8 席。沿 64 格航线买地、收租、升级地标，或从潮汐与商会两副牌中抽取事件。

## 安装

1. [下载完整安装包](Harbor-26.2-bundle.zip)，解压外层 ZIP。
2. 将 `Harbor-26.2.zip` 放入世界的 `datapacks`，每位玩家将 `Harbor-26.2-Resources.zip` 放入客户端的 `resourcepacks` 并启用。两个内层 ZIP 保持压缩。
3. 进入世界后由管理员执行 `/reload`，在主世界平地执行 `/function harbor:create`。每个世界支持一张棋桌。
4. 空手右键椅子入座，留出三个快捷栏空位。单人可按「人机＋」添加对手，再按「开局」。

按 Esc 从自定义选项进入牌库，悬停查看 60 张牌的故事和效果，点击放大。管理员可直接执行 `/dialog show @s harbor:library`。

[使用说明](使用说明.txt) · [风信事件一览](风信事件一览.txt) · [40 块地产升级对照](地产升级对照.svg) · [Blockbench 源模型](Harbor-Blockbench.zip)

## 从源码构建

在 Windows 上安装 Python 3.12，使用 Windows PowerShell 5.1，在仓库根目录执行：

```powershell
Expand-Archive -LiteralPath Harbor-inputs.zip -DestinationPath . -Force
python -X utf8 harbor.py
```

`Harbor-inputs.zip` 包含模型、牌面和皮肤的构建输入。生成的独立数据包、资源包和模型源文件位于 `成品/潮汐商港/`。整合安装包另行打包。

`harbor-check.ps1` 用于本地 GameTest，需自备 26.2 官方 `server.jar`，并按本机环境修改脚本中的 Python 和 Java 路径。`harbor-bb.ps1` 用于通过本机调试端口连接 Blockbench 网页版重新导出资源。

人机皮肤来源和许可见 [harbor-credits.txt](harbor-credits.txt)。
