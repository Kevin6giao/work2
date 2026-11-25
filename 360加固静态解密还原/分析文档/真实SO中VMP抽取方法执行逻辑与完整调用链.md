# 真实 SO 中 VMP 抽取方法的执行逻辑与完整调用链

## 1. 结论先行

可以还原，而且本样本已经能还原到“调用 ABI、方法定位、参数装箱、虚拟寄存器、逐 code-unit 解码、opcode 映射、JNI 语义执行、返回值回传”这一层。

这套保护并不是 ART 直接执行隐藏的 DEX 指令，也不是把整个方法预先解密成标准 DEX 后再交给 ART。其真实执行方式是：

```text
ART 调用 native 化的 MainActivity.onCreate
  -> 每方法 AArch64 JNI thunk
  -> 统一入口 sub_53584(thunkIdentity, JNIEnv*, va_list*)
  -> thunkIdentity 反查 {DEX 对象, VMP 方法记录}
  -> 根据真实 DEX 的 method_id/proto_id/code_item 建立 VMP frame
  -> 把 JNI ABI 参数放进 Dalvik v1、v2
  -> sub_61900 建立解释器上下文
  -> loc_8B52C 按方法 key 解一个 16-bit code unit
  -> sub_7DF0C 用 100×256 表把低字节映射为 VM opcode
  -> 对应 handler 解析操作数并通过 JNI 实现 invoke/field/type/return
  -> 结果同时保留在 X0/D0 所需的返回通道
  -> 返回 ART
```

对本样本的 `MainActivity.onCreate(Bundle)`，入口实参最终形成：

```text
JNI 原始入口：
  X0 = JNIEnv*
  X1 = MainActivity this
  X2 = Bundle savedInstanceState

VMP frame：
  registers_size = 3
  ins_size       = 2
  参数起始寄存器 = registers_size - ins_size = 1

  v0 = 本方法局部寄存器，初始为 0
  v1 = MainActivity this
  v2 = Bundle savedInstanceState
```

隐藏代码位于真实 DEX 的 `code_item@0x37B0D0`，指令区从 `0x37B0E0` 开始，共 40 个 16-bit code unit。它最终执行的 18 条语义已经逐项恢复，见第 12 节。

## 2. 证据边界

本文使用三种证据等级：

| 等级 | 含义 |
|---|---|
| A：指令直接证明 | IDA 中存在明确的加载、存储、算术或调用指令，可以给出 VA 和字段偏移 |
| B：格式唯一推出 | 由 DEX/JNI/AArch64 ABI 的固定格式结合 A 级证据唯一确定 |
| C：语义命名 | 数据流已经确定，但真实 SO 无符号，本文给出的结构名是便于阅读的命名 |

文中不会把仅凭业务代码形态得到的推测写成结论。尤其是 selector `0x69`：它的实际读取位置已由指令证明，具体值则由真实解码函数、映射表和完整方法结构约束静态唯一筛出；没有假定 `onCreate` 应该写成什么样。

## 3. 静态数据从哪里来

### 3.1 三个输入文件

整个 VMP 执行链依赖三类静态数据：

| 数据 | 本样本位置 | 用途 |
|---|---|---|
| 壳 DEX 配置 | `php/classes.dex` | 派生 16 字节全局表密钥、提供运行配置 |
| 真实 DEX | `php/classes1解密.dex` | method/type/field/string/proto 表、隐藏 code_item、附加 `lm` 块 |
| 真实 SO | `php/libjiagu_a64_decrypted.so` | 记录解析、thunk、解释器、解码算法、handler 和 JNI 桥 |

### 3.2 真实 DEX 末尾的 `lm` v3 块

真实 DEX 头声明的数据区结束于：

```text
data_off + data_size = 0x42B878
```

物理文件仍继续到 `0x431C9C`。附加区布局为：

```text
文件 0x42B878  6c 6d 00 03             "lm\0", version=3
文件 0x42B87C  1c 64 00 00             encrypted_payload_len=0x641C
文件 0x42B880  encrypted payload        0x641C bytes
```

外层解码完全由 `sub_BAC64` 的指令确定：

```text
xorByte = (uint8_t)dex_header[0x60] + 1
        = 0x30 + 1
        = 0x31

payload[i] = encrypted_payload[i] XOR 0x31
```

这里的 `DEX+0x60` 是 `class_defs_size` 字段的低字节。它是样本数据派生值，不是需要硬编码的秘密密钥。

解开后的 payload：

```text
payload + 0x0000  VMP 方法记录 #0，长度 0x14
payload + 0x0014  uint32 record_count = 1
payload + 0x0018  加密 opcode 映射表，长度 0x6400
payload + 0x6418  uint32 tail_len = 0x6400
```

对应文件绝对偏移：

```text
方法记录        0x42B880 .. 0x42B893
record_count    0x42B894 .. 0x42B897
映射表密文      0x42B898 .. 0x431C97
tail_len        0x431C98 .. 0x431C9B
```

记录的磁盘格式是变长的：

