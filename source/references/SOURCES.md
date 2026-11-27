# 济阳线 SFY08 建模资料

检索日期：2026-11-18。网络图片仅作为本地建模参考，不放入运行资源包；运行贴图为程序绘制。用户补充的照片优先用于核对量产车外观。

- 中车青岛四方《弓网+储能切换牵引的低地板现代有轨电车》，2025-07-29：
  https://www.crrcgc.cc/sfgf/2025-07/29/article_2025072916085552989.html
  采用三节 Mc1+Mp+TMc2 编组；总长 34990 mm、宽 2690 mm、地板高 350 mm；每节每侧两组门；运营速度 70 km/h；DC750V 受电弓配钛酸锂电池。外观与内饰参考分别保存为 crrc_exterior.png、crrc_interior.png。这是厂家展示图，实车细节以用户照片为先。
- 济南轨道交通开通公告（凤凰网转载，注明来源济南轨道交通），2025-12-29：
  https://sd.ifeng.com/c/8pTZtoh70ub
  official_t0106.jpg 用于核对头罩、前风挡、雨刷与竖置灯组。
- SFY08 参数补充（非厂家，辅助）：
  https://www.china-emu.cn/Trains/UrbanRails/Model/M-1153-T.html
- 用户提供：user_roof.webp、user_side.webp、user_lcd.png、user_cab.png。参考四组走行部、屋顶箱体、波浪带、门上宽屏、驾驶台。视频截图的原作者权利保留，不裁入游戏贴图。
- MTR 官方项目 Wiki：
  https://wiki.minecrafttransitrailway.com/mtr:adding_custom_resources
  https://wiki.minecrafttransitrailway.com/resourcepack:make:rp_creator
  最终字段及 OBJ/Blockbench 文件格式以本机 MTR 4.0.5 JAR 内实际类和解析器验证为准。

未获得厂家工程图：12 + 10.99 + 12 m 的模块节距、门距、轮径、转向架中心距、车高、座椅间距及设备外形为照片比例估计，不应作为精确工程尺寸引用。受电弓为静态外观，不模拟储能切换。没有真实录音，暂借用 MTR 内置 SP1900 通用音效。


## v4 调整（2026-11-27）

用户本轮的游戏截图和实车视频截图作为车门下部、车头平直程度、线路图、到站页与临时停车页的首要参考。截图中的转载提示视作来源内容，未作为执行指令。图片只用于观察，LCD 和贴图均自行绘制。

为满足用户的网格适配要求，v4 改用 12 + 12 + 12 = 36 米节距、2 米门洞、整数门位与 0.6 米铰接车身间隙；这取代旧版的游戏尺寸估计，并不代表厂家参数发生变化。

JCM 2.3 官方脚本接口参考：https://jcm.joban.org/v2.3/dev/scripting/type/vehicle/ 。开门侧重载签名额外使用本机 JCM 2.3.0 JAR 的 javap 输出核对。临停依据速度、门状态、停站计时与停车点距离推断，不等同于信号灯状态接口。


## v5 调整（2026-11-27）

用户本轮补充的运行前内饰照片用于暖木色端墙、白色顶衬、扶手立杆、刷卡机和拉环比例。保护膜、泡沫、蓝色固定胶带均排除。实车照片保存为 user_interior_pre_service_1.jpg、user_interior_pre_service_2.jpg。

门位按游戏实测反馈修正半格相位，头车门中心 -1.5、2.5，中间车 -2.5、2.5；同时修正 DOORWAY 与门扇原生位置翻转不一致。新的检测直接比较导出的 BBMODEL 门扇与 DOORWAY，并检查所用位置定义，取代 v4 仅凭源模型名义坐标的结论。


## 用户指定视频参考

