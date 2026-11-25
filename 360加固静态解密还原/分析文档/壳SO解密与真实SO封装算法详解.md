# 壳 SO 解密与真实 SO 封装算法详解

## 1. 文档范围

本文记录 `demo.apk` 中 AArch64 壳文件 `assets/libjiagu_a64.so` 如何静态还原出其内嵌真实 SO。所有结论均来自文件结构、交叉引用、反汇编及算法重放，没有运行目标 SO，也没有依赖设备内存、Frida、Unidbg 或任何动态 dump。

对应的可执行静态还原代码位于：

```text
temp/RestoreRealElf.java
```

当前样本的最终产物为：

```text
temp/real_elf_container.bin   解密、解压后的私有 ELF 容器
temp/real_libjiagu.so         回填程序头后的真实 AArch64 ELF
```

本文同时描述解密流程和其完全对称的加密/封装逆过程。需要区分：

- “样本固定值”：只保证对本次 `demo.apk` 成立，例如偏移和长度。
- “算法规则”：来自代码语义，可以用于同版本、同结构样本。
- “实现缺陷相关值”：例如 PRGA 初始 `i/j`，它不是正常配置字段，其他构建版本可能不同，必须重新验证。

---

## 2. 总体数据流

真实 SO 并不是直接以 ELF 文件头开始存放在壳 SO 中。完整层次如下：

```text
libjiagu_a64.so
│
├─ 主密文区：0x62340，长度 0xBB0D0
│    │
│    └─ 魔改 RC4/PRGA 异或解密
│         │
│         ├─ u32_le：解压后容器长度 0x1AA8E9
│         └─ zlib 数据：以 78 9C 开始
│              │
│              └─ zlib 解压
│                   │
│                   └─ 私有 ELF 容器
│                        ├─ 1 字节 XOR 掩码
│                        ├─ 加密的 Elf64_Phdr 表
│                        ├─ 私有元数据块 1
│                        ├─ 私有元数据块 2
│                        ├─ 私有元数据块 3
│                        └─ 原始 ELF 文件主体
│
└─ 密钥配置区：0x11D410，长度 0x426
     └─ 奇偶校验位派生出 10 字节流密码密钥
```

简化公式：

```text
K       = DeriveKey(config)
S       = KSA(K)
plain   = cipher XOR ModifiedPRGA(S, i0, j0)
size    = LE32(plain[0:4])
container = zlib_inflate(plain[4:])
elf     = RestorePrivateElfContainer(container)
```

本样本最终求得：

```text
K  = 76 56 57 34 23 91 23 53 56 74
i0 = 03
j0 = 05
```

密钥按可显示字符表示为：

```text
vVW4#\x91#SVt
```

---

## 3. 主密文区是如何定位的

### 3.1 外层加载入口

AArch64 壳 SO 的 `JNI_OnLoad` 位于虚拟地址 `0x11FAC`。它本身是解释器包装入口，调用形式可概括为：

```c
interpreter(bytecode_at_0x50758, 2988, context_at_0x661C0, ...);
```

解释器流程最终进入明文加载函数 `0x11430`。该函数构造真实 ELF 的数据描述符和解密器对象。

关键指令位于 `0x11498` 附近：

```asm
adrp x8, 0x66000
add  x8, x8, 0x340        ; x8 = 0x66340，主密文虚拟地址

mov  w9, 0xB0D0
movk w9, 0xB, lsl 16      ; w9 = 0xBB0D0，主密文长度

stp  x8, x9, [sp, 0x48]   ; 保存 {cipher_pointer, cipher_length}
```

配置区设置位于 `0x114F4` 附近：

```asm
adrp x1, 0x121000
add  x1, x1, 0x410        ; x1 = 0x121410，配置虚拟地址
mov  w2, 0x426            ; 配置长度
bl   0xF660               ; 保存 config_pointer/config_length
```

然后：

```asm
add x0, sp, 0x48          ; 密文描述符
add x1, sp, 0x10          ; 解密器对象
bl  0xCBAC                ; 解密并交给私有 ELF 加载器
```

### 3.2 VA 到文件偏移的换算

壳 SO 的第二个 `PT_LOAD` 为：

| 字段 | 值 |
|---|---:|
| `p_offset` | `0x5FCD0` |
| `p_vaddr` | `0x63CD0` |
| `p_filesz` | `0xBDB66` |
| 权限 | `RW-` |