```c
struct LmMethodRecordDisk {
    uint32_t method_idx;       // +0x00
    uint32_t flags;            // +0x04
    uint32_t code_off;         // +0x08
    uint32_t group;            // +0x0C
    uint32_t extra_u16_count;  // +0x10
    uint16_t extra[extra_u16_count];
};
```

本样本唯一记录为：

```text
method_idx       = 1891
flags            = 0
code_off         = 0x37B0D0
group            = 2
extra_u16_count  = 0
```

### 3.3 记录如何绑定到具体 Java 方法

记录没有保存类名和方法名字符串，而是保存 `method_idx`。真实 SO 使用真实 DEX 头中的 `method_ids_off` 解析：

```text
method_id = dex_base + method_ids_off + method_idx * 8
```

`method_ids[1891]` 的 8 字节内容解析为：

```text
class_idx = 475
proto_idx = 1942
name_idx  = 11063 = 0x2B37
```

再经 `type_ids`、`string_ids`、`proto_ids` 得到：

```text
Lcom/dev/demo/MainActivity;->onCreate(Landroid/os/Bundle;)V
```

`sub_BAC64` 还把 `class_idx=475` 写入运行时记录的 `+0x28`。因此后续入口在 `0x55268` 读取 `[record+0x28]` 时，读到的确实是声明类索引。

## 4. 初始化链：`interface11(2)` 到动态 native 方法

### 4.1 `interface11` 不是 VM 入口

`StubApp.interface11(I)V` 的动态注册表项位于真实 SO `0x17D0B0`：

```text
name      = "interface11"
signature = "(I)V"
fn        = sub_555FC @ 0x555FC
```

`interface11(2)` 的 `2` 是 VMP 分组号。`sub_555FC -> sub_55700` 选择 group 2，并处理该组的受保护方法记录。它只负责初始化/注册，不直接执行 `onCreate`。

### 4.2 运行时记录

磁盘记录被扩展为约 `0x68` 字节的运行时对象。当前已经直接确认的字段为：

```c
struct VmpMethodRecordRuntime {          // 语义命名
    uint32_t method_idx;                 // +0x00 = 1891
    uint32_t flags;                      // +0x04 = 0
    uint32_t code_off;                   // +0x08 = 0x37B0D0
    uint32_t group_or_thunk_slot;        // +0x0C：先为 2，后改为 slot 0
    uint32_t extra_u16_count;            // +0x10 = 0
    /* +0x14..+0x27：附加项相关对象，本样本为空 */
    uint32_t declaring_class_idx;        // +0x28 = 475
    /* 其余为解析期缓存/容器字段 */
};
```

对 `+0x14..+0x27` 和后续缓存字段，数据流存在但本样本 `extra_u16_count=0`，无法仅凭此样本为每个字段赋予稳定的业务名；本文不做猜测。

### 4.3 16 字节索引向量

`sub_BF614` 向全局单例追加 16 字节元素：

```c
struct VmpEntryPair {
    void *dex_object;               // +0x00
    VmpMethodRecordRuntime *record; // +0x08
};
```

同时，它把向量下标写回 `record+0x0C`。所以这个字段有两个阶段：

```text
解析/分组阶段：record+0x0C = group 2
thunk 建立之后：record+0x0C = thunk slot 0
```

### 4.4 每方法 thunk

`sub_BFC30` 计算：

```text
entry_count = (vector_end - vector_begin) / 16
thunk_stride = 0x88
mmap_size = entry_count * 0x88
```

随后调用等价于：

```c
mmap(NULL, mmap_size,
     PROT_READ | PROT_WRITE | PROT_EXEC,   // 7
     MAP_PRIVATE | MAP_ANONYMOUS,          // 0x22
     -1, 0);
```

每个 slot 复制 `0x88` 字节模板，模板源 VA `0x186EE8`，并把模板中的占位目标修补为统一入口 `sub_53584`。

`sub_55700` 解析原方法名和原 JNI 签名，组装新的 `JNINativeMethod`，把 `MainActivity.onCreate(Bundle)` 注册到 slot 0 的 thunk。因此 ART 看见的是 native 方法，真正的 Java 语义由 SO 解释器完成。

## 5. ART 调用 thunk 时到底传了什么

`onCreate` 是实例 native 方法，其 JNI ABI 不是 `jclass`：

```c
void generated_onCreate(JNIEnv *env,
                        jobject mainActivityThis,
                        jobject bundle);
```

AArch64 首三个整型/指针参数为：

```text
X0 = JNIEnv *env
X1 = jobject MainActivity.this
X2 = jobject Bundle
```

thunk 不知道某个具体方法有几个参数、分别是什么类型。为了让一个统一入口处理所有签名，它把原始参数保存成标准 AArch64 `va_list`。

## 6. thunk 的完整参数快照

模板 `0x186EE8` 的关键指令为：

