# Abaqus AI Research Toolkit

**用 WorkBuddy、豆包或普通终端完成有限元研究的中文实践指南**

从一个能手算的立方体开始，学习怎样写输入、检查求解、提取反力、判断峰值、追溯图件，再把方法迁移到自己的材料和结构。无需 ChatGPT、API 密钥或指定模型。你可以只使用一种助手，也可以完全手动操作。

![合成曲线教学示例](demo/preview.svg)

> 图中数据为人工构造的教学序列。离线工具使用 Python 3.9+ 标准库。实际求解与 ODB 读取需要自行准备有使用权限的 Abaqus 环境。本仓库不含商业软件、许可、论文或真实研究数据。

## 选择使用方式

|你的情况|从这里开始|完成标志|
|---|---|---|
|只有 WorkBuddy|[复制单助手指令](prompts/WORKBUDDY.md)|在项目目录完成检查与演练，给出可核对的文件|
|只有豆包|[复制本地电脑任务书](prompts/DOUBAO.md)|完成演练，按授权执行本地工作|
|两者都有|[分工与交接](prompts/PAIR.md)|一个提交、一个只读复算，避免重复启动|
|只有聊天窗口，没有本地工具权限|[手动路线](docs/quickstart.md)|人工运行命令，只回传脱敏摘要|
|已有 INP 或 ODB|[接入自己的模型](docs/adapt.md)|用 [参考点导出工具](docs/tools.md) 核对集合、分量及时间|
|研究混凝土、界面、损伤|[建模与排错](docs/method.md) · [研究设计](docs/research.md)|能区分材料作用、接触误差和算法敏感性|

## 无需求解器的第一次运行

将 ZIP 完整解压。打开含本文件的文件夹，在终端逐行执行。Windows 使用 python，其他系统按需用 python3。默认目录 demo-out 和 plan-out 必须不存在。

~~~shell
python -B tools/check_release.py
python -B -m unittest discover -s tests -v
python -B tools/lab.py demo demo-out
python -B tools/lab.py plan plan-out
python -B tools/lab.py lint examples/block.inp
~~~

打开 demo-out/curve.svg 和 review.json。你应该看到两个局部极大值，最大记录荷载为 100 N，末段降幅为 30%，行程积分为 3.65 mJ。plan-out 下有三份仅改变弹性模量的输入，状态均为 NOT_SUBMITTED。无命令会自动调用求解器。

**重要版本边界**　脚本已经过离线测试。演示 INP、ODB 接口和本机命令仍需在使用者的 Abaqus 安装环境验证。本文提供手动预检与求解步骤，不含无人值守调度、自动修改材料、远程服务或许可证管理。真实计算请先阅读[新机操作说明](docs/quickstart.md)。

## 从研究问题到可复查结果

|阶段|操作|交付|
|---|---|---|
|一　定义问题|列清几何、单位、材料来源和可证伪的假设|[任务简表](prompts/BRIEF.md)|
|二　准备输入|手算、集合与边界核对、参数化单因素对照|[工况表](templates/cases.csv) · [材料表](templates/materials.csv)|
|三　预检与求解|分目录、分次授权、记录失败|[运行台账](templates/ledger.csv) · [恢复指南](docs/recovery.md)|
|四　提取与验收|核对平衡、能量、场变量位置、峰后证据|[工具说明](docs/tools.md) · [审核指令](prompts/REVIEW.md)|
|五　成图与写作|保存原生证据，按同一尺度比较|[图表指南](docs/figures.md) · [结论模板](templates/review.md)|

## 仓库维护

[隐私检查](docs/privacy.md) · [贡献与测试](CONTRIBUTING.md) · [版本记录](CHANGELOG.md) · [MIT 许可](LICENSE)

这是独立教学项目，与文中软件厂商无隶属关系。仓库内所有示例均为教学输入或显式标注的合成数据。不得把测试通过写成实验验证。
