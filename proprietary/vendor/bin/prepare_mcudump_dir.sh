#!/vendor/bin/sh

parent_dir="/data/oppo/common"
while [  ! -e $parent_dir ];do
	sleep 1
done
path="/data/oppo/common/mcudump"
if [ ! -e $path ];then
	mkdir $path
	chmod 0777 $path
fi
