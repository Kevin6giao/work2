# 真实 SO 的 DEX 静态解密与内存加载算法详解

## 1. 范围与结论

本文只分析真实 `libjiagu_a64.so` 中的两条链：

1. 壳 DEX 尾部数据如何被定位、派生密钥、解密、解压并恢复为真实 DEX；
2. Android 10 上这些 DEX 如何被转换为 `ByteBuffer[]`，交给 `InMemoryDexClassLoader`，然后合并进应用的类加载器。

本文不分析恢复后 DEX 内的 native `onCreate`，不还原业务虚拟机，也没有使用 Frida 或其他动态调试手段。

最终结论是：当前样本的两个真实 DEX 都走 `makekey -> 改造 RC4 -> raw LZMA -> 0x70 字节头异或` 分支。真实 SO 另外实现了 `fastLevel == 2` 时的无压缩分支，该分支才会对 `string_data` 区间再做一次独立 RC4。

## 2. 关键 IDA 证据地址

| 地址 | 函数/数据 | 用途 |
|---:|---|---|
| `0x446E8` | DEX 记录处理主函数 | 选择压缩或无压缩分支，还原 DEX |
| `0x4473C` | `sub_5EB90` | 返回配置对象 `+0x0A` 的 16 字节密钥 |
| `0x4487C` | `sub_44FCC` | 内存拷贝/尾部拼接 |
| `0x4488C` | `sub_BFD14` | 对 DEX 头前 `0x70` 字节异或 |
| `0x448A8` | DEX header 读取 | 读 `string_ids_size` |
| `0x448B8` | DEX header 读取 | 读 `string_ids_off` |
| `0x448C8` | `sub_BFD98("rc4", key)` | 无压缩分支中新建第二个 RC4 对象 |
| `0x5EAEC` | 最终 DEX 密钥派生包装 | `makekey(rawConfig,size,config+0x0A,config+0x1C,0)` |
| `0xBFD98` | 密码算法工厂 | 字符串为 `rc4` 时构造 RC4 对象 |
| `0xBFEA4` | RC4 对象的 crypt | 每次 crypt 都在栈上重建 256 字节 S 表 |
| `0xC00AC` | RC4 KSA | 使用 16 字节密钥初始化 S 表 |
| `0xC019C` | PRGA 包装 | 向解释器传入 48 字节小程序和原生回调表 |
| `0xC01C4` | PRGA 原生回调 | 真正的逐字节密钥流循环 |
| `0x1502F8` | 48 字节 PRGA 小程序 | 初始化回调参数 `i=3,j=5` |
| `0x186F70` | PRGA 回调表 | 第一项是 `0xC01C4` |
| `0x45558` | Android 内存 DEX 加载 | `ByteBuffer[] -> InMemoryDexClassLoader` |
| `0x4EECC` / `0x5154C` | 上层调度 | OAT 版本达到阈值时调用 `0x45558` |
| `0x59BC4` | Android/OAT 版本映射 | API 29 落入默认值 `166`，大于阈值 `108` |
| `0x460BC` | 旧/备选文件加载 | JNI 调用 `dalvik/system/DexFile.loadDex` |
| `0xADCF0` | ART 能力探测 | `dlsym` 查找 `art::DexFile::OpenMemory` 符号 |

IDA 批处理导出保留在 `temp/ida_dex_stage4_report.txt`、`temp/ida_prga_native.txt`、`temp/ida_dex_load_chain.txt` 和 `php/ida_makekey_outer.txt` 中。

## 3. 壳 DEX 尾容器

### 3.1 定位方法

脚本不硬编码当前文件的尾部起点。它读取 DEX header 的 `map_off` (`0x34`)，再读 `map_list.size`，计算：

```text
logicalEnd = align4(map_off + 4 + map_list.size * 12)
```

在 `logicalEnd` 必须出现 `qh`。当前文件的结果为：

```text
logicalEnd = 0x3A94
rawConfig  = [0x3AA0, 0x3F5B), size 0x4BB
blockCount = u32le(0x3F5B) = 2
```

`qh` 头中的外层长度也会与文件剩余长度交叉校验，避免只凭字符串命中错误位置。

### 3.2 配置长度的确定

`rawConfig` 本身保持壳内的原始字节，因为它正是最终 `makekey` 的输入。为了只确定边界，脚本对副本逐字节异或 `0xC6`，然后扫描配置记录头：

```text
u32 marker       = 0x00002B10
u32 keyLength
u32 encodedValueLength
byte key[keyLength]
byte value[decodedValueLength]
```