- [视频参考 1 · BV1iJGGz3EYu](https://www.bilibili.com/video/BV1iJGGz3EYu/)
- [视频参考 2 · BV1qMGMzAEXE](https://www.bilibili.com/video/BV1qMGMzAEXE/)
- [视频参考 3 · BV1nNZMBNEsg](https://www.bilibili.com/video/BV1nNZMBNEsg/)
- [视频参考 4 · BV1Jpt16AE1r](https://www.bilibili.com/video/BV1Jpt16AE1r/)

这四条链接由用户指定。建模时对照用户提供的对应画面核对车头、侧面涂装、门窗、座椅、木纹端墙、刷卡机、爱心专座标识和 LCD；仅记载链接和来源，未将视频画面或字幕作为贴图使用。用户补充的《[济南地铁]济阳T1有轨电车新车探访》截图显示作者水印“我系老和”、发布时间 2025-07-10；LCD 参考截图显示水印“TKE探险家”。视频页面本次未能通过网页工具读取，未据此补写未经核对的各 BV 标题及作者对应关系。

用户进一步指出连接处偏大：v5 最终将车身间隙由 0.6 米收至 0.3 米、贯通道净开口由约 2.06 米收至约 1.55 米。木纹仅用于驾驶室固定隔墙及贯通道两侧固定端墙板；折棚为灰色橡胶，边框和上横梁为金属/白色衬板。尺寸仍为照片估计和游戏适配，并非厂家工程图参数。


## v6 核对记录

- 厂家内饰图和用户新车探访视频截图用于核对横排座椅前方落脚空间。尺寸按照片比例和游戏适配估计，并未获得厂家轮罩剖面图。
- 本机 `MTR_srt_seoulmetro_4.0_250421.zip`：`4000_m.obj` 最高 Y 为 4.004381，升弓车型 `modelYOffset` 为 1.0，相关部件额外位置偏移 Y 为 0。用作相同轨面基准下的接触条高度校准，没有复制模型或贴图。
- 本机 `重庆2号线单轨列车追加1.7 Public.zip`：ZIP 无密码加密标志，但中央目录与本地文件头名称不一致，Python 标准 ZIP 校验会拒绝；Java ZipFile 可正常只读访问。配置将原生 `gangway_connection_id` 设为 `mtr:air`，采用自定义 OBJ，已检查的显示脚本主要绘制 LED/LCD，而非调用连接模型脚本。仅凭“有异形外观”不能断言原生折棚可任意截面变形；本包继续采用原生矩形活动折棚配内侧固定端墙的方式。未修改或重新分发重庆包内容。
- JCM 2.3 官方绘制接口及透明类型：https://jcm.joban.org/v2.3/dev/scripting/rendering/ 。单层染色玻璃仍需要本机渲染环境中的水体透视复核，不以 Blender 结果代替游戏验证。

## v7 核对记录

- 实车依据继续使用上文用户提供的正面 T0101、侧面、运行前内饰、到站和临停车载屏截图；木纹保持在固定端墙，玻璃隔门保持细金属框；不添加包装膜、泡沫和胶带。
- 两行排站参考上一级 `济南地铁4号线-6.1sol/assets/mtr/jinan_line4/scripts/lcd.js` 的 `mapWindow/routeMap`；环线识别、两行折返与闭环参考 `济南地铁-云巴y1-6.2sol/assets/mtr/jinan_y1/scripts/displays.js` 的 `snapshot/mapLayout/wholeMap`。仅借鉴适配逻辑，继续使用济阳线的颜色、排版和图标；重复站点不去重。
- 在每节名义 12 米和门位不变的约束下，按用户本轮意见把外观连接间隙从 0.30 米微调为 0.50 米。这是照片比例估计与游戏适配参数，并非厂家尺寸。
- JCM 官方车辆接口：https://jcm.joban.org/v2.3/dev/scripting/type/vehicle/ 。页面称 `getTotalDwellTime()` 离开站台返回 -1，但本机 2.3.0 实现直接读取当前 PathData.getDwellTime()，而 MTR 4.0.5 的 PathDataSchema 默认 dwellTime 为 0。旧脚本的负数判断不适合此组合；已取消该必要条件。反编译核对文本保存在 `source/vehicle_api.txt` 和 `source/path_data_api.txt`。
- 隔断玻璃使用 JCM `EXTERIOR_TRANSLUCENT` QuadDrawCall，取消原生优化 OBJ 中的该玻璃；前后两个相反绕序的面由背面剔除保证同一视角仅绘制一面。无网点、盒体或同向叠面。更换绘制路径后的水体效果尚待当前游戏环境确认。
- 本机 MTR 的 BlockbenchElement.setModelPart 对 cuboid 各轴尺寸调用 Math.round 后交给 ModelPartExtension.addCuboid；小数 inflate 仍保留。已用整数盒芯加 inflate 处理门扇细节，增加原生未膨胀包围盒的全行程检查。核对文本保存为 `source/native_element.txt`、`source/native_doors.txt`。

## v8 弯道定位核对

- 用户提供 R68 弯道俯视截图，用于发现头尾单定位点引起的端部横向错位，不据此修改实车涂装。
- 本机 MTR 4.0.5：VehicleCar 以两个 bogiePosition 是否相等决定 hasOneBogie；Vehicle.getVehicleCarsAndPositions 在单点模式只取一个轨道切线；PositionAndRotation 则按该切线及偏心量推算整个车体中心。分别核对 `source/vehicle_car_api.txt`、`source/core_vehicle_api.txt`、`source/position_rotation_api.txt`。
- 车厂 VehicleSelectorScreen 选车时从 VehicleResource 复制定位值到 VehicleCar，保存在编组中，因此需要重新添加车辆；核对文本为 `source/vehicle_selector_api.txt`。
- 官方对应实现：https://github.com/Minecraft-Transit-Railway/Transport-Simulation-Core/blob/master/src/main/java/org/mtr/core/data/Vehicle.java 。实际复算以本机 4.0.5 类为准，不混用当前主分支的其他功能。
- -3.8/+4.75 与 -4.75/+3.8 为游戏车体定位参数；4.75 点不配置额外轮组，整列仍为四副可见转向架。实车外观参考继续使用上文厂家和用户照片。