因此这一段的虚拟地址与文件偏移固定相差：

```text
p_vaddr - p_offset = 0x63CD0 - 0x5FCD0 = 0x4000
```

换算公式：

```text
file_offset = virtual_address - 0x4000
```

所以：

```text
主密文文件偏移 = 0x66340  - 0x4000 = 0x62340
配置文件偏移   = 0x121410 - 0x4000 = 0x11D410
```

边界关系还提供了很强的静态校验：

```text
0x62340 + 0xBB0D0 = 0x11D410
```

即配置区紧跟在主密文区之后，中间没有空隙。

### 3.3 不应混淆的另一套解密器

外层壳中还存在固定密钥 `76 56 57 34 23 91 23 53 56 74` 的 `DynCryptor::__arm_c_0`。它主要服务于其他二级数据，而主 ELF 加载路径实际通过配置型 `__arm_c_1::__arm_c_0`。

两者最后得到相同的 10 字节密钥，但主 ELF 路径必须经过 `0x426` 字节配置的解析和密钥派生，不能仅凭看到固定常量就跳过配置结构。

---

## 4. 配置区结构与数据来源

### 4.1 样本位置

```text
壳 SO 文件：temp/packed/assets/libjiagu_a64.so
文件偏移：  0x11D410
长度：      0x426
```

开头数据：

```text
42 4D 26 04 00 00 0A 00 00 00 36 00 00 00
28 00 00 00 12 00 00 00 12 00 00 00 01 00
18 00 00 00 00 00 F0 03 00 00 C4 0E 00 00
C4 0E 00 00 00 00 00 00 00 00 ...
```

### 4.2 外层头

配置解析函数的 x86_64 同源实现位于 `0x8060`，AArch64 同源实现位于 `0xF6AC` 附近。按代码实际访问方式，可定义：

```c
struct CryptConfigHeader {
    uint8_t  magic[2];       // 42 4D，即 "BM"
    uint32_t total_size;     // 0x426
    int16_t  key_count;      // 10
    uint16_t flag;           // 0
    uint32_t body_offset;    // 样本为 0x36；同时等于最终 key-source 的配置偏移
    uint8_t  body[];         // 从配置偏移 14 开始复制
};
```

其中真正被密钥解析器使用的核心字段是：

```text
key_count = int16_le(config + 6)
flag      = uint16_le(config + 8)
body      = config + 14
```

`total_size` 和 `body_offset` 也与样本布局吻合，但密钥派生函数主要依靠后续 body 内字段计算来源地址。

### 4.3 body 内部索引字段

解析器读取：

```text
bits          = int16_le(body + 14)
tableOverride = uint32_le(body + 32)
```

表项数量的代码语义为：

```text
if bits > 8:
    tableCount = 0
else:
    tableCount = 1 << bits
    if tableOverride != 0:
        tableCount = tableOverride
```

然后计算密钥编码区：

```text
keySource = body + 40 + tableCount * 16
```

本样本：

```text
bits       = 24
tableCount = 0                 // bits > 8
keySource  = body + 40
           = config + 14 + 40
           = config + 0x36
```

这也解释了外层头偏移 `0x0A` 处出现的 `0x36`。

### 4.4 输出密钥长度

代码逻辑：

```text
if key_count == 0:
    keyLength = 0
else if flag == 0:
    keyLength = key_count
else:
    keyLength = key_count - 1
```

本样本：

```text
key_count = 10
flag      = 0
keyLength = 10
```

---

## 5. 10 字节密钥派生算法

### 5.1 每个输出字节使用八个输入字节

配置没有直接保存最终密钥，而是用 80 个源字节编码 10 个输出字节：

```text
10 output bytes × 8 source bytes/output = 80 source bytes
```

对每个源字节 `x`，只取偶数位 `0、2、4、6` 的异或奇偶性：

```text
parity(x) = bit0(x) XOR bit2(x) XOR bit4(x) XOR bit6(x)
```

等价代码：

```c
parity = ((x >> 0) ^ (x >> 2) ^ (x >> 4) ^ (x >> 6)) & 1;
```

连续八个源字节分别生成输出字节的 bit7 到 bit0：

```text
source[0] -> output bit7
source[1] -> output bit6
source[2] -> output bit5
source[3] -> output bit4
source[4] -> output bit3
source[5] -> output bit2
source[6] -> output bit1
source[7] -> output bit0
```

