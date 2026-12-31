# WK3510 R5 软件在环

[关节与电路总览](../../../README.md)　·　[下载 SOLIDWORKS 总装](https://github.com/richaryangz0/robot-joint-lab/releases/latest/download/WK3510-SolidWorks.zip)　·　[下载嘉立创 PCB](https://github.com/richaryangz0/robot-joint-lab/releases/latest/download/WK3510-PCB.zip)

当前硬件为 [R5C3 双板](../../../lceda/WK3510_R5C3/) 与 [A09 装配体](../../../机械/WK3510_紧凑关节_A09/)。[采样间故障回归](../../../firmware/WK3510_R5/评审_R5C2/)在主机上单独执行。R5C3 沿用 R5C2 原理图。以下模型保留原版参数，未验证 R5C3 实板。

用 Windows MATLAB R2025b 切换至本目录，配置 C 编译器后执行 [build_mex.m](build_mex.m) 生成本机 MEX，再打开 [WK3510_R5_Guard.slx](WK3510_R5_Guard.slx) 运行并双击 Scope。已有运行结果见[波形图](R5_trace.png) 和 [221 点记录](R5_trace.csv)。

![保护模块软件在环验证](R5_trace.png)

左边的 Test inputs 是合成信号，中间的 C firmware 通过 MEX 调用 [wk_guard](../../../firmware/WK3510_R5/joint_guard.c)，下方的 Unit Delay 保管上一拍的五个状态值，右边显示结果。每拍 50 µs，范围 0～11 ms。这里验证软件关断和恢复逻辑，未模拟器件传播延迟、电机物理响应或实时中断，也没有连接实物。

| 时刻 | 输入与预期 |
|---|---|
| 0.5 ms | 首次 ARM 请求。0.35 A 请求被限为 0.25 A |
| 1.5 ms | U、V 各约 +0.24 A，重建 W 约 −0.48 A，触发过流。输入恢复时保持关断 |
| 3.0 和 3.75 ms | 先清故障，后单独给 ARM 上升沿 |
| 4.5、7.25、10.0 ms | 依次模拟 14 V 母线、硬件故障、许可撤销，故障位为 2、16、32 |

## 修改与复验

- 只看和运行模型无需安装 STM32 支持包。当前使用普通仿真模式和 Windows 64 位主机 MEX，不能将含主机调用的模型直接下载到 MCU。
- 在 MATLAB 编辑器点运行 [verify_r5.m](verify_r5.m)，重新检查已有模型并更新 CSV 与图。自动测试使用固定的 221 个采样点和故障时序。
- 本地 MEX 由 Zig 0.13 的 C 编译器编译，链接 R2025b 的 libmex 和 libmx，使用旧式实数矩阵接口。改 C 后要先退出正在使用该模块的仿真，重新构建才能看到变化。配置了 MATLAB 支持的 C 编译器时可点运行 [build_mex.m](build_mex.m)。该重建路径尚未在本机验证。
- [run_r5.m](run_r5.m) 会根据 [stimulus.m](stimulus.m) 和程序中的模块定义重新生成模型并覆盖同名文件，仅在要重建时使用。手改模型应先另存。