```asm
SUB  SP, SP, #0x110
STP  X28, X30, [SP,#0x100]

MOV  X9, #0xFFFFFF80FFFFFFC8   ; 两条 MOV/MOVK 合成
MOV  X10, SP
ADD  X11, SP, #0x88
ADD  X12, SP, #0x110           ; 调用 thunk 前的原 SP
STR  X9,  [SP,#0xF8]
ADD  X9,  X10, #0x80
ADD  X10, X11, #0x38
STP  X12, X10, [SP,#0xE0]
STR  X9, [SP,#0xF0]

STP  Q0, Q1, [SP,#0x00]
STP  Q2, Q3, [SP,#0x20]
STP  Q4, Q5, [SP,#0x40]
STP  Q6, Q7, [SP,#0x60]
STR  X1,     [SP,#0x88]
STP  X2, X3, [SP,#0x90]
STP  X4, X5, [SP,#0xA0]
STP  X6, X7, [SP,#0xB0]

LDP  Q1, Q0, [SP,#0xE0]
STP  Q1, Q0, [SP,#0xC0]       ; 复制 va_list 到 SP+0xC0

MOV  X8, X0
ADD  X2, SP, #0xC0            ; 第三个新参数：va_list*
MOV  X1, X8                   ; 第二个新参数：JNIEnv*
ADR  X0, thunk+0x6C           ; 第一个新参数：slot 身份地址
LDR  X28, =sub_53584
BLR  X28

FMOV D0, X0                   ; 同时准备浮点返回通道
```

标准 AArch64 `va_list` 的实际内容位于 `SP+0xC0`：

```c
struct AArch64VaList {
    void *stack;       // +0x00 = thunk 调用前的 SP
    void *gr_top;      // +0x08 = 当前 SP + 0xC0
    void *vr_top;      // +0x10 = 当前 SP + 0x80
    int32_t gr_offs;   // +0x18 = -56 = 0xFFFFFFC8
    int32_t vr_offs;   // +0x1C = -128 = 0xFFFFFF80
};
```

其保存区为：

| 区域 | thunk 栈偏移 | 内容 |
|---|---:|---|
| SIMD 参数保存区 | `0x00..0x7F` | `Q0..Q7` |
| 整数参数保存区 | `0x88..0xBF` | `X1..X7` |
| `va_list` | `0xC0..0xDF` | 上述 32 字节描述符 |

`gr_top + gr_offs = SP+0xC0-0x38 = SP+0x88`，恰好指向原 `X1`。第一次整型/引用 `va_arg` 取 `this`，第二次取原 `X2` 的 `Bundle`。这不是自定义 `jvalue[]`，而是标准 AArch64 可变参数布局。

统一入口的真实 ABI 因而是：

```c
uint64_t sub_53584(void *thunk_identity,
                   JNIEnv *env,
                   AArch64VaList *args);
```

## 7. `thunk_identity` 如何反查当前方法

模板传入的 `thunk_identity = thunk_base_of_slot + 0x6C`。`sub_53584` 保存：

```text
X19 = thunk_identity
X20 = JNIEnv*
X21 = va_list*
```

然后：

```text
sub_BF43C()                         -> VMP 全局单例
sub_55310(singleton, identity)      -> {dex_object, record}
sub_535DC                           -> 把 record 保存到 X19
```

`sub_55310` 的 slot 计算是：

```text
slot = (thunk_identity - (thunk_base + 0x6C)) / thunk_stride
     = (thunk_identity - first_identity) / 0x88
```

并验证：

```text
slot < (entry_vector_end - entry_vector_begin) / 16
```

本样本只有一个 VMP 方法，因此 `slot=0`，得到：

```text
dex_object = classes1 对应的 DEX/VMP 对象
record     = method_idx 1891 对应的运行时记录
```

至此，入口无需 ART 额外传 method ID。方法身份来自“被调用的是哪一个 thunk 地址”。

## 8. 从记录构造执行 frame

### 8.1 定位 method_id、proto 和 code_item

入口从 `record+0x00` 取 `method_idx=1891`，从 DEX 头取各索引区偏移，并计算：

```text
method_id_ptr = dex_base + method_ids_off + 1891 * 8
proto_id_ptr  = dex_base + proto_ids_off  + 1942 * 12
code_item_ptr = dex_base + record.code_off
              = dex_base + 0x37B0D0
```

IDA `0x53688..0x536A0` 的数据流为：

```asm
LDR W12, [record,#8]      ; code_off
LDR X9,  [dex_object]     ; dex_base
ADD X23, X9, X12          ; code_item_ptr
```

隐藏 `code_item`：

```c
struct DexCodeItem {
    uint16_t registers_size; // +0x00 = 3
    uint16_t ins_size;       // +0x02 = 2
    uint16_t outs_size;      // +0x04 = 2
    uint16_t tries_size;     // +0x06 = 0
    uint32_t debug_info_off; // +0x08 = 0x2459BE
    uint32_t insns_size;     // +0x0C = 40
    uint16_t insns[40];      // +0x10，已编码
};
```

### 8.2 frame 分配和构造