伪代码：

```text
for n in 0 .. keyLength-1:
    value = 0
    for bit in 7 downTo 0:
        x = *keySource++
        p = (x ^ (x >> 2) ^ (x >> 4) ^ (x >> 6)) & 1
        value |= p << bit
    key[n] = value
```

### 5.2 本样本结果

```text
76 56 57 34 23 91 23 53 56 74
```

该结果可由配置独立派生，也与壳中另一固定密钥解密器的常量交叉验证。

---

## 6. S 盒初始化：标准 RC4 KSA

初始化 256 字节状态：

```text
S[x] = x, x = 0..255
j = 0
```

KSA：

```text
for i in 0 .. 255:
    j = (j + S[i] + key[i mod keyLength]) mod 256
    swap(S[i], S[j])
```

对应的 x86_64 明文同源函数位于 `0x7960`，包装器位于 `0x7AA0`。AArch64 版本使用相同语义。

注意：KSA 只明确写入 `S[0..255]`，没有初始化紧随其后的两个 PRGA 状态字节。

可将完整状态理解为：

```c
struct ModifiedRc4State {
    uint8_t S[256];
    uint8_t i;       // offset 0x100
    uint8_t j;       // offset 0x101
};
```

---

## 7. 魔改 PRGA 与关键的 i/j 初值

### 7.1 PRGA 不是标准 RC4

标准 RC4 通常使用：

```text
i = i + 1
j = j + S[i]
```

本壳改成：

```text
i = (i + 2) mod 256
j = (j + S[i] + 1) mod 256
swap(S[i], S[j])
K = S[(S[i] + S[j]) mod 256]
data[n] = data[n] XOR K
```

完整伪代码：

```text
for n in 0 .. dataLength-1:
    i = (i + 2) & 0xFF
    j = (j + S[i] + 1) & 0xFF
    swap(S[i], S[j])
    streamByte = S[(S[i] + S[j]) & 0xFF]
    data[n] ^= streamByte
```

x86_64 明文同源函数位于 `0x7B40`，包装器位于 `0x7AF0`。指令中能直接看到状态偏移：

```text
state + 0x100 = i
state + 0x101 = j
```

### 7.2 为什么从 0/0 开始会失败

KSA 只初始化了 S 盒，没有可靠清零 `state[0x100]` 和 `state[0x101]`。配置型解密函数又处在私有解释器调用环境中，因此这两个字节继承了解释器帧对应位置的值。

若错误假设：

```text
i0 = 0
j0 = 0
```

虽然密钥和 S 盒都正确，解出的前四字节仍会成为不合理长度，后面也不是合法 zlib 头。

### 7.3 纯静态求解 i0/j0

`i0/j0` 各一字节，搜索空间只有：

```text
256 × 256 = 65536
```

不需要动态调试，可以利用明文格式约束求唯一解。

对每个候选状态，只生成前六个流字节并检查：

1. 解密后前四字节是合理的解压长度。
2. 第 5 字节为 zlib CMF `0x78`。
3. `(CMF << 8 | FLG) % 31 == 0`。
4. 通过前置检查后，再解密整个密文并执行完整 zlib 解压。
5. 实际解压长度必须等于前四字节声明值。

本样本唯一通过全部约束的状态是：

```text
i0 = 0x03
j0 = 0x05
```

该值应视为本构建的解释器状态结果，而不是配置文件中稳定存在的密钥字段。对其他壳版本应重新搜索，不能盲目硬编码。

---

## 8. 主密文解密后的压缩信封

### 8.1 密文范围

```text
cipherOffset = 0x62340
cipherLength = 0xBB0D0
```

密文起始字节：

```text
53 79 7F BF A5 A0 33 14 7A 92 ...
```

### 8.2 解密过程

```text
encrypted = shellSo[0x62340 : 0x62340 + 0xBB0D0]
stream    = ModifiedPRGA(KSA(key), 0x03, 0x05, 0xBB0D0)
plain[n]  = encrypted[n] XOR stream[n]
```

解密后的信封布局：

```c
struct CompressedEnvelope {
    uint32_t uncompressed_size_le;
    uint8_t  zlib_stream[];
};
```

本样本：

```text
uncompressed_size = 0x1AA8E9
zlib header       = 78 9C
```

因此：

