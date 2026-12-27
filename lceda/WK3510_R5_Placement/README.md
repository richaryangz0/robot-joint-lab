# WK3510 R5 驱动板与 A07 关节总装

[**下载嘉立创 EDA 工程**](https://github.com/richaryangz0/robot-joint-lab/releases/latest/download/WK3510-PCB.zip)　·　[**下载 SOLIDWORKS 装配体与全部零件**](https://github.com/richaryangz0/robot-joint-lab/releases/latest/download/WK3510-SolidWorks.zip)　·　[最新发布](https://github.com/richaryangz0/robot-joint-lab/releases/latest)

![关节模型与双面布线预览](../../docs/preview/WK3510-A07-R5.png)

| 直接查看 | 设计内容 |
| --- | --- |
| [完整双板工程](../WK3510_R5_Routed/) · [驱动原理图](../WK3510_R5_Routed/sch/Drive/) · [输出编码器原理图](../WK3510_R5_Routed/sch/Output/) | 主板四层，输出读头板双层。主控为 STM32G474，电机轴和输出轴分别采用 AS5047P 和 MA732。 |
| [原生总装与零件](../../机械/WK3510_摆线关节_A07/) · [转角与干涉检查](../../机械/WK3510_摆线关节_A07/输入输出与干涉检查.csv) | 单固定件，通过输入角度配合驱动两片摆线轮、输出法兰及磁环。 |
| [布线与电路复核](../R5_紧凑版复核/布线与原理图复核.md) · [软件在环](../../simulink/WK3510/R5/) | 自编程序自动布线，原生 DRC 通过。524 个焊盘已对照原理图，实物验证待进行。 |

## 主板与读头板

| 主板顶层 | 主板底层 |
| --- | --- |
| [![功率与保护](../R5_紧凑版复核/Main_1_位号.png)](../R5_紧凑版复核/Main_1_铜线.png) | [![控制与测角](../R5_紧凑版复核/Main_2_位号.png)](../R5_紧凑版复核/Main_2_铜线.png) |

[查看主板内层 1](../R5_紧凑版复核/Main_15_铜线.png)　·　[输出读头板位号](../R5_紧凑版复核/Output_1_位号.png)　·　[读头板铜线](../R5_紧凑版复核/Output_1_铜线.png)

当前为评审版。待复核保护时序、制动回灌、模拟采样及机械配合。目录保留早期 Placement 链接，[历史布局](历史布局/)仅供对比。
