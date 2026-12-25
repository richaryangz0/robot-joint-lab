# WK3510 R1 单板布局起点

[进入嘉立创](../WK3510_R1/WK3510_R1.eprj3) · [器件及封装](../WK3510_R1_器件清单.csv) · [引脚表](../WK3510_R1_引脚连接.csv) · [SolidWorks 包络](../../电机资料/WK3510/06_R1单板后盖/WK3510_R1_single_board.step) · [反馈模型](../../simulink/WK3510/WK3510_G4_Feedback.slx)

当前只供布局探索。保留整份 WK3510_R1 文件夹。R0 的板和图纸未改，旧 J7 编码器接口已取消，R1 的 J7 改为 USB-C。R1 的器件已从原理图导入 PCB，避免再次全量导入后覆盖手工布局。

## 放置顺序

1. 保留底层中心 U9，磁铁随转子端盘转，芯片随静止后盖固定。先放 C27 和 C28，确保贴近 U9，避开主轴漏磁、功率回路和厚铁件。螺钉只作紧固，须另有同心定位基准。暂用直径 56 mm 板框，直径 46 mm 分度圆，45° 起四个直径 3.4 mm 非金属化孔。安装孔沿用 A01 的计划位置，支柱、轴向尺寸和孔位均需与最终 SW 复核。
2. J7 顶层靠 −Y 边预放。板外还须容纳 USB 插头和线缆。USBLC6-2SC6 靠座，按接口的正反插引脚合并 DP 和 DM。走线短、连续参考地，按实际层叠计算 90 Ω 差分阻抗。J1/J2/J3/J6 为小间距侧插，J4/J5 为 2 mm 间距直插。配对壳高、插拔方向、过孔焊尾及后盖开口需在真正锁定位置前复核。
3. J5 三相出口优先靠 +X 侧线槽，三根线需由固定座沿静止外壳绕至后盖，不能跨过转动外圈。原来 8 mm 槽、三根直径 1.6 mm 直柱占宽 5.6 mm，仅代表直线段。模型里未解决护套和转弯半径。J4 接电机母线，J1 独立供逻辑电源。J5 不需要额外的地线。
4. 先摆 U4、C18、C19、C14、C15、C16、C17 和分流电阻。U4.5 → PH_U → R13 → MOTOR_U → J5.1。U4.8 → PH_V → R14 → MOTOR_V → J5.2。W 从 U4.9 直接到 J5.3。R13、R14 两端各从焊盘内侧单独引测量线到 U7、U8，避免采到走线铜阻的压降。
5. 再摆 U1、晶体、模拟和数字去耦、CAN。U1 改用 16 MHz 无源晶体 Y1，C13、C29 为 12 pF 起始值，假定每侧等值、总寄生约 3 pF 时等效 9 pF。最终须核算负载、起振裕度和 48 MHz USB 时钟。逻辑与功率共地，保留连续回流面，避免大电流穿过信号参考区。

## 接口变更

| 用途 | 接法 | 复核重点 |
|---|---|---|
| USB 设备 | PA11 / PA12 接 DM / DP，CC1、CC2 各下拉 5.1 kΩ，Q1 转换主机存在信号到 PA3，低表示 VBUS 存在 | 只检测 VBUS。电脑地和驱动地相连。未写 CDC 固件，接口尚不能枚举为串口 |
| CAN | PB8 RX，PB9 TX，TCAN332D，JP1 可断开 120 Ω | PB8 兼作 BOOT0，移除了原下拉。投板前确认启动配置和收发器上电状态 |
| SWD | J2 依次为 VTREF、SWDIO、SWCLK、NRST、GND | 自定义 SH 线序，须核对转接线 |
| AS5047P | PA4 CS、PA5 CLK、PA6 MISO、PA7 MOSI，11、12 脚并接 3.3 V，TEST 接地 | 后盖视角可能改变角度正负，软件需标定方向和电角零位 |
| 使能 | J6 为 GND、IU_MON、IV_MON、PERMIT，外部许可与 ARM、nFAULT 一起决定使能 | 外部锁存、硬件过流和急停未实现，不能短接许可 |

## 设计验证边界

- 四页格式检查零错误，原理图元件重叠检查通过。实际读回 82 个有封装的器件，原理图与 PCB 312 个引脚网络逐一吻合。R1 已把 D1 调整为 1 脚阴极接 VM、2 脚阳极接地。封装关联不等于完成采购选型，阻容空白型号仅按尺寸匹配，额定功耗、降额和容差待复核。
- PCB 文件校验另有 8 条 REF_DANGLING，均对应 DRV8313 导热焊盘的库内过孔 e96 至 e103。实际封装中能找到八个 VIA，嘉立创 PCB 读取的网络均为 GND。验证脚本核对了引脚和过孔，尚需在 PCB 中复核散热焊盘、过孔开窗及漏锡风险。没有消除这些校验报告，也没有完成成板 DRC。
- [verify_R1.py](verify_R1.py) 同时读取连接表、原理图与 PCB 读回快照及落盘 PCB。改动后需重新导出快照。板上目前预放 U9、J7 和安装孔，其余元件留在板框外。尚未布线或铺铜。
- 电源极性、USB 共地和回灌、保护锁存、驱动温升与线束机械安全都须在上电前另行评审。当前模型的 0.5 A 指令上限不能保护实物。

[STM32G431 数据手册](https://www.st.com/resource/en/datasheet/stm32g431cb.pdf) · [USB 硬件设计](https://www.st.com/resource/en/application_note/an4879-usb-hardware-and-pcb-guidelines-using-stm32-mcus-stmicroelectronics.pdf) · [Type-C 检测电阻](https://www.st.com/resource/en/application_note/an5225-usb-typec-and-power-delivery-technology-stmicroelectronics.pdf) · [AS5047P](https://atta.szlcsc.com/upload/public/pdf/source/20230424/95EDFD761CCFD379FE860E4B35935AF0.pdf) · [DRV8313](https://www.ti.com/lit/ds/symlink/drv8313.pdf)