```text
container = zlib.inflate(plain[4:])
len(container) 必须等于 0x1AA8E9
```

容器 SHA-256：

```text
167A6E880791E7F619565F350F0A00431AD8FF73A8058C1E650D9E3594F50B23
```

---

## 9. 私有 ELF 容器结构

### 9.1 通用布局

解压结果不是可以直接交给系统链接器的普通 ELF，而是壳加载器使用的私有容器：

```c
struct PrivateElfContainer {
    uint8_t xor_mask;

    uint32_t phdr_size;
    uint8_t  phdr_xored[phdr_size];

    uint32_t metadata1_size;
    uint8_t  metadata1_xored[metadata1_size];

    uint32_t metadata2_size;
    uint8_t  metadata2_xored[metadata2_size];

    uint32_t metadata3_size;
    uint8_t  metadata3_xored[metadata3_size];

    uint8_t  raw_elf[];
};
```

所有整数均为小端。四个独立块都逐字节异或同一个 `xor_mask`：

```text
decodedBlock[n] = encodedBlock[n] XOR xor_mask
```

原始 ELF 主体 `raw_elf` 不做这一层 XOR。

### 9.2 本样本的实际值

```text
xor_mask      = 0x5C
phdr_size     = 0x150
metadata1     = 0x18A8
metadata2     = 0x24B70
metadata3     = 0x1B0
rawElfOffset  = 0x26729
rawElfLength  = 0x1841C0
```

偏移验证：

```text
rawElfOffset
= 1                         // mask
 + 4 + 0x150               // phdr length + phdr
 + 4 + 0x18A8              // metadata1
 + 4 + 0x24B70             // metadata2
 + 4 + 0x1B0               // metadata3
= 0x26729
```

并且：

```text
0x26729 + 0x1841C0 = 0x1AA8E9
```

恰好等于解压后的容器总长度。

### 9.3 程序头块

```text
phdr_size = 0x150 = 336
Elf64_Phdr size = 56
336 / 56 = 6
```

所以第一块正好是六个 `Elf64_Phdr`。解码方式：

```text
phdr[k] = phdr_xored[k] XOR 0x5C
```

恢复出的程序头：

| # | 类型 | Flags | File offset | VA | File size | Memory size | Align |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | `PT_LOAD` | `R-X` | `0x0` | `0x0` | `0x175D40` | `0x175D40` | `0x4000` |
| 1 | `PT_LOAD` | `RW-` | `0x1762B0` | `0x17A2B0` | `0xD8B0` | `0xEB58` | `0x4000` |
| 2 | `PT_DYNAMIC` | `RW-` | `0x1782B0` | `0x17C2B0` | `0x1F0` | `0x1F0` | `0x8` |
| 3 | `PT_GNU_EH_FRAME` | `R--` | `0x15AF8C` | `0x15AF8C` | `0x3D84` | `0x3D84` | `0x4` |
| 4 | `PT_GNU_STACK` | `RW-` | `0x0` | `0x0` | `0` | `0` | `0x10` |
| 5 | `PT_GNU_RELRO` | `R--` | `0x1762B0` | `0x17A2B0` | `0x2D50` | `0x2D50` | `0x1` |

### 9.4 三个私有元数据块

加载器函数 `0xD8C4` 解出程序头和三个元数据块，并将它们分别保存到内部对象偏移 `0x80、0x88、0x90`。原始 ELF 数据起点保存到对象偏移 `0x98`。

从长度和数据形态可观察到：

```text
metadata1: 0x18A8 / 24 = 263 个 24 字节记录
metadata2: 0x24B70 / 24 = 6266 个 24 字节记录
metadata3: 0x1B0 / 16 = 27 个 16 字节记录
```

前两个块呈现 `Elf64_Rela` 风格的三元组形态，用于壳的私有重定位阶段；第三块是加载/初始化相关的较小记录表。壳没有依赖标准 `PT_DYNAMIC` 中的完整重定位描述，而是由 `DBAC/DCF8` 等私有处理函数消费这些块。

这也是为什么恢复后的真实 ELF 代码可以正确反汇编，但普通工具不能像处理常规未加固 SO 一样完整列出导入和重定位。

---

## 10. 真实 ELF 的重组方法

### 10.1 原始 ELF 主体已经带有 ELF 头

容器 `raw_elf` 起点为：