值长度的壳编码规则为：

```text
0x60..0x6F -> encoded ^ 0x40
0x70..0x7F -> encoded ^ 0x60
other      -> encoded
```

最后一条配置记录结尾就是二进制 DEX 记录区的起点。注意：定位时的 `^0xC6` 副本不参与最终密钥计算。

### 3.3 DEX 记录结构

```c
struct DexContainer {
    uint32_t blockCount;
    DexRecord records[blockCount];
};

struct DexRecord {
    uint32_t recordLength;         // 从第二个 u32 开始计的壳内长度
    uint32_t encryptedPrefixLength;
    uint8_t  body[recordLength - 4];
    // body[0 : encryptedPrefixLength]       由第一个 RC4 处理
    // body[encryptedPrefixLength : end]     原样拼接
};
```

当前样本：

| id | 记录起点 | `recordLength` | 加密前缀 | 原样尾部 |
|---:|---:|---:|---:|---:|
| 1 | `0x3F5F` | `0x136CFA` | `0x136CF6` | `0` |
| 2 | `0x13AC5D` | `0xC09A` | `0xC096` | `0` |

## 4. 最终 16 字节密钥的派生

### 4.1 数据来路

真实 SO 的 `sub_5EAEC` 可还原为：

```c
makekey(rawConfig,
        rawConfigSize,
        configObject + 0x0A,   // 16-byte output key
        configObject + 0x1C,   // uint32 seed, in/out
        0);
```

`makekey` 不在真实 SO 中以普通 AArch64 函数体存在，而是由外层壳补入的实现。同一代 x86_64 壳的重定位表明确把 `makekey` 槽位解析到 `_Z9__arm_a_2PcmS_Rii`；AArch64 对应动态符号地址为 `0x113D0`。外壳包装函数向解释器传入 `0x190` 字节程序，其静态类型表还原函数签名为：

```c
void makekey(uint8_t *input, uint64_t length,
             uint8_t *output16, uint32_t *seed, uint32_t flag);
```

配置初始化小程序将 `seed` 设为算法常量 `222`。这是 SO 程序的字面量，不是脚本对当前样本硬编码的最终密钥。

### 4.2 `makekey` 完整整数逻辑

```text
output[0..15] = 0
rolling = 2

for i = 0 .. length-1:
    b = input[i]
    rolling = (rolling * 31 + b) & 0xFF
    output[i % 16] = b

accumulator = 2 * length

for i = 0 .. length-1:
    b = input[i]
    mixByte = (b ^ i ^ ((accumulator * 5) & 0xFF)) & 0xFF
    slot = i % 16
    old = output[slot]
    low  = (old & 0x0F) ^ rolling
    high = ((old >> 4) & 0x0F) ^ rolling

    output[slot] = ((rolling ^ seed) ^ (low | high)) & 0xFF
    seed = (seed ^ (mixByte ^
            (accumulator + rolling + length + flag))) & 0xFFFFFFFF
    accumulator++
```

当前 `rawConfig` 长度为 `0x4BB`，静态执行结果：

```text
key      = 5c25232a213c2032040d051e7a2b5739
seed_out = 0x00001310
headMask = seed_out & 0xFF = 0x10
```

脚本不保存上述结果作为固定密钥；每次都从输入 `classes.dex` 的 `rawConfig` 重新计算。

## 5. 改造 RC4

### 5.1 KSA：`sub_C00AC`

KSA 与标准 RC4 一致，密钥长度固定为 16：

```text
for i = 0..255:
    S[i] = i
    K[i] = key[i % 16]

j = 0
for i = 0..255:
    j = (j + S[i] + K[i]) & 0xFF
    swap(S[i], S[j])
```

### 5.2 PRGA：`sub_C019C` + `0xC01C4`

`0xC019C` 的指令明确传入：

```text
program = 0x1502F8
programSize = 0x30
callbackTable = 0x186F70
callbackTable[0] = 0xC01C4
```

48 字节程序静态解码后有两个整数初始值 `3` 和 `5`，并以参数顺序 `[3,5,S,data,length]` 调用 `0xC01C4`。因此完整 PRGA 是：

```text
i = 3
j = 5

for each byte p:
    i = (i + 2) & 0xFF
    j = (j + S[i] + 1) & 0xFF
    swap(S[i], S[j])
    p ^= S[(S[i] + S[j]) & 0xFF]
```

