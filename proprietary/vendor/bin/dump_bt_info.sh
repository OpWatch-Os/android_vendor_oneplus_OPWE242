#!/vendor/bin/sh

function dump_bt_uart()
{
	echo "uart rx history:"
	cat /proc/bluetooth/uart_ipc_log/rx

	echo "uart tx history:"
	cat /proc/bluetooth/uart_ipc_log/tx

	echo "uart misc log:"

	cat /proc/bluetooth/uart_ipc_log/misc

	echo "uart power log:"
	cat /proc/bluetooth/uart_ipc_log/pwr

	echo "bluelseep driver log:"
	dmesg |grep  -E "Bluetooth|dump"
}

path="/data/oppo/common/mcudump"
mkdir $path
chmod 0777 $path

file_count=$(ls -l $path | grep bt_info | wc -l)
if [ $file_count -ge 10 ]; then
	oldest_file=$(ls -t $path | grep bt_info|tail -1)
	rm "$path/$oldest_file"
fi
file="$path/bt_info_$(date +%Y%m%d_%H%M%S).txt"

dump_bt_uart |tee -a $file
