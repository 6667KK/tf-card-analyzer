#!/usr/bin/env python3
# TF卡主控/方案读取：通过SD协议CMD命令读取CID/CSD/SCR寄存器
# 需要Linux + 直接SDIO读卡器，USB读卡器大多屏蔽寄存器
import os, sys, struct, subprocess
def read_regs(dev):
    # Linux: /sys/bus/mmc/devices/mmcX:XXXX/cid csd
    import glob
    for p in glob.glob('/sys/bus/mmc/devices/*/cid'):
        cid=open(p).read().strip()
        csd=open(p.replace('cid','csd')).read().strip()
        print("CID:",cid); print("CSD:",csd)
        mid=int(cid[0:2],16)
        print("厂商ID:",hex(mid), {0x03:"SanDisk",0x1b:"Samsung",0x27:"Phison群联",0x74:"Transcend",0x82:"Sony"}.get(mid,"未知"))
        return
    print("未找到SDIO设备，USB读卡器读不到寄存器，需内置SD卡槽/Linux")
if __name__=='__main__': read_regs(sys.argv[1] if len(sys.argv)>1 else '')