与标准 RC4 的区别是 `i` 从 3 开始并每轮加 2，`j` 从 5 开始并额外加 1。

`sub_BFEA4` 每次 crypt 都会新建 S 表并重跑 KSA，所以不同 DEX 记录之间不共享 PRGA 进度。无压缩分支的 `string_data` 处理也会通过 `sub_BFD98` 新建另一个 RC4 对象。

## 6. DEX 还原的两个分支

### 6.1 压缩分支：`fastLevel != 2`

1. 取 `encryptedPrefixLength` 字节。
2. 用新 RC4 对象解密这个前缀。
3. 将解密结果解释为 13 字节 LZMA 包装头加 raw LZMA1 数据。
4. 解压。
5. 将记录中没有加密的尾部原样追加到解压结果。
6. 用 `seed_out & 0xFF` 异或 DEX 前 `0x70` 字节。
7. 直接跳转到 `LABEL_39`，不执行字符串区二次 RC4。

LZMA 包装头：

```c
struct LzmaEnvelope {
    uint8_t  properties;       // lc/lp/pb 编码
    uint32_t dictionarySize;   // little-endian
    uint32_t outputSize;       // little-endian
    uint32_t packedSize;       // little-endian
    uint8_t  rawLzma1[packedSize];
};
```

第一个记录解密后的头 13 字节为：

```text
5D 00 00 00 01 9C 1C 43 00 E9 6C 13 00
```

解析结果：

```text
properties     = 0x5D
dictionarySize = 0x01000000
outputSize     = 0x00431C9C
packedSize     = 0x00136CE9
13 + packedSize == encryptedPrefixLength
```

这个闭合关系同时验证了密钥、PRGA 改造、记录边界和字节序。

### 6.2 无压缩分支：`fastLevel == 2`

1. 不执行 LZMA，直接复制记录正文。
2. 恢复前 `0x70` 字节 DEX header。
3. 构造 DEX 解析对象。
4. 从 header `+0x38` 读 `string_ids_size`，从 `+0x3C` 读 `string_ids_off`。
5. 若 `string_ids_size >= 2`，新建一个 RC4 对象。
6. 字符串区起点为第一个 `string_id.string_data_off`。
7. 长度为最后一个 `string_data_off - 第一个 string_data_off`。
8. 对这个半开区间做第二次 RC4，再写回原 DEX buffer。

这一分支不能无条件套用到压缩记录。IDA 伪代码中压缩成功后的 `goto LABEL_39` 明确跳过了 `0x448A8..0x449xx` 的字符串处理。

### 6.3 PHP 脚本如何选分支

真实 SO 通过配置项 `fastLevel` 选分支。配置键值还有额外字节变换，与 DEX 密码本身无关。为了不硬编码当前样本的 `fastLevel`，PHP 脚本对第一次 RC4 结果执行完整的 LZMA 结构校验：

```text
properties < 225
0x70 <= outputSize <= 128 MiB
packedSize == decryptedPrefixLength - 13
```

三项同时成立才走压缩分支；否则按真实 SO 的无压缩路径处理。这是格式级分支判定，不包含样本密钥或样本偏移。

## 7. DEX 头校验的处理

解密得到的内存态 DEX 中，`signature` 和 `checksum` 是失效的旧值。真实 SO 在 `LABEL_42` 后的检查重点是 DEX 结构/magic，没有在加载前重算这 24 字节。

脚本先记录不修头的 `memory-SHA256`，然后为了让 JADX 等标准静态工具稳定打开输出文件，按 DEX 规范修复：

```text
header.signature = SHA1(dex[32 : file_size])
header.checksum  = Adler32(dex[12 : file_size])
```

这一步只修改标准 DEX 头的 24 字节，不改动类、方法、字符串或 code item。

## 8. Android 10 的内存加载链

### 8.1 版本分流

`sub_4EECC` 调用 `sub_59BC4` 获得 OAT 版本码。`sub_59BC4` 优先从 `libart.so` 的 `_ZN3art9OatHeader11kOatVersionE` 取值，失败时再根据 Android API 映射：API 26 -> 109，API 27 -> 131，API 28 -> 138，API 29 进入默认映射 166。

`0x51538` 比较版本码是否小于 109；Android 10 的 166 通过比较，在 `0x5154C` 调用 `sub_45558(env, dexVector, 1)`。

### 8.2 DEX buffer 转 `ByteBuffer[]`

`sub_45558` 的 JNI 路径是：

