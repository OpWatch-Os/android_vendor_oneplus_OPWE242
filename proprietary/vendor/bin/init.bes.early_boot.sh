#!/vendor/bin/sh
# Copyright (c) 2019, The Linux Foundation. All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met:
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above
#       copyright notice, this list of conditions and the following
#       disclaimer in the documentation and/or other materials provided
#       with the distribution.
#     * Neither the name of The Linux Foundation nor the names of its
#       contributors may be used to endorse or promote products derived
#       from this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY EXPRESS OR IMPLIED
# WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT
# ARE DISCLAIMED.  IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS
# BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR
# BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY,
# WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE
# OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN
# IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
#
#
export PATH=/vendor/bin
MODPROBE="/vendor/bin/modprobe"

oplus_wlan_mac=`getprop ro.boot.bcmmac`
insmod /vendor/lib/modules/bes2610.ko oplus_wlan_mac=${oplus_wlan_mac}
if [ $? != 0 ]; then
	echo "Insmod bes2610 failed" > /dev/kmsg
    if lsmod | grep "cfg80211" > /dev/null 2>&1; then
        echo "Module cfg80211 is already loaded." > /dev/kmsg
    else
        echo "Module cfg80211 is unloaded." > /dev/kmsg
    fi
	if ! ${MODPROBE} -s -d /vendor/lib/modules/ -a bes2610 > /dev/null ; then
		echo "Try full load bes2610 fail" > /dev/kmsg
		exit 1
	else
		echo "Try full load bes2610 OK" > /dev/kmsg
	fi
fi
setprop vendor.wlan.driver.status "ok"
chown root:wifi /sys/class/rwnx_dev/rwnx/wifi_power