```text
7F 45 4C 46 02 01 01 00 ...
```

其 ELF 头包含：

```text
Class       ELF64
Endian      Little endian
Machine     AArch64 (0xB7)
Type        ET_DYN
Entry       0x2FA10
e_phoff     0x40
e_phentsize 56
e_phnum     6
e_shoff     0x183C80
```

但是原始主体中 `e_phoff=0x40` 对应的程序头区域被破坏/替换，真实程序头被单独保存在容器第一块。

### 10.2 回填程序头

恢复算法：

```text
elf = copy(raw_elf)

assert elf[0:4] == 7F 45 4C 46
assert e_phentsize == 56
assert e_phnum * e_phentsize == phdr_size
assert e_phoff + phdr_size <= len(elf)

elf[e_phoff : e_phoff + phdr_size] = decoded_phdr
```

本样本实际回填：

```text
elf[0x40 : 0x40 + 0x150] = decoded_phdr
```

### 10.3 为什么不直接把整个容器当 ELF

容器开头是：

```text
5C 50 01 00 00 ...
```

其中 `0x5C` 是掩码，`0x150` 是程序头块长度。ELF 魔数位于 `rawElfOffset=0x26729`，因此直接将容器交给 ELF 工具一定失败。

### 10.4 节表和动态表的状态

真实主体的节表区域被清零，标准动态表区域被填充为 `0xFF`。这是封装策略的一部分：

- 系统/私有加载逻辑主要依据程序头映射段。
- 私有元数据块替代标准重定位信息。
- 节表不是 ELF 运行所必需的数据，壳将其破坏以妨碍静态工具。

因此，`real_libjiagu.so` 是真实代码载荷及其正确映射结构，但不是重新生成了完整符号、节名和标准动态链接信息的“开发版 SO”。若要求普通链接器直接加载，还需把私有重定位记录转换回标准动态重定位结构，这不是解密真实代码所必需的步骤。

---

## 11. 壳运行时的私有映射逻辑

加载器在 `0xD538` 遍历恢复的六个程序头，只处理 `p_type == PT_LOAD` 的项目。

对每个加载段，它大致执行：

```text
destination = loadBase + page_floor(p_vaddr)
source      = containerBase + rawElfOffset + page_floor(p_offset)
copyLength  = page_offset(p_offset) + p_filesz

mprotect(destination, mappedLength, RW)
memcpy(destination, source, copyLength)
zero-fill p_memsz - p_filesz
mprotect(destination, mappedLength, flags_from_p_flags)
```

反汇编中可以直接看到源地址组成：

```text
descriptor->decompressed_pointer
+ loader->rawElfOffset       // 对象 +0x98
+ aligned p_offset
```

随后根据 `p_flags` 转换为系统的 `PROT_READ/PROT_WRITE/PROT_EXEC`，并应用 RELRO 等保护。

---

## 12. 完整静态解密伪代码

```text
function restoreRealSo(shellSo):
    // 1. 当前样本的静态范围
    cipher = shellSo[0x62340 : 0x62340 + 0xBB0D0]
    config = shellSo[0x11D410 : 0x11D410 + 0x426]

    // 2. 配置派生密钥
    keyCount = s16le(config + 6)
    flag = u16le(config + 8)
    body = config + 14
    bits = s16le(body + 14)

    if bits > 8:
        tableCount = 0
    else:
        tableCount = 1 << bits
        override = u32le(body + 32)
        if override != 0:
            tableCount = override

    keyLen = keyCount if flag == 0 else keyCount - 1
    keySource = body + 40 + 16 * tableCount

    key = byte[keyLen]
    for n in 0 .. keyLen-1:
        value = 0
        for bit in 7 downTo 0:
            x = *keySource++
            parity = (x ^ (x >> 2) ^ (x >> 4) ^ (x >> 6)) & 1
            value |= parity << bit
        key[n] = value

    // 3. 标准 KSA
    S = [0, 1, 2, ..., 255]
    j = 0
    for i in 0 .. 255:
        j = (j + S[i] + key[i mod keyLen]) & 0xFF
        swap(S[i], S[j])

    // 4. 用格式约束静态求解未初始化的 i/j
    for i0 in 0 .. 255:
        for j0 in 0 .. 255:
            prefix = modifiedPrga(copy(S), i0, j0, 6)
            size = u32le(cipher[0:4] XOR prefix[0:4])
            cmf  = cipher[4] XOR prefix[4]
            flg  = cipher[5] XOR prefix[5]

            if size is unreasonable:
                continue
            if cmf != 0x78:
                continue
            if ((cmf << 8) | flg) mod 31 != 0:
                continue

            stream = modifiedPrga(copy(S), i0, j0, len(cipher))
            envelope = cipher XOR stream

            try:
                container = zlib.inflate(envelope[4:])
            catch:
                continue

            if len(container) == u32le(envelope[0:4]):
                found unique i0/j0

    // 5. 解析私有 ELF 容器
    mask = container[0]
    cursor = 1

    for blockIndex in 0 .. 3:
        size = u32le(container[cursor:cursor+4])
        cursor += 4
        block[blockIndex] = container[cursor:cursor+size] XOR mask
        cursor += size

    rawElf = container[cursor:]
    phdr = block[0]

    // 6. 回填程序头
    assert rawElf startsWith ELF magic
    phoff = Elf64_Ehdr.e_phoff
    assert Elf64_Ehdr.e_phentsize == 56
    assert Elf64_Ehdr.e_phnum * 56 == len(phdr)
    rawElf[phoff:phoff+len(phdr)] = phdr

    return rawElf
```

