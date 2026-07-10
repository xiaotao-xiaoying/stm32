#include "stm32f10x.h"
#include "Delay.h"
#include "OLED.h"
#include "AD.h"
#include "Buzzer.h"
#include "Serial.h"
#include "Key.h"

uint16_t LightValue;
uint16_t TempValue;
uint16_t LightThreshold = 2000;
uint8_t KeyNum;

void Display_StaticUI(void)
{
	OLED_Clear();
	OLED_ShowString(1, 1, "Env Monitor");
	OLED_ShowString(2, 1, "L:");
	OLED_ShowString(2, 8, "T:");
	OLED_ShowString(3, 1, "Limit:");
	OLED_ShowString(4, 1, "Alarm:OFF");
	OLED_ShowNum(3, 7, LightThreshold, 4);
}

int main(void)
{
	OLED_Init();
	AD_Init();
	Buzzer_Init();
	Serial_Init();
	Key_Init();

	OLED_ShowString(1, 1, "STM32F103C8T6");
	OLED_ShowString(2, 1, "Env Monitor");
	OLED_ShowString(3, 1, "Starting...");
	Serial_Printf("\r\n[EnvMonitor] System starting...\r\n");
	Delay_ms(1000);

	Display_StaticUI();
	Serial_Printf("[EnvMonitor] Ready. Key1:+100 Key2:-100\r\n");

	while (1)
	{
		LightValue = AD_GetValue(ADC_Channel_0);
		TempValue = AD_GetValue(ADC_Channel_1);
		KeyNum = Key_GetNum();

		if (KeyNum == 1)
		{
			if (LightThreshold <= 3995)
			{
				LightThreshold += 100;
			}
			OLED_ShowNum(3, 7, LightThreshold, 4);
			Serial_Printf("[EnvMonitor] Limit=%d\r\n", LightThreshold);
		}
		else if (KeyNum == 2)
		{
			if (LightThreshold >= 100)
			{
				LightThreshold -= 100;
			}
			OLED_ShowNum(3, 7, LightThreshold, 4);
			Serial_Printf("[EnvMonitor] Limit=%d\r\n", LightThreshold);
		}

		OLED_ShowNum(2, 3, LightValue, 4);
		OLED_ShowNum(2, 10, TempValue, 4);

		if (LightValue > LightThreshold)
		{
			Buzzer_ON();
			OLED_ShowString(4, 7, "ON ");
			Serial_Printf("[EnvMonitor] Light=%d Temp=%d Limit=%d Alarm=ON\r\n", LightValue, TempValue, LightThreshold);
		}
		else
		{
			Buzzer_OFF();
			OLED_ShowString(4, 7, "OFF");
			Serial_Printf("[EnvMonitor] Light=%d Temp=%d Limit=%d Alarm=OFF\r\n", LightValue, TempValue, LightThreshold);
		}

		Delay_ms(500);
	}
}
