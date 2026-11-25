# `Lcom/stub/StubApp;->mark()V` 静态分析

## 1. 结论

这个零参数 `mark()` 不是 VMP 指令、不是 `onCreate` 的继续执行入口，也不参与 DEX 解密。它是一个“启动/调用次数统计点”：每调用一次，就根据当前网络是否可用，将对应的加密计数器异步加一。

- 网络可用：递增 `.jg.ac` 中的计数器。
- 网络不可用：递增 `.jg.ic` 中的计数器。
- 两个计数值随后会被装入壳的 `analyse` 数据结构；分析/发送工作流进入 `sub_12E508` 的非零返回分支后，两个计数器被清零。

因此它在 `MainActivity.onCreate()` 开头出现，是为了记录该被保护入口的执行次数，并把次数按在线/离线状态分开累计。静态证据不支持把它解释成反 Frida、VMP 上下文切换或 DEX 加载函数。

## 2. 精确 JNI 注册

真实 SO 中的 `JNINativeMethod` 三元组位于：

| 地址 | 字段 | 值 |
|---|---|---|
| `0x17D080` | name | `"mark"` |
| `0x17D088` | signature | `"()V"` |
| `0x17D090` | fnPtr | `0x9DEA4` (`sub_9DEA4`) |

这能将零参数重载与另外两个 `mark` 重载严格区分开。`sub_9DEA4` 的第一个参数是 `JNIEnv *`；静态 native 方法隐含的 `jclass` 参数没有被实现使用，因而未出现在 IDA 的有效参数中。

## 3. 主函数 `sub_9DEA4`

### 3.1 获取包名和数据目录

1. 通过 `sub_A501C/sub_A5078` 取得壳保存的 Android Context 对象。
2. 检查 JNI 异常；Context 为空或异常存在时直接返回。
3. `sub_91E04` 调用 Java 的 `getPackageName()Ljava/lang/String;`，得到包名。
4. `sub_98260` 构造日志目录：优先使用配置项 `app_data_dir`，为空时回退到 `/data/data/<包名>/`，然后拼接 `files/.jglogs`。
5. 目录不存在时，以 `0770`（机器码立即数 `0x1F8`）创建并设置权限。

### 3.2 按网络状态选择计数器

`sub_8CBAC(JNIEnv *, Context)` 通过 `CONNECTIVITY_SERVICE`、`getActiveNetworkInfo()` 和 `NetworkInfo.isAvailable()` 判断网络是否可用。

| 条件 | 文件路径构造函数 | 文件名 | 文件加密键材料 |
|---|---|---|---|
| 网络可用 | `sub_978F8` | `files/.jglogs/.jg.ac` | `<包名> + "nas"` |
| 网络不可用 | `sub_97A50` | `files/.jglogs/.jg.ic` | `<包名> + "nis"` |

这里的 `nas`、`nis` 不是硬编码的最终密钥，而是与运行时包名拼接后送入文件加密对象的键材料。

### 3.3 异步执行

主函数分配一个 48 字节参数块，保存“计数文件路径”和“键材料”，然后调用：

```c
pthread_create(&thread, NULL, sub_9DD80, args);
```

主调用不等待线程结束。线程入口先 `pthread_detach(pthread_self())`，因此 `mark()` 对 UI 线程的主要影响只是准备路径、检查网络和创建线程，文件读写在后台执行。

## 4. 后台线程 `sub_9DD80`

线程使用全局互斥量 `unk_186E78` 串行化计数文件访问，避免同一进程中的并发调用丢失更新。

等价逻辑为：

```c
lock(global_mark_mutex);

EncryptedFile f;
if (f.open_or_create(selected_path, package_name_plus_suffix, 0660)) {
    uint32_t count = 0;
    if (read_counter_record(f, &count)) {
        write_counter_record(f, count + 1);
    }
}
f.close();

unlock(global_mark_mutex);
```

文件权限立即数是 `0x1B0`，即八进制 `0660`。

## 5. 计数文件的数据结构

### 5.1 文件外层

文件由 32 字节头部和可变长 payload 组成。读文件的 `sub_A71F4` 会：

1. 要求文件长度至少为 32 字节；
2. 使用由包名和 `nas/nis` 派生的键材料解码 32 字节头；
3. 检查头部魔数 `0xFEEDDEEF`；
4. 从头部偏移 `0x14` 读取 payload 长度；
5. 检查 `file_size >= 32 + payload_length`；
6. 解码偏移 `0x20` 开始的 payload。

可以确认的头部字段为：

```c
struct MarkFileHeader {
    uint32_t magic;          // +0x00 = 0xFEEDDEEF（解码后）
    uint8_t  protected_meta[16]; // +0x04..+0x13，写入时由摘要/保护逻辑生成
    uint32_t payload_length; // +0x14
    uint8_t  reserved[8];    // +0x18..+0x1f
}; // 0x20 bytes
```

头部和 payload 在磁盘上均经过壳的文件保护例程处理，不能把磁盘字节直接当作上述明文结构读取。

### 5.2 计数 payload

`sub_9E2E8` 只接受长度恰好为 8 的 payload，并校验记录魔数。`sub_9E3C0` 写入相同结构：

```c
struct MarkCounterRecord {
    uint32_t magic; // 0xDEEFA001
    uint32_t count;
}; // 8 bytes
```

新文件没有 payload 时，读取逻辑把计数视为 0；随后写入 `{0xDEEFA001, 1}`。已有合法记录则写回 `count + 1`。长度不等于 8、魔数错误或文件保护校验失败时，本次不会盲目递增。

## 6. 计数器的读取与清零

### 6.1 读取：`sub_1267E8`

该函数在同一个全局互斥量下依次打开 `.jg.ac` 与 `.jg.ic`，调用 `sub_9E2E8` 读取两个计数。其上层 `sub_126E98` 正在组装 `analyse` 数据结构，并执行：

```c
sub_1267E8(package_name, &online_count, &offline_count);
*(uint32_t *)(analyse + 0x7c) = online_count;
*(uint32_t *)(analyse + 0x80) = offline_count;
```

这条引用链证明两个文件保存的是进入分析数据的累计统计值，而不是供 VMP 恢复控制流使用的状态。

### 6.2 清零：`sub_115484`

`sub_115484` 重新打开两个文件，并分别调用 `sub_9E3C0(file, 0)` 写入零值。它由分析/发送工作线程 `sub_11567C` 在 `sub_12E508` 的非零返回路径调用；从控制流能确定“非零后清零”，无需猜测其外部协议状态码的名称。

因此整体语义是：

```text
受保护入口调用 mark()
        ↓
按当前网络状态累计 online/offline 次数
        ↓
后续 analyse 数据构造时读取两个累计值
        ↓
sub_12E508 非零返回后将两个值清零
```

## 7. 对还原后 `onCreate` 的影响

删除这条调用不会改变 `super.onCreate()`、布局设置、控件查找或点击监听器注册的 Java 控制流，也不会导致 VMP 字节码缺失；它改变的是壳自己的在线/离线执行次数统计。若目标是“忠实还原原程序在加固后实际执行的行为”，应保留这条调用；若目标是提取加固前业务逻辑，则应把它标注为壳注入的统计逻辑，而不是原业务语句。

## 8. IDA 证据文件

完整 JNI 表项、伪代码和 ARM64 反汇编保存在 `temp/ida_mark_native.txt`；自动导出脚本是 `temp/ida_mark_native.py`。