1. `FindClass("java/nio/ByteBuffer")`。
2. `GetStaticMethodID("wrap", "([B)Ljava/nio/ByteBuffer;")`。
3. `NewObjectArray(dexCount, ByteBuffer, null)` 建立 `ByteBuffer[]`。
4. 对每个已解密 DEX：
   - 从壳的 DEX 解析对象取 `file_size`；
   - `NewByteArray(file_size)`；
   - `SetByteArrayRegion(..., dexBase)` 把内存 DEX 复制进 Java `byte[]`；
   - 调用 `ByteBuffer.wrap(byte[])`；
   - `SetObjectArrayElement` 放入 `ByteBuffer[]`。

因此本样本 Android 10 主路径使用的是 `ByteBuffer.wrap(byte[])`，而不是 `NewDirectByteBuffer`。

### 8.3 构造内存类加载器

1. `FindClass("dalvik/system/InMemoryDexClassLoader")`。
2. 取构造方法：

   ```text
   <init>([Ljava/nio/ByteBuffer;Ljava/lang/ClassLoader;)V
   ```

3. 通过 `java/lang/Class.getClassLoader()` 得到当前应用类加载器作为 parent。
4. `NewObject(InMemoryDexClassLoader, ctor, byteBuffers, parent)`。

### 8.4 合并 `dexElements`

壳不只是把新 loader 返回给业务层，它还继续用 JNI/反射读取：

```text
BaseDexClassLoader.pathList : DexPathList
DexPathList.dexElements     : DexPathList$Element[]
```

它分别取出新 `InMemoryDexClassLoader` 和原应用 loader 的 `dexElements`，在 `sub_452AC` 中组合数组，再通过 JNI `SetObjectField` 写回原 loader 的 `pathList.dexElements`。这使得后续按原应用类加载器查找类时，能看到刚解密的两个 DEX。

### 8.5 备选路径

`sub_460BC` 包含基于文件路径的：

```text
dalvik/system/DexFile.loadDex(
    String sourcePath,
    String outputPath,
    int flags)
```

这是旧版本/兼容分支，不是 Android 10 当前主路径。`sub_ADCF0` 另外用 `dlsym` 检查 `art::DexFile::OpenMemory` 符号是否存在；该函数是能力探测，不应与 `sub_45558` 的 Java `InMemoryDexClassLoader` 主路径混为一谈。

## 9. 静态脚本与验证结果

运行：

```powershell
& 'D:\BtSoft\WebSoft\php\7.1\php.exe' '.\php\dex解密.php'
```

输入默认为 `php/classes.dex`，脚本会自动扫描块数并输出：

```text
php/classes1解密.dex
php/classes2解密.dex
```

本次结果：

| 输出 | 还原大小 | 修头前 memory-SHA256 | 修头后 file-SHA256 | 标准 Adler32 |
|---|---:|---|---|---|
| `classes1解密.dex` | `0x431C9C` / 4,398,236 | `7B90BA8392CC3EA35A90AABCB992849A4BA7E44D0EF76C3B964FE914E37A08FC` | `DDC05521615D7C4F537832DD5360291B22B4F9A762F023B515C8E44F3DC8294D` | `C502955C` |
| `classes2解密.dex` | `0x16D40` / 93,504 | `CAC54D9ACB68F040B2B258FC2556AA9411CC6D1E8193A43694D3324940C27B83` | `E5C2F6F5282ADBA00DA2C5229078D7D84B920EB522C59B3B07E2D8A8B4BD15BB` | `E6C61A60` |

`classes1` 修头前的 SHA-256 与已有内存态校验样本逐字节一致，差异数为 0。两个修头后 DEX 都通过了 magic、`file_size`、`header_size`、`endian_tag`、SHA-1 和 Adler32 校验。JADX 1.5.3 成功解析两个文件：分别产生 1031 和 76 个 Java 源文件；第二个 DEX 中可见 `com.jg.ids.*` 类。

## 10. 脚本的非硬编码性

`php/dex解密.php` 中没有写死以下样本数据：

- `qh` 尾容器绝对偏移；
- `rawConfig` 长度；
- DEX 块数和各块长度；
- 最终 16 字节密钥；
- 头异或值；
- LZMA 字典、输出长度和压缩长度；
- DEX `string_ids` 数量与偏移。

代码中保留的 `222`、`31`、`5`、`i=3`、`j=5`、`i+=2`、`j+=S[i]+1` 等值均是 IDA 从 SO 程序或它的静态小程序中还原的算法常量。
