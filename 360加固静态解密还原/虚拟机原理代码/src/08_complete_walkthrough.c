#include "../include/vmp_model.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/*
 * 这是整个教学工程的“主函数”。它把所有阶段按真实时间顺序连接起来。
 * 文件读取和 Android JNI 回调只写成接口，因为工程目标是解释而非在 Windows 编译。
 */

typedef struct FileBytes {
    uint8_t *data;
    size_t size;
} FileBytes;

extern FileBytes read_whole_file_for_demo(const char *path); /* 教学占位 */
extern JniRuntime make_readable_jni_runtime_for_demo(void);  /* 教学占位 */

static int bytes_equal(const uint8_t *a, const uint8_t *b, size_t n) {
    return memcmp(a, b, n) == 0;
}

int main(void) {
    /* ==================== 阶段 A：壳初始化时解析两份 DEX 数据 ==================== */

    FileBytes shell_file = read_whole_file_for_demo("../php/classes.dex");
    FileBytes real_file  = read_whole_file_for_demo("../php/classes1解密.dex");

    DexHeaderView real_header;
    if (!dex_open_view(real_file.data, real_file.size, &real_header))
        return 1;

    LmBlockView lm;
    if (!lm_open_and_decrypt(&real_header, &lm))
        return 2;

    /* 本样本应得到：lm_off=42B878, version=3, xor=31, count=1。 */
    if (lm.file_offset != 0x42B878 || lm.version != 3 ||
        lm.outer_xor_byte != 0x31 || lm.record_count != 1)
        return 3;

    LmMethodRecordDiskView disk_record;
    if (!lm_get_record(&lm, 0, &disk_record))
        return 4;

    VmpMethodRecordRuntime *runtime_record =
        runtime_record_from_disk(&real_header, &disk_record);

    DexMethodIdView method =
        dex_get_method_id(&real_header, runtime_record->method_idx);
    DexCodeItemView code =
        dex_get_code_item(&real_header, runtime_record->code_off);

    /*
     * 此时数据关系为：
     * record.method_idx=1891
     *   -> method_id{class=475, proto=1942, name=11063}
     * record.code_off=0x37B0D0
     *   -> code_item{registers=3, ins=2, outs=2, insns=40}
     */
    (void)method;
    (void)code;

    /* ==================== 阶段 B：从壳配置派生表 key ========================== */

    const uint8_t *raw_config = NULL;
    size_t raw_len = locate_shell_raw_config(
        shell_file.data, shell_file.size, &raw_config);
    if (raw_len == 0) return 5;

    uint8_t table_key[16];
    uint32_t seed = 222;
    derive_table_key(raw_config, raw_len, &seed, table_key);

    static const uint8_t expected_key[16] = {
        0x5C,0x25,0x23,0x2A,0x21,0x3C,0x20,0x32,
        0x04,0x0D,0x05,0x1E,0x7A,0x2B,0x57,0x39
    };
    /* expected_key 仅用于样本自校验，算法输入仍来自 shell DEX。 */
    if (!bytes_equal(table_key, expected_key, sizeof(expected_key)))
        return 6;

    uint8_t *plain_map = (uint8_t *)malloc(lm.encrypted_map_length);
    decrypt_modified_rc4(lm.encrypted_map_table,
                         lm.encrypted_map_length,
                         table_key,
                         plain_map);

    /* ==================== 阶段 C：建立 DEX/VMP 运行对象 ====================== */

    DexRuntime dex;
    memset(&dex, 0, sizeof(dex));
    dex.dex_base = real_file.data;
    dex.header = real_header;
    dex.opcode_map = plain_map;
    dex.opcode_map_rows = lm.encrypted_map_length / 256; /* 100 */
    dex.thunk_stride = 0x88;

    /* 真 SO 使用 mmap RWX；模型只需要地址连续，便于 identity/stride 回查。 */
    dex.thunk_base = (uint8_t *)calloc(lm.record_count, dex.thunk_stride);

    /* ==================== 阶段 D：StubApp.interface11(2) ===================== */

    VmpRegistry registry;
    memset(&registry, 0, sizeof(registry));
    registry.dex = &dex;

    VmpMethodRecordRuntime *records[1] = { runtime_record };
    size_t registered = interface11_register_group_model(
        &registry, records, 1, ONCREATE_GROUP);
    if (registered != 1) return 7;

    /*
     * interface11 完成后：
     *   record+0x0C 从 group 2 变成 slot 0；
     *   dex.entries[0] = {&dex, runtime_record};
     *   MainActivity.onCreate 被 RegisterNatives 到 thunk_base+0*0x88。
     */

    /* ==================== 阶段 E：系统启动 Activity ========================= */

    VmpConfig config = {
        .fvp_is_one = 1,
        .mode = 3,
        .selector = ONCREATE_SELECTOR
    };

    JniRuntime jni = make_readable_jni_runtime_for_demo();

    /* 用符号值表示两个由 ART 提供的真实 JNI 引用。 */
    jobject main_activity_this = (jobject)(uintptr_t)0x11111111;
    jobject bundle             = (jobject)(uintptr_t)0x22222222;

    uint64_t result = generated_oncreate_thunk_model(
        &dex,
        0,                       /* slot 0 */
        &jni,
        main_activity_this,      /* 原 JNI X1 */
        bundle,                  /* 原 JNI X2 */
        &config);

    /* onCreate 返回 void，所以通用返回 bits 为 0。 */
    printf("onCreate generic return = 0x%llx\n",
           (unsigned long long)result);

    return 0;
}

