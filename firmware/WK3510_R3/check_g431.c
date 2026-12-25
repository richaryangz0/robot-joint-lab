/* Compile-only G431 header check. No main, system init, I/O or debugger access. */
#include <stdint.h>
#include "stm32g4xx.h"
#include "stm32g4xx_ll_spi.h"
#include "stm32g4xx_ll_gpio.h"
#include "stm32g4xx_ll_adc.h"
#include "stm32g4xx_ll_tim.h"
#ifndef STM32G431xx
#error Select STM32G431xx
#endif
#if !defined(SPI1) || !defined(SPI3) || !defined(FDCAN1) || !defined(ADC2) || !defined(TIM1) || !defined(USB)
#error Unexpected device
#endif
_Static_assert(16000000u / 4u * 72u / 2u == 144000000u, "system clock");
_Static_assert(16000000u / 4u * 72u / 6u == 48000000u, "PLLQ");
_Static_assert(144000000u/32u==4500000u && 144000000u/256u==562500u, "SPI frequencies");
_Static_assert((LL_GPIO_PIN_6 & LL_GPIO_PIN_7)==0, "CS and RX_OE cannot share PB pin");
_Static_assert(LL_SPI_PHASE_2EDGE != LL_SPI_PHASE_1EDGE, "encoder phases must differ");
const uint32_t wk3510_r3_config_symbols[] = {
 LL_SPI_DATAWIDTH_16BIT, LL_SPI_BAUDRATEPRESCALER_DIV32, LL_SPI_BAUDRATEPRESCALER_DIV256,
 LL_SPI_PHASE_2EDGE, LL_SPI_PHASE_1EDGE, LL_SPI_POLARITY_LOW,
 LL_ADC_CHANNEL_1, LL_ADC_CHANNEL_2, LL_ADC_CHANNEL_3,
 LL_GPIO_PIN_13 | LL_GPIO_PIN_14 | LL_GPIO_PIN_15
};

