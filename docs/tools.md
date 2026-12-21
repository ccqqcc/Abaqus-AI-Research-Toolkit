# 命令与适用范围

默认在项目根目录运行，输出目录必须是新的。Python 3.9+ 工具只使用标准库，无需 pip。命令参数有空格时用双引号括住。

|命令（前缀 python -B tools/lab.py）|输入|输出与限制|
|---|---|---|
|demo demo-out|内置合成 CSV|带 SYNTHETIC 字样的曲线与 JSON|
|plan plan-out|唯一教学 INP|三套输入和解析参考，生成后不提交|
|lint examples/block.inp|自包含、以 LF 或 CRLF 分行的简单输入|哈希、长行、集合项数、基础关键字检查。遇 INCLUDE 转人工，不检查完整语法、接触或材料物理|
|logs dc trial01 check|同名 DAT|匹配预检横幅和部分已知错误|
|logs solve trial01 block|STA、DAT、MSG、非空 ODB|文本初筛，不读取 ODB 内部。空文件、活动锁或部分致命提示会中止|
|curve my.csv out01|单步、非负、行程单调不减的三列 CSV|折线 SVG、极值和外功参考 JSON。输入来源须自己核实|

### 用自己的 CSV

复制 templates/curve.csv 到仓库外。每行对应同一时刻的 time、stroke_mm 和 load_N。时间严格递增。只适合已核对符号的单向单调加载。若有反向载荷、循环、多个作功自由度、不同步数据或弧长法，另写带符号的积分程序。不可直接把 trace.csv 改表头，需要先确认驱动端和符号对应。

- first_max_row0 从零开始，取首个最大记录值。terminal_is_max 为真时，末点与最大值相等，不能由此认定峰后完成。
- strict_local_max_rows0 只找严格大于两侧采样的点，平台和噪声须人工评估。
- post80_intervals_row0 给出首次最大记录后向下跨越 80% 的相邻行区间，可能多次或为空。它不生成插值云图。
- stroke_force_integral_mJ 为按行程的梯形积分。和求解器外功比较前，要核实其他外力、支座运动以及输出频率。

### Abaqus 内置 Python

odb_inventory.py 列出装配节点集、实例、分析步、最后一帧的场变量、分量、位置与历史变量。它不判定作业完成，输出也可能含研究对象名称，应留在本机。

extract.py 只支持示例中的 LOAD、装配级 TOP/BOT 各四节点、每帧 RF 和 U、一个按帧对齐的 ALLWK。输出列依次为步时间、顶面平均 U3、上下表面各自的 RF3 总和、ALLWK。默认使用普通精度场数据。双精度、参考点、历史输出频率不等须另行适配。

review.py 对教学块核对零起点、时间、位移、平衡、刚度、累计外功。日志初筛不会涵盖所有求解器语言或版本。读者必须复查 warning、实际求解退出状态和真实 ODB。

### 自己的参考点荷载曲线

下例适用于从零开始、以 mm 和 N 建模的单步单向位移控制。先用 odb_inventory.py 读取实际名称。下列 STEP_NAME 和 REGION_KEY 都需要替换，后者含空格时必须保留引号。参数 3 表示读取 U3 和 RF3，−1 表示将两个负向量同时转换为正值，原始值也会保留。

~~~shell
abaqus python tools/odb_inventory.py sample.odb inventory.json
abaqus python tools/rp_history.py sample.odb STEP_NAME "REGION_KEY" 3 -1 rp.csv
python -B tools/lab.py curve rp.csv rp-out
~~~

脚本要求同一个历史区内同时有该方向的 U 和 RF。步时间必须一一匹配，载荷允许峰后下降，但规定行程不能倒退。数据缺失、符号反常或时间不同步时停止，不插值。确认实际单位后才能使用列名。参考点路径不适用于示例 block.inp（没有刚性参考点）。多个驱动端应另核对总外功；支座测点与加载点须分别处理。真实 ODB 使用前对照 Viewer 手工核查至少三点。