入口分配 `0x80` 字节并调用 `sub_57758`。该构造函数的字段写入由 `0x57774..0x57828` 直接确认：

```c
struct VmpFrame {                       // 语义命名，大小 0x80
    VmpFrame *parent;                   // +0x00
    VmpFrame *child_or_next;            // +0x08
    void *jni_runtime_wrapper;           // +0x10
    uint32_t register_count;             // +0x18 = registers_size
    uint32_t pad_1c;
    DexCodeItem *code_item;              // +0x20
    uint32_t frame_flags;                // +0x28
    uint32_t pad_2c;
    uint32_t *vreg32;                    // +0x30，register_count*4
    ObjectSlot **vreg_ref;               // +0x38，register_count*8
    uint64_t reserved_40;                // +0x40
    uint8_t decode_seed;                 // +0x48
    uint8_t selector;                    // +0x49
    uint16_t reserved_4a;
    uint32_t method_idx;                 // +0x4C
    OpaqueHelperObject helper_a;          // +0x50，24 字节
    OpaqueHelperObject helper_b;          // +0x68，24 字节
};
```

`sub_57758` 明确执行：

```text
vreg32  = new uint32_t[register_count];  memset 0
vreg_ref= new void*[register_count];     memset 0
```

对本方法分别分配 12 字节和 24 字节。

`helper_a/helper_b` 由 `sub_4DA68` 构造，数据流已确认与 DEX/字符串辅助对象有关；由于无符号且不是本方法参数/指令解码的决定字段，本文保留不透明命名。

### 8.3 对象寄存器不是简单的 `jobject[]`

`sub_55414(frame, vreg_index, jobject)` 负责把 JNI 引用放入虚拟寄存器。IDA 新增证据显示：

```text
frame+0x30 -> uint32 数值视图
frame+0x38 -> 每寄存器一个 8 字节 ObjectSlot* 指针
```

不存在 slot 时，它分配 16 字节对象：

```c
struct ObjectSlot {
    jobject ref;        // +0x00
    uint32_t state;     // +0x08，初始为 1
    uint32_t reserved;  // +0x0C
};
```

并执行：

```text
frame->vreg_ref[index] = ObjectSlot*
frame->vreg32[index]   = low32(jobject)
```

若该寄存器已有同一引用，则复用 slot；特定引用形态还会经 JNI wrapper 虚表 `+0x5B8` 做引用处理。`sub_554D8` 在 frame 销毁时去重并释放这些 slot，同时清理 JNI 引用。这解释了为何 VM 能在 32 位 Dalvik 寄存器语义和 64 位 JNI 引用之间安全转换。

## 9. JNI 参数如何变成 `v1=this, v2=Bundle`

### 9.1 参数基址

入口在 `0x54754..0x54768` 读取：

```asm
LDRH W10, [code_item]      ; registers_size = 3
LDRH W11, [code_item,#2]   ; ins_size = 2
SUB  X19, X10, X11         ; 3 - 2 = 1
SUB  W28, W19, #1
```

按照 DEX 固定规则，输入参数占据最后 `ins_size` 个虚拟寄存器，所以参数基址必为 `v1`。

### 9.2 实例对象

实例方法先从 thunk 构造的 `va_list` 取原 `X1`，再调用：

```text
sub_55414(frame, 1, MainActivity.this)
```

因此 `v1=this`。

### 9.3 Java 形参

入口从 `proto_id` 读取 shorty/参数 type_list，按类型逐项消费 `va_list`：

| DEX 类型 | ABI 消费 | Dalvik slot |
|---|---|---:|
| `L...;` / `[...]` | 一个通用寄存器/栈槽中的 `jobject` | 1 |
| `J` / `D` | 64 位参数 | 2 |
| 其他 primitive | 按 AArch64 可变参数提升规则读取 | 1 |

本方法唯一显式参数为 `Landroid/os/Bundle;`。入口经 JNI wrapper 取得引用后，在 `0x54D34..0x54D44` 计算目标 vreg 并调用 `sub_55414`：

```text
sub_55414(frame, 2, Bundle)
```

所以执行前寄存器状态唯一为：

```text
v0 = 0
v1 = MainActivity.this
v2 = savedInstanceState Bundle
```

## 10. 每方法 key 和全局映射表

### 10.1 frame 中的派生字段

入口 `0x5525C..0x55294` 直接执行：

```text
frame[0x48] = selector
            XOR ins_size
            XOR declaring_class_idx
            XOR registers_size
            XOR method_name_idx

frame[0x49] = selector
frame[0x4C] = method_idx
```

字段来源逐一为：

| 值 | 来源 |
|---|---|
| selector | `sub_5E940()` 返回的配置单例 `+0x28` |
| ins_size=2 | `code_item+0x02` |
| class_idx=475 | `record+0x28` |
| registers_size=3 | `code_item+0x00` |
| name_idx=11063 | `method_ids[1891]+0x04` |
| method_idx=1891 | `record+0x00` |

解释器构造 context 时再执行：

