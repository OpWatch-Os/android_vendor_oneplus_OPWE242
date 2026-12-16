#!/vendor/bin/sh

function dump_bt_stack()
{
echo "at+dump_bt\r\n" > /dev/mcu_factory
#setprop vendor.oplus.debug.dump_bt_hal start
#setprop vendor.oplus.debug.dump_bt_hal stop
#
#pid=$(getprop vendor.oplus.debug.bt_hal_pid)
#if [ -n "$pid" ];then
#echo bluetooth hal pid: $pid
#setprop vendor.oplus.debug.trace_native_pid $pid
#setprop vendor.oplus.debug.trace_native start
#setprop vendor.oplus.debug.trace_native stop
#echo "check bt hal stack and uart dump in logcat"
#fi
#
#pid=$(getprop vendor.oplus.debug.bt_pid)
#if [ -n "$pid" ];then
#echo bluetooth pid: $pid
#setprop vendor.oplus.debug.trace_java_pid $pid
#setprop vendor.oplus.debug.trace_java start
#setprop vendor.oplus.debug.trace_java stop
#sleep 3
#latest_file=$(ls -t /data/anr/trace_* 2>/dev/null | head -n 1)
#if [ -n "$latest_file" ];then
#cat $latest_file
#rm -f $latest_file
#fi
#fi

}


path="/data/oppo/common/mcudump"
mkdir $path
chmod 0777 $path
file_count=$(ls -l $path | grep bt_stack | wc -l)
if [ $file_count -ge 5 ]; then
    oldest_file=$(ls -t $path | grep bt_stack|tail -1)
    rm "$path/$oldest_file"
fi
file="$path/bt_stack_$(date +%Y%m%d_%H%M%S).txt"

dump_bt_stack

