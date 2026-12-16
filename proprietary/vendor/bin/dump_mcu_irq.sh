#!/vendor/bin/sh

function dump_bt_uart()
{
	echo "uart rx history:"
	cat /d/ipc_logging/4a90000.qcom,qup_uart_rx/log

	echo "uart tx history:"
	cat /d/ipc_logging/4a90000.qcom,qup_uart_tx/log

	echo "uart misc log:"

	cat /d/ipc_logging/4a90000.qcom,qup_uart_misc/log

	echo "uart power log:"

	cat /d/ipc_logging/4a90000.qcom,qup_uart_pwr/log

	echo "bluelseep driver log:"
	dmesg |grep Bluetooth
}

function dump_mcu_by_irq()
{
	gpioset  0 9=1
	sleep 1
	gpioset  0 9=0
	gpioget  0 9
}

function dump_mcu_by_atcmd()
{
	echo "at+c1_dump\r\n" > /dev/mcu_factory
}

dump_mcu_by_atcmd