```text
context.key = frame[0x48] XOR 0x2C
```

本方法静态唯一有效值：

```text
selector   = 0x69
table row  = 0x69 % 100 = 5

frame[0x48] low byte
  = 0x69 XOR 0x02 XOR 0xDB XOR 0x03 XOR 0x37
  = 0x84

context.key = 0x84 XOR 0x2C = 0xA8
```

这里参与 XOR 的索引按低 8 位生效，因为目的字段是 `STRB [frame+0x48]`。

配置对象本身由 `sub_5E940` 的惰性单例提供，SO 中还能静态看到 APK `PackageInfo.signatures`/`android.content.pm.Signature` 的读取链。当前样本对 `selector=0x69` 的确认依赖完整方法结构约束，而不是已经为配置单例所有上游写入分支逐条命名。因此可确认“读取位置和实际值”，但不把 `0x69` 简化声称为某一个单独证书字节。

### 10.2 全局 16 字节表密钥

映射表不是使用硬编码 key。key 从壳 DEX 配置区派生：

```text
map_off = u32(shellDex + 0x34)
map_count = u32(shellDex + map_off)
logical_end = align4(map_off + 4 + map_count * 12)
meta_off = logical_end + 12
```

从 `meta_off` 起的副本先 XOR `0xC6`，扫描配置记录：

```c
struct ConfigRecord {
    uint32_t tag;       // 目标记录 tag = 0x00002B10
    uint32_t key_len;
    uint32_t enc_len;
    uint8_t key[key_len];
    uint8_t value[decoded_value_len];
};
```

取最后一条完整记录末尾作为 `rawConfig` 长度；真正传给 `makeKey` 的是壳 DEX 中对应范围的原始字节。`makeKey` 初始 `seed=222`，核心过程为：

```text
out[16] = 0
rolling = 2

for i in 0..len-1:
    b = input[i]
    rolling = (rolling * 31 + b) & 0xFF
    out[i % 16] = b

acc = 2 * len
for i in 0..len-1:
    b = input[i]
    mix = (b XOR i XOR ((acc * 5) & 0xFF)) & 0xFF
    idx = i % 16
    old = out[idx]
    low  = (old & 0x0F) XOR rolling
    high = ((old >> 4) & 0x0F) XOR rolling
    out[idx] = (rolling XOR seed XOR (low OR high)) & 0xFF
    seed = seed XOR mix XOR (acc + rolling + len)
    acc++
```

本样本派生结果为：

```text
5c25232a213c2032040d051e7a2b5739
```

这个十六进制值只是验证结果；静态脚本按上述数据来路计算它，没有把它作为输入常量。

### 10.3 0x6400 映射表解密

先执行标准 RC4 KSA：

```text
S = [0..255]
j = 0
for i=0..255:
    j = (j + S[i] + key[i % 16]) & 0xFF
    swap(S[i], S[j])
```

PRGA 是壳修改版：

```text
i = 3
j = 5
for each byte n:
    i = (i + 2) & 0xFF
    j = (j + S[i] + 1) & 0xFF
    swap(S[i], S[j])
    output[n] = input[n] XOR S[(S[i] + S[j]) & 0xFF]
```

解密后长度仍为：

```text
0x6400 = 100 rows * 256 bytes
```

运行时表指针保存在 DEX/VMP 对象 `+0x150`，行数保存在 `+0x158`。`sub_7DF0C` 在配置 mode 为 3 时使用：

```text
mappedOpcode = table[(selector % row_count) * 256 + decodedLowByte]
```

本方法即第 5 行。

## 11. 解释器上下文和取指循环

### 11.1 `sub_61900` 的三个参数

入口在 `0x54E00` 调用：

```asm
ADD X0, SP, #arg_68   ; JNI/runtime wrapper
MOV X1, X22           ; dex_object
MOV X2, X23           ; VmpFrame*
BL  sub_61900
```

因此可命名为：

```c
uint64_t sub_61900(void *jni_runtime_wrapper,
                   void *dex_object,
                   VmpFrame *frame);
```

IDA 把它切成大量不连续基本块，是控制流平坦化的结果，不代表存在多个解释器。

### 11.2 代码起点

`0x62030..0x6203C`：

```asm
LDR X8, [frame,#0x20]   ; code_item
ADD X8, X8, #0x10      ; &code_item->insns[0]
STUR X8, [X29,#-0x78]  ; code_start
```

本样本：

```text
code_start = dex_base + 0x37B0D0 + 0x10
           = dex_base + 0x37B0E0
```

### 11.3 0x20 字节取指 context

`0x7DD94..0x7DDC4` 分配并写入：

```c
struct DecodeContext {
    uint8_t *pc;             // +0x00，初始为 code_start
    uint8_t key;             // +0x08，frame[0x48] XOR 0x2C = 0xA8
    uint8_t reserved[7];
    void *dex_vmp_object;    // +0x10，含 +0x150 表指针、+0x158 行数
    uint32_t execution_tag;  // +0x18，由 W24 写入
    uint32_t reserved_1c;
};
```

