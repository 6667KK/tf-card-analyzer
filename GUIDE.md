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
# TF/microSD 新技术（第三批）2026-12-30

## 1. microSD Express 量产
- 本质：15×11mm 卡内塞 PCIe+NVMe SSD，第二排触点走 PCIe，第一排保留 UHS-I 向下兼容。插普通槽/读卡器只跑 UHS-I ≤104MB/s；卡和槽都支持 Express 才跑满。
- SD 7.1：PCIe Gen3 x1，理论 985MB/s，实测顺序读 800–900、写 500–750MB/s（创见 USD710S 宣称 900/750）；4K 随机 5万–12万+ IOPS，远超 A2 的 4000/2000。
- SD 8.0：microSD 升 PCIe Gen4 x1=1970MB/s；大卡 SD Express Gen4 x2=3940MB/s。
- 量产拉动：Nintendo Switch 2（2025）只认 microSD Express 存/跑游戏，旧 microSDXC 不能用；掌机 PC（Ayaneo/AYN/GPD 等）跟进。闪迪、雷克沙、三星、江波龙、创见、铠侠、ADATA、Team、Patriot、PNY、群联等均有产品/供货（SD协会2026名单）。
- 在售以 128/256/512GB 为主，1TB 已宣布但稀缺；闪迪 Express 约 880读/460写。容量上限是小封装内 NAND die 数量，非主控限制，靠更高层数 3D NAND 提升。
- 注意冲突信息：国内媒体称三星 P9 EX 2026-05 首款量产旗舰 800MB/s；另一英文源称三星仅原型未零售。购买前以官方渠道实物为准，勿信贴牌 listing。
- 新速度等级 SD Express Speed Class（SD 9.1）：E150/E300/E450/E600 = 保底持续顺序性能 150/300/450/600MB/s（非峰值），可分给最多 8 路流合计不超等级。Switch 2 要求至少 E150。
- 代价：功耗/发热高于 UHS-I，持续写易热降速；手机厂商基本不采用（成本/功耗/云存储策略）。

## 2. 1TB / 2TB 卡
- microSDXC 上限 2TB；在售最大 2TB（AGI 2024-01 首发 $229，闪迪 2025 跟进）。闪迪 Extreme microSD UHS-I 2TB：读 245/写 150MB/s（QuickFlow 私有加速，需兼容读卡器，标准 UHS-I 仍 104），A2，终身有限保修。
- 4TB microSD 闪迪 2024-08 展示，至 2026-12 仍未上市；标准 SDUC 允许 2–128TB，瓶颈是封装/成本/良率。
- 大卡对照：闪迪 2TB Extreme Pro UHS-II SD 2026-04 发布 $1999.99，读310/写305，IP68；同容量 UHS-I 大卡约 $440。UHS-II 每GB约$1，专业溢价极高。
- 价格警示（2026-12 数据）：1TB microSD 最低约 $175（2024-01 曾 $55，NAND 涨价）；所谓 2TB 只要 $20 必为扩容假卡，用 F3/H2testw 全盘验。
- 选购：1/2TB 多为 QLC/TLC，持续写掉速明显；看持续写而非峰值读，重要数据别只存一张大卡。

## 3. 工业宽温卡
- 规格分界：消费卡 0~70℃ 或 -25~85℃；工业级 -40~85℃ 工作、-40~100℃ 存储，抗震 1500G、宽压 2.7–3.6V。
- 颗粒：MLC / pSLC（TLC 降bit）换寿命，3K–100K P/E；威腾/闪迪工业 microSD 最高 1920 TBW，8–256/512GB，UHS-I 80–100/50MB/s（速度让位于耐久）。
- ADATA IDU3A：MLC、-40~85℃、8–64GB、读96/写67、BCH ECC、磨损均衡、S.M.A.R.T 健康监测。
- 工业附加功能：健康状态监测（提前预警换卡）、自动/手动读刷新（防数据保持衰减）、掉电保护 Power Immunity（电压跌落检测停写）、可编程 ID/OTP 字符串（防伪/绑定）、安全固件升级 FFU、固定 BOM（同型号不偷换颗粒，量产一致性）。
- 用途：监控、行车、网关、医疗、车载、树莓派工业部署。价格数倍于消费卡，容量小；无 TBW/宽温标注默认普通卡。

## 4. 加密卡
- 硬件自加密 SED：Swissbit PS-66u Security Level 2，AES-256 实时加密，pSLC 16–64GB，-40~85℃，给 Linux 嵌入式做防盗/防拷贝/许可证保护，可固定 BOM。
- ATP SecurStor：AES-256 XTS 硬件加密（无性能损失宣称），MLC 4/8/16GB，最多4分区，SecurBoot 校验 BIOS/系统完整性，支持 x86/ARM Linux；面向 IoT/车载/国防/教育。
- 闪迪工业 Host Lock：在旧 CMD42 卡锁之上加 Card Ownership Password，把卡绑定特定主机，拔卡到别处读不了。
- 区分：普通卡的 CPRM/密码锁只是访问控制非全盘加密；真加密看 AES-256/XTS、密钥管理、分区策略。加密卡丢密码=数据全丢，无后门恢复；量产/格式化会清密钥。

## 5. SD Association 2026 新标准/趋势
- SD协会 2026 六大趋势：①SD Express 成小卡性能标准（Gen3 x1 ~1GB/s，Gen4 x2 ~4GB/s）；②游戏（Switch 2）；③SDUC 容量 2–128TB 多TB负载；④AI 边缘（Jetson Orin Nano + M.2转microSD Express 适配器做 AI 存储）；⑤可持续/互操作；⑥耐久与性能测量新质量标准开发中（endurance/performance 标准，应对监控/工业需求）。
- 容量层级：SD ≤2GB / SDHC ≤32GB / SDXC ≤2TB / SDUC ≤128TB；SDUC 保持 exFAT 并走向 PCIe 总线。>2TB 需主机支持 SDUC，老设备不认。
- 总线：Default 12.5 / High Speed 25 / UHS-I 104 / UHS-II 312 / UHS-III 624 / SD Express 985–3940MB/s。UHS-III 几乎无量产产品，市场直接跳 Express。
- 读卡器市场：SD Express 读卡器 2025–2033 预计 CAGR 7.8% 至 $3.07B（协会引用预测）。
- 实操结论：2026 买卡先看主机——Switch2/掌机选 Express E150+；相机/无人机选 V30/V60 UHS-I/II；监控/工业选宽温高 TBW；大容量归档选 1/2TB 但验真+备份。Express 卡插旧设备能用但只有 UHS-I 速度。

## 来源
- SD Association 2026 趋势 https://www.sdcard.org/press/thoughtleadership/state-of-memory-technology-and-trends-to-watch-in-2026/
- microSD Express 解析 https://trendswheel.com/tech/microsd-express-pcie-nvme-protocol-speeds-vs-uhs-ii-sd-cards ；https://thebotan.ru/en/blog/microsd-express/
- 闪迪 2TB microSD https://www.sandisk.com/products/memory-cards/microsd-cards/sandisk-extreme-uhs-i-microsd-a2?sku=SDSQXH9-2T00-GN6MA
- 2TB UHS-II 价格 https://www.ithome.com/0/936/852.htm
- Swissbit 加密 https://www.swissbit.com/en/products/cybersecurity/security-upgrade-kit
- 闪迪工业 https://www.sandisk.com/zh-cn/products/memory-cards/microsd-cards/industrial-microsd?sku=SDSDQAF3-032G-I
