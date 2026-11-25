# 真实 SO 中 `interface11` 注册与 `onCreate` 静态还原详解

## 1. 结论

本样本的 `Lcom/stub/StubApp;->interface11(I)V` 不是业务方法本体。它是一个分组初始化入口：参数 `2` 选择 VMP 分组，随后真实 SO 为该组中的受保护方法动态生成 AArch64 JNI thunk，并把 `MainActivity.onCreate(Bundle)` 动态注册到这个 thunk。

`MainActivity.onCreate` 被抽走的 40 个 DEX code unit 仍保存在 `classes1解密.dex` 的隐藏 `code_item@0x37B0D0` 中，但内容使用真实 SO 的按方法派生 key、配置 selector 和 100×256 映射表编码。纯静态还原后的方法是：

```java
protected void onCreate(Bundle bundle) {
    StubApp.mark();
    super.onCreate(bundle);
    setContentView(R.layout.activity_main);
    this.editTextInput = (EditText) findViewById(R.id.editTextInput);
    Button button = (Button) findViewById(R.id.buttonTest);
    this.buttonTest = button;
    button.setOnClickListener(new MainActivity.1(this));
}
```

这段代码不是根据常见 Activity 写法补写的。每个 method/field/type index、寄存器和调用类型均来自隐藏 code_item、真实 SO 解码器和真实 DEX 索引表的交叉验证。

## 2. `interface11` 的 JNI 注册

真实 SO 的静态 `JNINativeMethod` 表位于文件偏移 `0x17D068`。其中 `interface11` 项位于 `0x17D0B0`：

| 字段 | 值 |
|---|---|
| name | `interface11` |
| signature | `(I)V` |
| fnPtr | `sub_555FC`，VA `0x555FC` |

`sub_3607C` 在 `0x360B8` 至 `0x360D0` 调用 `RegisterNatives`，目标类是 `com/stub/StubApp`，注册表共 10 项。因此 Java 层 `StubApp.interface11(2)` 的确切入口是 `sub_555FC`。

`sub_555FC` 根据整数参数选择分组。参数为 2 时最终进入 `sub_55700`，由它遍历组 2 的 VMP 记录并注册被 native 化的方法。

## 3. 从保护记录到 `MainActivity.onCreate`

真实 DEX 逻辑结束位置为 `0x42B878`，之后是 `lm\0\x03` 附加块。该块先按：

```text
xorByte = dex_header[0x60] + 1 = 0x31
payload[i] ^= xorByte
```

解出。本样本只有一条 VMP 方法记录：

| 字段 | 值 | 来路 |
|---|---:|---|
| method_idx | 1891 | `lm` 记录 `+0x00` |
| flags | 0 | `+0x04` |
| code_off | `0x37B0D0` | `+0x08` |
| group | 2 | `+0x0C`，随后被 thunk slot 覆盖 |
| extra u16 count | 0 | `+0x10` |
| declaring class_idx | 475 | `sub_BAC64` 从 method_ids 派生并写入记录 `+0x28` |

`method_idx=1891` 在真实 DEX 中解析为：

```text
Lcom/dev/demo/MainActivity;->onCreate(Landroid/os/Bundle;)V
```

原 class_data 中该方法为：

```text
access_flags = 0x104 = ACC_PROTECTED | ACC_NATIVE
code_off     = 0
```

隐藏 `code_item@0x37B0D0` 的头为：

```text
registers_size = 3
ins_size       = 2
outs_size      = 2
tries_size     = 0
debug_info_off = 0x2459BE
insns_size     = 40 code units
```

## 4. thunk 的生成、注册和回查

`sub_BF614` 把 `{DEX对象指针, VMP记录指针}` 作为 16 字节元素追加到单例向量，同时把 thunk slot 序号写入记录 `+0x0C`。本样本只有一条记录，所以 slot 为 0。

`sub_BFC30` 为每条记录复制 `0x88` 字节的 AArch64 JNI thunk 模板，模板源地址为 `0x186EE8`。模板中的目标地址被修补为 `sub_53584`。

运行时 JNI 参数原本是：

```text
X0 = JNIEnv*
X1 = MainActivity this
X2 = Bundle
```

thunk 保存参数后改为调用：

```text
sub_53584(thunk_address + 0x6C, JNIEnv*, saved_arguments)
```

`sub_55310(singleton, thunk_address)` 使用：

```text
slot = (thunk_address - thunk_base) / thunk_stride
```

回查 slot 对应的 `{DEX对象, VMP记录}`。`sub_535DC` 将返回的 VMP 记录保存到 `X19`，由此可以确认后续 `[X19+0x28]` 是 declaring class_idx 475，而不是 thunk 地址。

`sub_55700` 最后把原方法名、原签名和对应 thunk 组成新的 `JNINativeMethod`，调用 `RegisterNatives` 注册到 `MainActivity`。所以 Java class_data 中看到的是 native 方法，而实际执行入口是每方法一个 thunk，再统一进入 `sub_53584`。

## 5. 每方法解码 key 的真实数据源

入口构造 VMP frame 时，`0x5525C` 至 `0x55294` 写入三个关键字段：

```text
frame[0x48] = selector
              ^ ins_size
              ^ declaring_class_idx
              ^ registers_size
              ^ method_name_idx
frame[0x49] = selector
frame[0x4C] = method_idx
```

随后 `0x7DDA0` 至 `0x7DDBC` 构造解释器 context：