`execution_tag` 的写入值来自解释器平坦化流程中的 `W24`；它与 `frame+0x4C` 的 method_idx 进入同一数据流，但并非 `sub_7DF0C` 选择映射行的直接来源。映射行直接读取配置单例 `+0x28`。因此本文不把 `context+0x18` 错命名为 selector。

解释器还分配一个 `0x18` 字节运行状态对象；已确认：

```text
+0x00 = JNI/runtime wrapper
+0x10 = 状态字节，初始 0
```

其余字段由不同 handler 共用，保留不透明命名。

### 11.4 主循环

`0x62118..0x62164` 的直接语义为：

```c
for (;;) {
    uint8_t *instruction_pc = ctx->pc;
    uint16_t decoded_unit = loc_8B52C(ctx, 0);
    uint8_t vm_opcode = sub_7DF0C(ctx, decoded_unit & 0xFF);

    if (vm_opcode < 0x82)
        goto compact_handler_bank;
    else
        goto extended_handler_bank;

    pc_index = (instruction_pc - code_start) >> 1;
    selected_handler();
}
```

真实指令：

```asm
LDR  X19, [X23]          ; instruction_pc
MOV  X0, X23
MOV  X1, XZR
BL   loc_8B52C           ; 解一个 16-bit unit
MOV  W26, W0
MOV  X0, X23
MOV  W1, W26
BL   sub_7DF0C           ; 映射低 8 位为 VM opcode
CMP  W0, #0x82           ; 选择两组 handler 调度路径
...
SUB  X9, X19, code_start
LSR  X27, X9, #1         ; 当前 code-unit PC
BR   handler
```

`0x82` 是两组 handler 调度路径的分界，不是合法 opcode 的上限；本方法中的 `9B`、`A6`、`DA` 等均走扩展路径。handler 自己决定本条指令长度、对后续 unit 使用哪种操作数解码器，并更新 `ctx->pc` 后回到共同调度点。

## 12. code-unit 的三套解码语义

本配置 `fvp=1`。每次读取原始小端 `uint16 raw`，使用 `key=0xA8`。

### 12.1 opcode unit：`loc_8B52C`

```text
lo = raw & 0xFF
hi = raw >> 8

hd = hi - key
ld = lo - key

h = (hd & 0xFF) XOR ((hd & 0x10) == 0 ? 0xE2 : 0xE7)
l = (ld & 0xFF) XOR ((ld & 0x10) == 0 ? 0xE2 : 0xE7)

decoded = ((h XOR key) << 8) | (l XOR key)
```

通常：

```text
decoded high byte -> 紧凑寄存器/格式字段
decoded low byte  -> 送入第 5 行映射表，得到 VM opcode
```

### 12.2 普通操作数 unit：`loc_8B26C`

结构相同，但判定位和常量改为：

```text
mask = 0x20
false_constant = 0xD2
true_constant  = 0xD7
```

即：

```text
h = (hd & 0xFF) XOR ((hd & 0x20) == 0 ? 0xD2 : 0xD7)
l = (ld & 0xFF) XOR ((ld & 0x20) == 0 ? 0xD2 : 0xD7)
operand = ((h XOR key) << 8) | (l XOR key)
```

### 12.3 引用索引 unit：`sub_8AD60` 正常分支

method/field/type 等引用索引使用第三组：

```text
mask = 0x40
false_constant = 0xB2
true_constant  = 0xB7
```

```text
h = (hd & 0xFF) XOR ((hd & 0x40) == 0 ? 0xB2 : 0xB7)
l = (ld & 0xFF) XOR ((ld & 0x40) == 0 ? 0xB2 : 0xB7)
index = ((h XOR key) << 8) | (l XOR key)
```

三套函数不是重复加密：它们让同一段密文必须由当前 handler 按“opcode、普通操作数、DEX 引用”语义读取。静态还原时如果把所有 unit 都走同一函数，会得到看似随机但偶尔落在合法范围的假结果。

## 13. 本样本 `onCreate` 的实际 VM 执行

隐藏指令密文位于文件 `0x37B0E0`，80 字节：

```text
cbf29c0fc2c2e2121a26e3c2c2f0f224f612c620e3c2c2f0fd24f612c020e3c2
c3f0eff08e2721050e24c2f0fc24f612c020e3c2c3f0eff08f2721050f24a2f2
4d264812ca20b2c2f612b225c0c297f2
```

按上述 key、三套 unit 解码器、第 5 行 opcode 表和 handler 长度执行后，得到 18 条真实语义：

