# 接线说明

## STM32 与传感器

| 模块引脚 | STM32 引脚 |
| --- | --- |
| 光敏 VCC | 3.3V |
| 光敏 GND | GND |
| 光敏 AO | PA0 |
| 热敏 VCC | 3.3V |
| 热敏 GND | GND |
| 热敏 AO | PA1 |

## OLED

| OLED 引脚 | STM32 引脚 |
| --- | --- |
| VCC | 3.3V |
| GND | GND |
| SCL | PB8 |
| SDA | PB9 |

## 蜂鸣器

| 蜂鸣器引脚 | STM32 引脚 |
| --- | --- |
| VCC/+ | 3.3V 或 5V |
| GND/- | GND |
| I/O/S | PB12 |

当前程序中蜂鸣器为低电平触发。

## 按键

程序使用内部上拉输入，所以按键另一端接 GND。

| 功能 | 接线 |
| --- | --- |
| Key1: Limit +100 | PB13 -> 按键 -> GND |
| Key2: Limit -100 | PB15 -> 按键 -> GND |

## 串口

| STM32 | USB 转 TTL |
| --- | --- |
| PA9 / USART1_TX | RXD |
| GND | GND |

如果后续需要电脑向 STM32 发命令，再接：

| STM32 | USB 转 TTL |
| --- | --- |
| PA10 / USART1_RX | TXD |