---

## 13. 反向加密/封装算法

解密核心是异或流密码，因此加密与解密使用完全相同的 PRGA 异或过程。若要生成同结构封装，顺序必须与解密相反。

### 13.1 拆分真实 ELF

```text
phdr = elf[e_phoff : e_phoff + e_phnum * e_phentsize]
rawElf = copy(elf)
```

壳构建器可将 `rawElf` 内的程序头区域清零、随机化或替换，使其不能直接使用；真正的程序头单独放入容器。

私有重定位阶段还需要从原 ELF 生成：

```text
metadata1
metadata2
metadata3
```

这三个块必须与私有加载器期望的记录格式一致。单纯为了验证密码层，可以复用现有容器中已经解码出的三个块；若从任意新 ELF 生成可运行封装，则必须实现完整的重定位转换器。

### 13.2 构造私有容器

选择一字节掩码，本样本为 `0x5C`：

```text
container = byte(mask)

for block in [phdr, metadata1, metadata2, metadata3]:
    container += u32le(len(block))
    container += block XOR mask

container += rawElf
```

### 13.3 压缩信封

```text
compressed = zlib.compress(container)
envelope   = u32le(len(container)) || compressed
```

若要求字节级复现原壳，zlib 版本、压缩级别和实现细节也必须一致；若只要求生成能被相同解密器接受的数据，输出合法 zlib 流即可。

### 13.4 流密码加密

```text
key = DeriveKey(config)
S = KSA(key)
cipher = envelope XOR ModifiedPRGA(S, i0, j0)
```

本样本使用：

```text
i0 = 0x03
j0 = 0x05
```

然后将：

```text
cipher 放入壳 SO 的主密文区域
config 紧跟在 cipher 后方
```

加载代码中的虚拟地址和长度常量必须同步更新，否则加载器会截断数据或读到错误配置。

---

## 14. 验证结果

### 14.1 解密层验证

```text
派生密钥：       76565734239123535674
唯一初始状态：   i=03, j=05
zlib 头：        78 9C
声明解压长度：   0x1AA8E9
实际解压长度：   0x1AA8E9
```

### 14.2 容器层验证

```text
mask：           0x5C
phdr：           0x150 = 6 × 56
rawElfOffset：   0x26729
rawElf magic：   7F 45 4C 46
```

### 14.3 ELF 层验证

```text
架构：           AArch64
位数：           ELF64
类型：           ET_DYN / PIE
入口：           0x2FA10
文件长度：       0x1841C0
```

真实 ELF SHA-256：

```text
0F1BE714BCD9A87382716F762F5D1F36026D73AA7A12C5E7CFDA2D2A0FE4A27D
```

入口 `0x2FA10` 能稳定反汇编为合法 AArch64 指令，代码区中可定位到 `assets/.jgapp`、`apk@classes.dex`、`InMemoryDexClassLoader`、`DexFile::OpenMemory` 等后续 DEX 加载逻辑字符串，进一步证明恢复内容不是误命中的随机 ELF 头。

---

## 15. 失败模式与排查顺序

### 15.1 密钥正确，但不是 zlib