| PC | VM opcode | handler/核心 | 真实执行语义 |
|---:|---:|---|---|
| 0 | `9B` | `0x67744 -> sub_7F068` | `invoke-static StubApp.mark()` |
| 3 | `DA` | `0x68490 -> sub_7F068` | `invoke-super Activity.onCreate(v1,v2)` |
| 6 | `A6` | `0x6531C -> sub_7ECA4` | 读取 `R.layout.activity_main` 到 `v2` |
| 8 | `66` | `0x666F8/0x66730 -> sub_7F068` | `v1.setContentView(v2)` |
| 11 | `A6` | `sub_7ECA4` | 读取 `R.id.editTextInput` 到 `v2` |
| 13 | `66` | `sub_7F068` | `v1.findViewById(v2)` |
| 16 | `17` | `0x6315C` | pending object result -> `v2` |
| 17 | `4A` | `0x65FD8` | `check-cast v2, EditText` |
| 19 | `8E` | `0x65CE4` | `v1.editTextInput = v2` |
| 21 | `A6` | `sub_7ECA4` | 读取 `R.id.buttonTest` 到 `v2` |
| 23 | `66` | `sub_7F068` | `v1.findViewById(v2)` |
| 26 | `17` | `0x6315C` | pending object result -> `v2` |
| 27 | `4A` | `0x65FD8` | `check-cast v2, Button` |
| 29 | `8E` | `0x65CE4` | `v1.buttonTest = v2` |
| 31 | `D3` | `0x6553C` | new `MainActivity$1` -> `v0` |
| 33 | `31` | `0x6760C -> sub_7F068` | 调用 `$1.<init>(v0,v1)` |
| 36 | `66` | `sub_7F068` | `v2.setOnClickListener(v0)` |
| 39 | `59` | `0x7DC40/0x7DE54` | `return-void` |

引用索引也全部来自真实 DEX，而不是人工补写：

```text
method 6283 -> StubApp.mark()V
method 269  -> Activity.onCreate(Bundle)V
method 1892 -> MainActivity.setContentView(I)V 的继承解析目标
method 1890 -> MainActivity.findViewById(I)View 的继承解析目标
method 1885 -> MainActivity$1.<init>(MainActivity)V
method 624  -> Button.setOnClickListener(View.OnClickListener)V

field 816 -> R.layout.activity_main
field 815 -> R.id.editTextInput
field 814 -> R.id.buttonTest
field 793 -> MainActivity.editTextInput
field 792 -> MainActivity.buttonTest

type 153 -> android.widget.EditText
type 152 -> android.widget.Button
type 474 -> MainActivity$1
```

## 14. handler 如何把 VM 指令变成真实 Java/Android 行为

### 14.1 invoke

多个 VM invoke opcode 最终共用 `sub_7F068`。opcode 决定调用类别，例如 static、direct、super、virtual 及返回类型路径。核心数据链为：

```text
解码 method_idx
  -> dex method_ids[method_idx]
  -> class_idx / proto_idx / name_idx
  -> type_ids/string_ids/proto_ids 生成类名、方法名、签名
  -> 从 VmpFrame 的 vreg32/vreg_ref 收集参数
  -> 构造 JNI 参数
  -> 通过 JNIEnv wrapper 调用对应的 CallStatic/CallVirtual/CallNonvirtual 路径
  -> 按返回描述符保存 pending result
```

`invoke-super Activity.onCreate` 不能用普通 virtual 调用，否则会再次分派回 `MainActivity.onCreate` 形成递归。VM opcode `DA` 进入 super/nonvirtual 路径，静态 handler 分支与其方法解析结果一致。

第一条 `invoke-static StubApp.mark()` 同样由 invoke handler 解析 `method_idx=6283` 后执行。`mark` 自身的静态分析已确认是壳侧计数/遥测标记，不参与本方法 code-unit 解码。

### 14.2 move-result

invoke 不直接把对象写入目标 vreg，而是保存 pending result。VM opcode `17` 的 handler `0x6315C` 再调用 `sub_55414`，把对象引用写入指定寄存器。本方法两次都写 `v2`。

### 14.3 field、type 和 new-instance

这些 handler 均用真实 DEX 索引解析：

```text
sget        -> field_id -> declaring type/name/type -> JNI static field
iput-object -> field_id -> JNI instance field，object=v1，value=v2
check-cast  -> type_id  -> JNI 类型检查/引用处理
new-instance-> type_id  -> 分配对象，写 ObjectSlot
```

因此解释器执行的是 DEX 语义的 JNI 实现，而不是在 SO 中为这个 demo 手写了一套 `onCreate`。

## 15. 返回值和资源清理

`sub_61900` 返回后，入口在 `0x54E10` 保存通用结果，并调用 `sub_554D8` 销毁 frame：

```text
释放 vreg32
遍历并去重 ObjectSlot*
按 JNI wrapper 规则清理引用
释放 vreg_ref
清理两个 helper object
解除 parent/child 链
```

统一入口在 `0x54F70` 把结果合成 64 位 X0：

```asm
MOV W0, W21
BFI X0, X20, #32, #32
RET
```

回到 thunk 后：

```asm
FMOV D0, X0
RET
```

`FMOV D0,X0` 不会破坏 X0，所以 thunk 同时准备：

```text
X0：整数、boolean、引用、long 等通用返回通道
D0：float/double 返回通道
```

