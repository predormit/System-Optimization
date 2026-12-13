# Apple M4 上的精确向量检索性能优化

报告见同目录 PDF 与 Word。第 1 至 5 节采用 results/main。第 6 至 7 节采用 results/scale 和 results/scale_repeat 两次跨规模对照数据。results/first 与 results/repeat 是此前两次主实验，均保留全部轮次。

## 复现主实验与 Faiss 对照

在 Apple 芯片 Mac 上解压到可写目录，打开终端并进入包含 run.sh 的 M4-TopK-Deep 文件夹。需要 Xcode Command Line Tools 提供 Apple Clang、macOS SDK、otool，另需 Python 3.9 或以上。编译使用系统 Accelerate 和 ARM NEON。若工具链未安装，可用 xcode-select --install 安装。请使用原生 arm64 终端。

完整复现建议使用原生 arm64 Python 3.12。在解压目录执行以下命令。首次安装依赖需要联网，计时和验证离线运行。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-scale.txt
bash run_all.sh
```

run_all.sh 依次运行两个独立脚本。若只需主实验，直接运行 bash run.sh。若只需第 6 至 7 节的规模和 Faiss 对照，在上述环境中运行 bash run_scale.sh。再次运行该脚本可完成第二次对照，每次会创建一个 scale.XXXXXX 目录。

### 主实验 run.sh

脚本校验数据、编译、计时、检查结果、汇总并验证符号模型，全过程离线。每次创建一个独立 run.XXXXXX 目录，不改写 results。脚本在运行开始时打印输出路径，正常结束会显示 All checks passed、五组统计和两项 PASS。计时期间没有逐条控制台输出。若系统限制 CPU 信息读取，environment.txt 中会标记 CPU metadata unavailable，不影响测量。若程序退出，请查看该次 check.log 与终端报错。

在同一台机器上尽量减少后台负载。性能随调度、温度和编译器版本变化。可复现性检查关注输入哈希、正确性、计时边界和趋势，不要求微秒值逐位相同。其他平台需移植 NEON 和 Accelerate 相关代码。

## 运行环境与输入

- 实测机器为 Apple M4，10 个物理核，24 GiB，macOS 26.1 (25B78) arm64。设备信息见 results/first/environment.txt。主运行 Apple Clang 16.0.0，Python 3.13.2。前两次统计用 Python 3.12.7。编译参数为 -std=c++17 -O3 -Wall -Wextra -framework Accelerate。主实验 run.sh 无需安装第三方 Python 包，Faiss 对照的依赖见 requirements-scale.txt。
- 数据来源为 Alpaydin, E. & Kaynak, C. (1998). [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49). UCI Machine Learning Repository. 许可为 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。data 中的 optdigits.tra 与 optdigits.tes 是原文件，未改动。[原始数据下载](https://archive.ics.uci.edu/static/public/80/optical+recognition+of+handwritten+digits.zip)。
- 输入文件 SHA-256 见 SHA256SUMS。每行前 64 列作为特征，末列标签仅校验，不参与检索。图 1 使用原始特征着色，编号从 0 开始。

## 实验与文件对照

|文件|用途|
|---|---|
|kernels.hpp、search.cpp|读取数据、普通循环、NEON、vDSP 三种距离实现及五组主实验|
|extended.cpp|三种选择方法，N 与 K 扫描，多线程批次实验|
|summarize.py、analyze.py|分别从 raw.csv 与 extended.csv 重建统计表|
|verify.py、certificate.cpp|符号归约与整数范围证明，独立检查 Top-10 的排序和边界|
|results/main/raw.csv|10 轮 × 5 版本 × 1,797 查询，距离阶段、选择及输出阶段、总耗时均为 ns|
|rounds.csv、summary.csv|每轮均值、p50、p95 以及跨轮中位数和范围，时间为 μs|
|top10.csv、check.log|17,970 条参考近邻记录、加载耗时及校验状态|
|extended.csv|每行是一批查询的实测时间，elapsed_ns 为整批纳秒数，verified 为核验通过的查询数|
|extended_summary.csv|各配置摊销时间、吞吐、范围及加速比。scan 对比同 N、K 的全排序，batch 对比同实现单线程|
|kernels.txt、environment.txt、proof.txt|实际二进制的反汇编、软硬件版本、形式化模型与证书核验记录|

A、B 使用普通循环，C、D 使用 NEON，E 使用 vDSP。A、C 全排序，B、D、E 部分排序。主实验取每轮均值的中位数，p95 取每轮最近秩 p95 的中位数。扩展实验的 scan 固定 NEON 并用 256 个等间距下取整的查询索引，batch 为全量 1,797 条查询。扩展实验省略逐查询计时。完整测量方案和局限见报告第 2 至 8 页。

## 规模与 Faiss 对照 run_scale.sh

实测 Python 3.12.7、NumPy 1.26.4、packaging 24.1、faiss-cpu 1.10.0（NEON），编译设置沿用主实验并增加 -dynamiclib。scale.cpp 把 A、B、D、F 封装成单条查询接口。F 用 10 个键的有序数组在线插入，与 D 共享 NEON 内核。scale.py 使用 ctypes 调用 C++，将同一批输入交给 faiss.IndexFlatL2，固定 OMP 及数学库线程数为 1，预分配输出。接口封装成本计入总时间。

每次运行保留原始 UCI 数据，另用两个独立的 PCG64 生成器生成 64 维合成数据。种子为 20261213 和 314159，取 0 至 16 的均匀整数，先生成 uint8 再转 float32。每个规模重新初始化，库与查询数为 3823/1797、10000/128、100000/32、1000000/12。合成输入按脚本实时生成，无需下载大文件。每个规模的一轮预热不计入统计。其后 5 轮循环轮换五种方法的执行次序。每次查询均在计时后检查十个 ID 及距离平方，用独立的 int32 运算、分区取边界及稳定排序生成参考值。

- scale_env.txt 记录工具版本、线程设置、每个规模下的库和查询矩阵 SHA-256，以及四项 PASS。scale_truth.csv 保存参考 ID 和距离。
- scale_raw.csv 每次运行含 49,225 条逐查询记录，单位 ns。scale_stats.py 生成 scale_rounds.csv 与 scale_summary.csv，单位 μs，记录 5 个轮均值的中位数、范围和相对 A 的加速比。
- 两次实测保存于 results/scale 与 results/scale_repeat。若要仅重算表 7，可进入 results/scale 运行 python3 ../../scale_stats.py。图 4 的可选重绘命令为 python3 scale_plot.py results/scale results/scale_repeat，在项目根目录执行，绘图环境同下文。
- 百万库只使用 12 个不同查询。按原始值计算相对变化，先做除法再四舍五入。计时范围有重叠，不将小差异解读为普遍优势。

## 复核图表与证明范围

在解压目录内，无需重新计时就能核对已保存的参考输出。以下命令从项目目录执行。

```bash
python3 verify.py
cmp results/main/top10.csv results/first/top10.csv
cmp results/main/top10.csv results/repeat/top10.csv
```

verify.py 在每个特征为 0 到 16 的整数这一前提下，验证累加系数与中间值上界。使用 Python 标准库精确整数与符号计数，未调用外部求解器。certificate.cpp 复算所有距离，并检查已选的 K 个互异候选严格有序、其余任一候选的键均大于最后一名。两条性质合起来可确定唯一的有序 Top-K。证书覆盖所给的 1,797 条查询，符号证明只覆盖距离归约模型，不声称形式化验证了整个 C++ 程序。

图表成品位于 results/main。重绘属于可选步骤，绘图使用 Python 3.12、Pillow 13.0.0 和 macOS 系统字体 Hiragino Sans GB。在装有 Pillow 的环境中执行 python3 figures.py results/main，或将参数换成新生成的运行目录。此命令重绘其中的三个 PNG 文件。文档与 PDF 保留原始实测数值。

## AI 辅助说明

使用 OpenAI Codex 桌面环境中的 GPT-6 系列模型辅助选题、设计对照、生成与修订 C++ 及 Python 代码、调用本机工具测量、分析数据、撰写和排版报告。工作过程先测量普通循环加全排序的基线，再对比算法和 NEON 的单项及联合效果，最后检查其他 K 值、库规模、线程数与结果正确性。计时程序没有请求模型或合成耗时。运行输入、参数及结果均随包保存，复现不需要账号、密钥、联网或模型服务。
