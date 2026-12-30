# TF/microSD 测试技术 + 主控方案

## 速度等级（保底持续写，非峰值）
- C10/U1/V10=10MB/s，U3/V30=30MB/s，V60=60，V90=90（UHS-II）
- A1：随机读1500/写500 IOPS；A2：4000/2000 IOPS，均+10MB/s顺序。A2需主机命令队列，否则按A1
- 总线：UHS-I 104MB/s，UHS-II 312，UHS-III 624，SD Express PCIe ~985MB/s。读卡器/主机不支持则降速
- 4K随机：小文件/APP/游戏加载看IOPS，顺序快≠随机快

## CID/CSD寄存器
- CID：MID厂商ID、OID、PNM产品名、PRV版本、PSN序列号、MDT生产日期。MID例：0x03 SanDisk、0x1b Samsung、0x27 Phison群联
- CSD：容量、速度等级、块大小。SCR：总线宽度/UHS支持
- 读取：Linux内置SDIO槽 /sys/bus/mmc/devices/*/cid|csd；USB读卡器大多屏蔽寄存器，Mac不开放。Android需root读/sys。CID与品牌不符=贴牌/假卡信号

## 主控厂商/方案
- 群联Phison：PS2251系列(U盘)、SD主控，工具MPALL/ParamEdt；闪迪/金士顿OEM常用
- 慧荣SMI：SM3267/SM3271(U盘)、SM2258XT(SSD)，工具MPTool，兼容颗粒广、教程多
- 联芸Maxio：MAS0902A等国产SSD主流，MPT工具
- 银灿Innostor：IS903/IS916高速U盘，Innostor MPTool
- 芯邦ChipsBank CBM2199E低端/礼品盘 UMPTool；联阳ITE IT1167 DTMPTool；得一微YS9082HP
- TF卡多为COB封装主控+NAND一体，拆卡看丝印最靠谱；量产工具与主控一一对应、版本须匹配固件，错用变砖。工具多在数码之家/量产部落论坛，杀软误报常见，来源须可靠
- ChipGenius(Windows)：读VID/PID反查主控厂商型号，量产前必做

## 扩容/假卡检测
- 原理：主控固件虚报容量，写超真实NAND回绕覆盖旧数据，文件管理器容量证明不了
- H2testw(Windows免费闭源)：全盘写伪随机+回读校验，报真实可用
- F3 Fight Flash Fraud(GPL-3.0开源，GitHub AltraMayor/f3)：f3write/f3read全盘校验(Linux/macOS/Win)，f3probe快速破坏性探测(Linux)，f3fix按真实容量分区。Mac: brew install f3；GUI: F3XSwift(GitHub vrunkel/F3XSwift)
- CrystalDiskMark(Windows开源)：顺序+4K随机测速，不验容量，假卡小测试区可正常
- 其他GitHub：sdcard测试脚本多基于fio/dd；fio可测4K随机IOPS/延迟；ValiDrive快速筛查
- 流程：备份清空→H2testw/F3全容量→CrystalDiskMark/fio测速→大文件持续写→真机录制。128GB显示~119GiB正常(十进制/二进制)

## SLC缓存掉速
- TLC/QLC卡借SLC模式缓存冲峰值，缓存满/垃圾回收时持续写暴跌至个位数~十几MB/s，相机掉帧
- 测法：持续写>1分钟/20-100GB大文件，看缓存后速度是否守住V30线；短测峰值无意义
- 碎片/不对齐簇放大写放大，官方SD Card Formatter恢复对齐

## 给用户的结论
- Mac测速度/容量(F3)可以，读主控不行；Windows ChipGenius+量产工具；Linux内置槽读CID
- U1/U3看持续写≥10/30判定
# TF/microSD 深挖2：颗粒/封装/接口/耐久/恢复/量产
2026-12-30

## 1 颗粒 SLC/MLC/TLC/QLC/pSLC
|类型|bit/cell|典型P/E|用途|
|SLC|1|5万-10万|工业/车载，消费卡几乎无真SLC|
|MLC|2|3000-10000|高耐久/行车记录|
|TLC|3|1000-3000|主流消费卡|
|QLC|4|100-1000|大容量低价，持续写掉速明显|
|pSLC/pMLC|TLC降bit运行|数倍提升|牺牲容量换寿命，高耐久卡常用|
识别：外包装通常不标颗粒；看型号定位/价格/TBW/持续写曲线；拆卡丝印查NAND ID；量产工具扫描报颗粒型号最准。宣称SLC低价大容量基本假。3D NAND层数越高容量大但P/E未必高，LDPC ECC+磨损均衡+OP预留决定实际寿命。

## 2 黑片/白片/正片
- 正片：原厂完整测试、打标、质保，坏块率低。
- 白片：晶圆切割后未完整封装测试/降级片，参数接近正片但无原厂标，品质参差。
- 黑片：淘汰/返修/拆机/不良die再封装，无标或磨标，坏块多、寿命短、扩容重灾区。
识别：价格异常低、无品牌/山寨标、CID与品牌不符、F3/H2testw全盘校验失败、持续写暴跌、发热掉盘。黑白片是行业俗称无统一标准，不能仅凭外观断定。

## 3 COB/一体封装
TF多为monolithic一体：主控die+NAND die金线键合在基板，黑胶COB封装，无独立颗粒可拆。优点薄/便宜，缺点主控坏无法换、数据恢复要磨胶找测试点。少数大卡/工业卡用PCB+独立封装颗粒，可拆读。生产流程：晶圆/主控来料分级→SMT/键合→COB封胶→MPTools量产（坏块扫描/FTL映射/CID固化/速度校准）→分板打标→全检。

## 4 接口 UHS-II/III、SD Express
- UHS-I 单排触点上限104MB/s，主流。
- UHS-II 双排触点156全双工/312半双工MB/s；UHS-III 624MB/s全双工，消费设备少。
- SD Express：第二排走PCIe+NVMe，Gen3x1 985、Gen4x1 1970、Gen4x2 3940MB/s（microSD限Gen4x1）；E150/E300/E450/E600持续写等级。第一排保留UHS-I兼容旧设备，但不支持UHS-II。需主机+读卡器全链路支持，否则回落UHS-I。Switch2等开始普及microSD Express。
看触点：单排=UHS-I，双排=UHS-II/III或Express，看卡面标识I/II/EX。

## 5 耐久 TBW/小时
TBW=一生可写总量；小时=连续录制时长，两口径不可直接换算。估算：TBW≈容量×P/E×磨损效率。1080p监控约15-25GB/天，64G普通TLC卡24/7约6-18月，高耐久3万-12万小时。选卡看TBW/小时标注，无标注默认普通卡。容量越大同P/E下TBW越高，循环覆盖摊薄磨损。

## 6 行车记录仪/监控专用
选High/Max/PRO Endurance：MLC或pSLC/pMLC、宽温-25~85℃、V30/U3（4K需）、大容量128G+。代表：Samsung PRO Endurance、SanDisk MAX/High Endurance、Kingston High Endurance、WD Purple、大华/海康监控卡。普通QLC大卡不适合循环写。定期格式化、避免断电、卡满循环是正常磨损，出现漏录/报错立即换。

## 7 数据恢复
分层：逻辑损坏（误删/格式化）软件扫；固件损坏（容量异常/只读/掉盘）量产重建但清数据；物理损坏（不识别/折断）专业恢复。
一体卡主控死：磨环氧胶露测试点，飞线/spider board接PC-3000 Flash读raw NAND，再坏列处理+ECC+ XOR解扰+页重组，费用高（海外$200-1500）。扩容卡超出真实容量的数据从未写入，无法恢复。重要数据先停写、勿格式化勿量产，先镜像再恢复。

## 8 量产开卡要点
量产=重烧主控固件+扫坏块+重建FTL+格式化，数据全清，最后手段。
步骤：1备份/确认放弃数据 2识别主控（ChipGenius VID/PID，注意读卡器桥接芯片会误报，用直读读卡器）3工具与主控一一对应（群联MPALL/慧荣MPTool/联芸/银灿），错用变砖 4不枚举时短接DAT/测试点进ROM，先短接再插卡识别后松开 5后置USB口直插、不用延长线/转接套、防休眠断电 6参数：容量按真实颗粒、坏块扫描全扫、ECC/速度等级勿虚标 7验证：容量正常+F3/H2testw全盘+持续写30分钟。
量产修好的卡寿命打折，只作临时/非重要用途。扩容卡量产改回真实容量可用但颗粒多为黑片，不建议存重要数据。

## 来源
SD Association bus speed、Micropolis/Samsung/SanDisk endurance资料、Rossmann monolithic recovery、CSDN量产修复、国内TF生产流程资料。P/E/TBW为典型区间，实际以型号datasheet为准。