对 `onCreate(Bundle)V`，return handler 产生 void/零结果，最终直接返回 ART。

## 16. 一条完整的本样本调用链

```text
[应用初始化]
StubApp.interface11(2)
  sub_555FC
    sub_55700(group=2)
      取 VMP record(method_idx=1891, code_off=0x37B0D0)
      sub_BF614: 追加 {dex_object, record}
      sub_BFC30: mmap RWX，复制 slot0 thunk
      RegisterNatives(MainActivity,
                      "onCreate",
                      "(Landroid/os/Bundle;)V",
                      thunk_slot0)

[Activity 启动]
ART/JNI 调用 thunk_slot0
  X0=JNIEnv*
  X1=MainActivity this
  X2=Bundle

thunk_slot0 @ template 0x186EE8
  保存 Q0..Q7、X1..X7
  构造 AArch64 va_list(gr_offs=-56, vr_offs=-128)
  X0=slot0+0x6C
  X1=JNIEnv*
  X2=&va_list
  BL sub_53584

sub_53584
  sub_BF43C -> singleton
  sub_55310(identity) -> {dex_object, record1891}
  method_ids[1891] -> MainActivity.onCreate(Bundle)V
  code_item = dex_base+0x37B0D0
  new VmpFrame(register_count=3, code_item)
  va_arg -> MainActivity this -> sub_55414(frame,1,this)
  解析 proto 1942
  va_arg -> Bundle -> sub_55414(frame,2,bundle)
  selector=0x69
  frame.decode_seed=0x84
  frame.method_idx=1891
  sub_61900(jni_wrapper,dex_object,frame)

sub_61900
  code_start=dex_base+0x37B0E0
  DecodeContext.pc=code_start
  DecodeContext.key=0xA8
  循环：
    loc_8B52C 解 opcode unit
    sub_7DF0C 用 row5 映射 VM opcode
    handler 用 loc_8B26C/sub_8AD60 解操作数/引用
    handler 读写 v0/v1/v2，并通过 JNI 执行语义
  依次执行 18 条指令
  return-void

sub_53584
  sub_554D8(frame)
  X0=0

thunk_slot0
  D0=X0
  RET -> ART
```

## 17. 为什么这条链不是对 `onCreate` 的猜测

静态恢复结果同时满足以下独立约束：

1. 记录 `method_idx=1891` 唯一解析为目标 `onCreate(Bundle)V`。
2. `registers=3, ins=2` 唯一决定输入是 `v1,v2`。
3. thunk 的 `va_list` 指向原 X1/X2，和 `v1/v2` 写入函数一致。
4. selector `0x69`、key `0xA8` 后，全部 40 个 code unit 恰好分成 18 条完整指令。
5. 每个寄存器都小于 3。
6. 每个 method/field/type index 都在真实 DEX 范围内。
7. 每个 invoke 的参数个数、对象/primitive 类型与 proto 完全匹配。
8. PC 从 0 精确结束在 40，没有剩余或越界。
9. 还原为标准 Dalvik 后，DEX checksum/signature 正常，JADX 能完整反编译。

任意错误 selector、错误 key 或错误解码器组合都会迅速造成非法 opcode、寄存器越界、索引越界、invoke 原型不匹配或 PC 无法精确终止。

## 18. 对其他 VMP 方法复用时需要替换的数据

算法主体无需改变。对其他记录只需从文件重新取：

```text
record.method_idx
record.code_off
method_id.class_idx/proto_idx/name_idx
code_item.registers_size/ins_size/insns_size
配置 singleton 的 selector
壳 DEX rawConfig 派生的 16 字节全局 key
lm 尾部解密得到的 100×256 表
目标方法的密文 code units
```

然后执行同一流程：

```text
派生 context.key
选择 table row
按 handler 语义选择 unit 解码器
解析 DEX 引用
沿 PC 恢复或解释
```

不能跨 APK 硬编码 `0x31`、`0x69`、`0xA8`、16 字节 key、method_idx 或 code_off；它们都应从各自样本的 DEX/配置/记录计算。

## 19. 本次新增和既有静态证据文件

主要证据位于：

```text
temp/ida_jni_thunk.txt
temp/ida_vmp_record_lifecycle.txt
temp/ida_vmp_entry_helpers.txt
temp/ida_vmp_frame_config.txt
temp/ida_vmp_fetch_and_selector.txt
temp/ida_vmp_operand_decoders.txt
temp/ida_vmp_dispatch_tables.txt
temp/ida_vmp_opcode_handlers.txt
temp/ida_vmp_semantic_map.txt
temp/ida_vmp_oncreate_windows.txt
temp/parse_vmp_records.php
temp/analyze_vmp_table.php
php/onCreate还原.php
```

`temp/ida_vmp_entry_helpers.txt` 是本轮新增的 IDA 批处理证据，重点确认了 `sub_55414` 的双寄存器数组/ObjectSlot 结构、`sub_57758` 的 frame 布局、`sub_61900` 的三个入口参数和 `sub_7DF0C` 的映射表访问方式。
