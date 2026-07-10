# STM32 Env Monitor

基于 STM32F103C8T6 的环境监测与报警系统，支持光照/热敏模拟量采集、OLED 实时显示、蜂鸣器报警、按键调节阈值、串口数据上报，以及电脑端网页上位机展示。

## 功能

- 光敏模块 ADC 采集，接入 `PA0`
- 热敏模块 ADC 采集，接入 `PA1`
- 0.96 寸 OLED 显示光照、热敏值、报警阈值和报警状态
- 蜂鸣器报警，接入 `PB12`
- 按键动态调节光照报警阈值
- USART1 串口上报监测数据，波特率 `9600`
- Web 上位机实时显示数据和报警状态

## 目录

```text
firmware/EnvMonitor_STM32F103C8T6/   Keil5 标准库工程
dashboard/env_monitor_web.html       浏览器网页上位机
tools/env_monitor_dashboard.py        Python/Tkinter 桌面上位机备用版
docs/WIRING.md                        硬件接线说明
```

## 硬件

- STM32F103C8T6 最小系统板
- 0.96 寸 OLED I2C 屏
- 光敏传感器模块
- 热敏传感器模块
- 有源蜂鸣器模块
- 两个独立按键
- USB 转 TTL 模块

## 快速开始

1. 使用 Keil5 打开：

```text
firmware/EnvMonitor_STM32F103C8T6/Project.uvprojx
```

2. 编译并下载到 STM32F103C8T6。

3. 按照 `docs/WIRING.md` 接线。

4. 启动网页上位机：

```powershell
cd dashboard
python -m http.server 8765
```

5. 用 Chrome 或 Edge 打开：

```text
http://127.0.0.1:8765/env_monitor_web.html
```

6. 点击“连接串口”，选择 CH340/USB-SERIAL 设备，波特率选择 `9600`。

## 串口数据格式

STM32 每 500 ms 输出一行：

```text
[EnvMonitor] Light=1420 Temp=2315 Limit=2000 Alarm=OFF
```

报警时：

```text
[EnvMonitor] Light=3520 Temp=2320 Limit=2000 Alarm=ON
```

## 引脚

| 模块 | STM32 引脚 |
| --- | --- |
| 光敏 AO | PA0 |
| 热敏 AO | PA1 |
| OLED SCL | PB8 |
| OLED SDA | PB9 |
| 蜂鸣器 I/O | PB12 |
| Key1 阈值 +100 | PB13 |
| Key2 阈值 -100 | PB15 |
| USART1 TX | PA9 |

## 项目亮点

- 基于标准库完成 GPIO、ADC、I2C OLED、USART 等外设整合
- 支持传感器采集、阈值判断、蜂鸣器报警和串口实时上报
- 支持按键动态调节报警阈值
- 通过 Web Serial API 实现电脑端可视化上位机

