# WK3510 驱动板与关节装配

[**下载嘉立创双板工程**](https://github.com/richaryangz0/robot-joint-lab/releases/latest/download/WK3510-PCB.zip)　·　[**下载 SOLIDWORKS 总装与零件**](https://github.com/richaryangz0/robot-joint-lab/releases/latest/download/WK3510-SolidWorks.zip)　·　[发布记录](https://github.com/richaryangz0/robot-joint-lab/releases)

**当前版本为 R5C3 与 A09。** PCB 压缩包完整解压后，用嘉立创 EDA 专业版打开 \`lceda/WK3510_R5C3/WK3510_R5C3.eprj3\`。在工程树中双击 **WK3510_Main** 看四层主板，双击 **WK3510_Output** 看输出读头板。两块板均有封装、器件位置和实际走线。

[**直接看工程**](../WK3510_R5C3/)　·　[原理图](../WK3510_R5C3/sch/Drive/)　·　[输出读头](../WK3510_R5C3/sch/Output/)　·　[焊盘与开图验证](../R5C3_布局复核/布局独立复核.md)

[![五处改线前后对照](../R5C3_布局复核/五处走线对照.png)](../R5C3_布局复核/README.md)

| [主板顶层走线](../R5C3_布局复核/Main_1_铜线.png) | [主板底层走线](../R5C3_布局复核/Main_2_铜线.png) |
| --- | --- |
| [![功率与保护](../R5C3_布局复核/Main_1_位号.png)](../R5C3_布局复核/Main_1_铜线.png) | [![控制与测角](../R5C3_布局复核/Main_2_位号.png)](../R5C3_布局复核/Main_2_铜线.png) |

J5 以脚号为准，1/W、2/V、3/U。使用了本地程序自动布线。[双板引脚、逐段来源与复核记录](../R5C3_布局复核/)和[布局复核](../R5C3_布局复核/README.md)列出待改项。当前是设计评审版，暂不投板或上电。

[**A09 原生总装与双板位置**](../../机械/WK3510_紧凑关节_A09/)　·　[单独的 R5 软件在环](../../simulink/WK3510/R5/)　·　[历史布局](历史布局/)　·　[R5B 电路对照](../WK3510_R5B/)

本目录保留早期简历和分享地址。当前主板、输出板和原理图都在上方 R5C3 工程。A09 总装保留此前导入的嘉立创板件。读头 C31 的装配方向以 R5C3 为准，外包尺寸不变。[上版 R5C2](../WK3510_R5C2/) 可单独对照。
