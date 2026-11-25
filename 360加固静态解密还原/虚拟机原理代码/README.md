# VMP 原理级 C 工程

这是根据当前样本真实 SO、真实 DEX 和 IDA 静态证据整理的可读 C 模型。它用于回答：

> 一个 Java/smali 方法被抽取后，SO 如何找到它、注册它、接收 ART 参数、构造虚拟寄存器、解码隐藏指令并通过 JNI 执行？

本工程不要求编译，也没有复刻完整 VM 调度器。解释器入口按要求保留占位，但进入解释器前的所有数据，以及 `onCreate` 每个 handler 的执行效果都已写出。

最重要的事实是：本样本并没有把 `onCreate` 单独翻译成一段专属 C/C++ 机器码。它把方法变成了：

```text
一个 native 声明
+ 一条 lm 方法记录
+ 一个隐藏且编码的 code_item
+ 一个按地址标识方法的 JNI thunk
+ SO 中所有方法共用的解释器/handler
```

`src/05_oncreate_c_equivalent.c` 是把这些通用 handler 对本方法的效果展开后得到的“等价 C”，便于学习，并不声称这段专属函数原样存在于 SO。

## 推荐阅读顺序

1. `完整调用链报告.md`
2. `docs/onCreate_smali到C逐行对照.md`
3. `include/vmp_model.h`
4. `src/08_complete_walkthrough.c`
5. `src/01_dex_lm_records.c`
6. `src/02_key_table_and_units.c`
7. `src/03_registration_and_thunk.c`
8. `src/04_frame_and_arguments.c`
9. `src/07_interpreter_placeholder.c`
10. `src/06_handlers_for_oncreate.c`
11. `src/05_oncreate_c_equivalent.c`

## 文件职责

| 文件 | 对应真实逻辑 |
|---|---|
| `include/vmp_model.h` | DEX、lm、运行时记录、AArch64 va_list、frame、context 数据结构 |
| `01_dex_lm_records.c` | DEX 固定表、`lm` 外层 XOR、记录解析、method/code_item 绑定 |
| `02_key_table_and_units.c` | 壳配置 key、修改 RC4、opcode/operand/reference 三套解码 |
| `03_registration_and_thunk.c` | `interface11(2)`、记录向量、thunk slot、统一入口 |
| `04_frame_and_arguments.c` | `sub_57758`、`sub_55414`、JNI 参数装入 `v1/v2`、清理 |
| `05_oncreate_c_equivalent.c` | `onCreate` 18 条 VM 指令展开后的直观 C/JNI 等价代码 |
| `06_handlers_for_oncreate.c` | 保留 v0/v1/v2 和 pending-result 的 handler 级执行模型 |
| `07_interpreter_placeholder.c` | `sub_61900` 输入和 DecodeContext 构造；调度循环只留占位 |
| `08_complete_walkthrough.c` | 从文件数据到 ART 调用返回的完整顺序 |

## 样本关键值

这些值只用于对当前样本核对；通用逻辑必须从文件计算：

```text
lm offset             0x42B878
lm encrypted length   0x641C
outer XOR byte        0x31
record count          1
method_idx            1891
class_idx             475
proto_idx             1942
name_idx              11063
code_off              0x37B0D0
registers/ins/outs     3/2/2
insns_size            40
selector              0x69
mapping row           5
frame decode_seed     0x84
context key           0xA8
thunk stride          0x88
```

## 与旧文档的关系

原文件 `../真实SO中VMP抽取方法执行逻辑与完整调用链.md` 保持不变。本目录的 `完整调用链报告.md` 是新的源码配套报告，重点解释每一份内存对象怎样构造、交给谁以及对应到哪一份 C 模型代码。