优先检查 `i0/j0`，不要立即怀疑密钥。该样本最关键的坑就是 KSA 没有初始化状态尾部两个字节。

### 15.2 搜不到任何 i/j

按顺序检查：

1. VA 到文件偏移的段差是否正确。
2. 主密文长度是否从 `mov/movk` 正确拼出。
3. 配置 body 是否从偏移 14 开始。
4. `bits > 8` 时是否把 `tableCount` 置零。
5. 每个密钥字节的八个 parity 位顺序是否为 bit7 到 bit0。
6. PRGA 是否使用 `i += 2` 和 `j += S[i] + 1`。
7. 是否错误地对密文额外套用了 `A5` 或 `C8` XOR。

壳中 `A5` XOR 函数用于静态隐藏 `/proc/self/status` 和 `TracerPid` 等反调试字符串，不是主 ELF 密文算法的一部分。

### 15.3 zlib 成功但 ELF 工具无法识别

这是因为解压结果还是私有容器。必须解析四个带长度的 XOR 块，从 `rawElfOffset` 提取 ELF 主体，并将第一块程序头写回 `e_phoff`。

### 15.4 ELF 能反汇编但没有导入和节

这是预期现象。标准动态表和节表被故意破坏，真实重定位信息在三个私有元数据块中。验证真实代码应以 ELF 头、程序头、段边界、入口反汇编和代码交叉引用为主，不能只看节表数量。

---

## 16. 复现命令

在工作目录执行：

```powershell
javac temp\RestoreRealElf.java
java -cp temp RestoreRealElf
```

默认输入：

```text
temp/packed/assets/libjiagu_a64.so
```

默认输出：

```text
temp/real_elf_container.bin
temp/real_libjiagu.so
```

也可以显式指定：

```powershell
java -cp temp RestoreRealElf `
  temp/packed/assets/libjiagu_a64.so `
  temp/real_elf_container.bin `
  temp/real_libjiagu.so
```

`RestoreRealElf.java` 会执行以下强校验：

- 密文和配置区必须完全相邻且在输入范围内。
- 配置派生出的密钥长度及来源范围必须有效。
- `i/j` 候选必须通过 zlib 格式和完整解压。
- 实际解压长度必须等于信封声明长度。
- 原始主体必须以 ELF64 魔数开始。
- `e_phentsize` 必须为 56。
- `e_phnum × e_phentsize` 必须等于独立程序头块长度。
- 程序头回填范围必须完全位于 ELF 文件内部。

---

## 17. 样本固定值汇总

| 项目 | 值 |
|---|---:|
| 外层 AArch64 SO | `assets/libjiagu_a64.so` |
| 外层加载函数 | VA `0x11430` |
| 主密文 VA | `0x66340` |
| 主密文文件偏移 | `0x62340` |
| 主密文长度 | `0xBB0D0` |
| 配置 VA | `0x121410` |
| 配置文件偏移 | `0x11D410` |
| 配置长度 | `0x426` |
| 派生密钥 | `76565734239123535674` |
| PRGA 初始 i | `0x03` |
| PRGA 初始 j | `0x05` |
| 解压容器长度 | `0x1AA8E9` |
| 容器 XOR 掩码 | `0x5C` |
| 程序头块长度 | `0x150` |
| 元数据块 1 | `0x18A8` |
| 元数据块 2 | `0x24B70` |
| 元数据块 3 | `0x1B0` |
| 原始 ELF 起点 | 容器偏移 `0x26729` |
| 真实 ELF 长度 | `0x1841C0` |
| 真实 ELF 入口 | `0x2FA10` |

---

## 18. 结论

该壳的真实 SO 保护不是单层 RC4，而是五层组合：

1. 将真实 ELF 的程序头及私有重定位元数据拆出。
2. 使用单字节掩码封装成私有 ELF 容器。
3. 使用 zlib 压缩，并在前面保存解压长度。
4. 从 `0x426` 字节配置通过奇偶校验编码派生 10 字节密钥。
5. 使用标准 RC4 KSA 加魔改 PRGA 对压缩信封异或。

真正导致普通直接解密失败的关键不是密钥，而是 PRGA 状态结构中未被 KSA 初始化的 `i/j`。通过 zlib 固有格式和长度一致性，可以在纯静态条件下确定唯一的 `03/05`，从而完整恢复真实代码载荷。

