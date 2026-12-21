# 在新电脑上走完一个算例

## 先确认计算在哪里执行

聊天助手能解释代码，不代表已经取得这台机器的终端。让它说出当前目录、README 第一行和 examples/block.inp 的实测 SHA256。无法读取文件时只请它解释手工步骤。不要向它发送账号、密钥、许可证文件或学校内网地址。

在本机用干净的工作副本，文件夹名尽量短且仅用英文、数字和下划线。在工作副本内操作，发布版本另外保存。确认软件合法可用，查看磁盘、可用物理内存、供电散热和作业级停止途径。首次有人值守，单件单核，避免与其他大型任务重叠。命令行工具不可用时先从 Abaqus Command 打开，依照单位安装说明操作。

## 一　不启动求解

先按首页通过离线演练。再执行以下版本检查。版本检查会调用本地软件，但不会提交模型。

~~~powershell
abaqus information=release
python -B tools/lab.py lint examples/block.inp
~~~

若没有 Python 3，可跳过离线工具，手算后使用 Abaqus Command 逐行运行 abaqus 命令。不要把 lab.py 交给内置 Python 2。以下文件操作按 Windows PowerShell 书写，命令行窗口不同请手动创建目录、复制文件。

## 二　预检

预检也可能占用许可和资源。确认有权限后在仓库根目录逐行执行。若目录存在，换个新名字；遇错误立即停止，不要把整页命令无条件粘贴执行。

~~~powershell
New-Item -ItemType Directory -Path trial01 -ErrorAction Stop
Copy-Item examples/block.inp trial01/block.inp
Set-Location trial01
Get-FileHash -Algorithm SHA256 block.inp
abaqus job=check input=block.inp datacheck cpus=1 interactive
~~~

记录上一条命令的退出码，再运行下列初筛并亲自看 check.dat，尤其是所有 WARNING 与截断、删项、奇异或过约束。若横幅不匹配，按实际版本人工核查，不自动放行。

~~~powershell
python -B ../tools/lab.py logs dc . check
~~~

## 三　真实计算

仅在用户授权、预检核实且输入哈希不变时执行。check 和 block 采用不同作业名。切勿覆盖旧现场。

~~~powershell
Get-FileHash -Algorithm SHA256 block.inp
abaqus job=block input=block.inp cpus=1 interactive
~~~

记录退出码与耗时，确认进程退出后再操作。按顺序读取日志、ODB 并核对示例专用结果。

~~~powershell
python -B ../tools/lab.py logs solve . block
abaqus python ../tools/odb_inventory.py block.odb inventory.json
abaqus python ../tools/extract.py block.odb trace.csv
abaqus python ../tools/review.py block trace.csv
~~~

若实际版本的节点集名称与脚本不一致，先检查 inventory.json 与装配实例，验证选区后在副本中调整。不要用相似名称自动顶替缺失字段。

## 四　算给自己看

示例是边长12 mm、E=24000 MPa、泊松比0.2的单个 C3D8 实体。底部 U3 为零，节点1约束两个面内平移，节点2约束 U2，侧向自由。顶面四点都施加 −0.012 mm。不适用于接触压头或损伤标定。

|量|手算|期望值|
|---|---|---:|
|轴向应变|−0.012 / 12|−0.001|
|S33|24000 × −0.001|−24 MPa|
|顶面总 RF3|−24 × 144|−3456 N|
|底面总 RF3|与顶面反向|3456 N|
|线弹性外功|3456 × 0.012 / 2|20.736 mJ|

在 Viewer 打开 block.odb，选 LOAD 末帧，查看 S33、U3 及变形。均匀应力不应放大舍入噪声。若手算不符，先对照面节点、分量、单位和材料。SCREEN_OK 只适用于本例。plan 生成的其他模量不可直接使用固定常数的 review.py。

## 五　迁移练习

固定几何与位移，把 E 换为 18000 或 30000 MPa。先独立写下假设，再查看 plan.csv。反力绝对值应分别为 2592 和 4320 N，外功为 15.552 和 25.92 mJ。真实求解后分别核对。若做不到，先排查输入与载荷定义，再尝试复杂模型。