```text
context.key = frame[0x48] ^ 0x2C
```

特别需要注意：`0x55270 LDR W12,[X26]` 的 `X26` 不是全局变量。入口在 `0x537A8` 令它指向当前 `method_id+4`，即 `name_idx` 字段。本方法：

```text
method_ids[1891] = class_idx 475, proto_idx 1942, name_idx 11063 (0x2B37)
```

这正是早期错误解码的根因。使用完整数据源后，本方法有效 selector 为 `0x69`，context key 为 `0xA8`。

selector 不是根据业务代码猜测得到的。脚本对 256 个候选执行真实 SO 的 `loc_8B52C`、`loc_8B26C`、映射表行选择和 handler 长度约束；只有 `0x69` 能让全部 40 个 code unit 同时满足：寄存器小于 3、method/field/type index 均在界内、invoke 原型和参数数目匹配、PC 恰好终止于 40，并得到下表中完整自洽的 18 条指令。

## 6. 被抽取的原始字节与逐指令还原

隐藏的 80 字节原始内容为：

```text
cbf29c0fc2c2e2121a26e3c2c2f0f224f612c620e3c2c2f0fd24f612c020e3c2
c3f0eff08e2721050e24c2f0fc24f612c020e3c2c3f0eff08f2721050f24a2f2
4d264812ca20b2c2f612b225c0c297f2
```

下表的“DEX 引用”均直接从 `classes1解密.dex` 的相应索引表解析：

| PC(unit) | VM opcode / handler | 解码内容 | 标准 Dalvik |
|---:|---|---|---|
| 0 | `9B`, `0x67744 -> sub_7F068` | method 6283 `StubApp.mark`, `{}` | `invoke-static {}, ...` |
| 3 | `DA`, `0x68490 -> sub_7F068` | method 269 `Activity.onCreate`, `{v1,v2}` | `invoke-super {v1,v2}, ...` |
| 6 | `A6`, `0x6531C -> sub_7ECA4` | field 816 `R.layout.activity_main`, dst `v2` | `sget v2, ...` |
| 8 | `66`, `0x666F8/0x66730 -> sub_7F068` | method 1892 `setContentView`, `{v1,v2}` | `invoke-virtual {v1,v2}, ...` |
| 11 | `A6` | field 815 `R.id.editTextInput`, dst `v2` | `sget v2, ...` |
| 13 | `66` | method 1890 `findViewById`, `{v1,v2}` | `invoke-virtual {v1,v2}, ...` |
| 16 | `17`, handler `0x6315C` | dst `v2` | `move-result-object v2` |
| 17 | `4A`, handler `0x65FD8` | type 153 `EditText` | `check-cast v2, EditText` |
| 19 | `8E`, handler `0x65CE4` | field 793 `MainActivity.editTextInput`, `v2,v1` | `iput-object v2,v1, ...` |
| 21 | `A6` | field 814 `R.id.buttonTest`, dst `v2` | `sget v2, ...` |
| 23 | `66` | method 1890 `findViewById`, `{v1,v2}` | `invoke-virtual {v1,v2}, ...` |
| 26 | `17` | dst `v2` | `move-result-object v2` |
| 27 | `4A` | type 152 `Button` | `check-cast v2, Button` |
| 29 | `8E` | field 792 `MainActivity.buttonTest`, `v2,v1` | `iput-object v2,v1, ...` |
| 31 | `D3`, handler `0x6553C` | type 474 `MainActivity$1`, dst `v0` | `new-instance v0, ...` |
| 33 | `31`, handler `0x6760C -> sub_7F068` | method 1885 `$1.<init>`, `{v0,v1}` | `invoke-direct {v0,v1}, ...` |
| 36 | `66` | method 624 `Button.setOnClickListener`, `{v2,v0}` | `invoke-virtual {v2,v0}, ...` |
| 39 | `59`, handler `0x7DC40/0x7DE54` | void return | `return-void` |

最终写回的 40 个标准 Dalvik code unit（按文件字节序显示）是：

```text
71008b1800006f200d012100600230036e206407210060022f036e20620721000c02
1f0299005b12190360022e036e20620721000c021f0298005b1218032200da017020
5d0710006e20700202000e00
```

## 7. DEX 修补

`php/onCreate还原.php` 执行以下修改：

1. 从 `lm` 记录定位 method_idx 1891 和隐藏 `code_off=0x37B0D0`。
2. 将上述 40 个标准 Dalvik code unit 覆盖隐藏的 VMP 字节。
3. 将 class_data 中 access flags 从 `0x104` 改为 `0x004`，即只清除 `ACC_NATIVE`。
4. 将原来的 `code_off=0` 改回 `0x37B0D0`。
5. 重算 `SHA-1(bytes[0x20..EOF])` 和 `Adler32(bytes[0x0C..EOF])`。

输出文件为 `php/classes1还原onCreate.dex`。

## 8. 验证

脚本写后验证：

```text
DEX SHA-1 signature: OK
DEX Adler32 checksum: OK
registers=3, ins=2, outs=2, tries=0, insns_size=40
```

JADX 1.5.3 能正常反编译 `MainActivity`，并输出本文件第 1 节所列的完整 `onCreate`；没有非法 opcode、越界引用或寄存器错误。

恢复后 DEX 的 SHA-256：

```text
788bcef414066dbde212e675c170ae1dd6844acbf16622bffd76f0309b0e5e4d
```
