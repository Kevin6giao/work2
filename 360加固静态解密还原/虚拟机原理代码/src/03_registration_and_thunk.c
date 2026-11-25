#include "../include/vmp_model.h"

#include <stdlib.h>
#include <string.h>

/*
 * 这一文件对应：
 *   StubApp.interface11(2)
 *     -> sub_555FC
 *     -> sub_55700
 *     -> sub_BF614
 *     -> sub_BFC30
 *     -> RegisterNatives(MainActivity.onCreate, generatedThunk)
 *
 * 真 SO 是在 Android 上 mmap(PROT_RWX) 后复制 AArch64 模板。
 * 本原理工程不生成可执行机器码，只完整保留“记录怎样变成 slot、slot 怎样标识方法”的逻辑。
 */

typedef struct NativeMethodLike {
    const char *name;
    const char *signature;
    void *function;
} NativeMethodLike;

static size_t registry_append(VmpRegistry *r,
                              VmpMethodRecordRuntime *record) {
    if (r->count == r->capacity) {
        size_t new_capacity = r->capacity ? r->capacity * 2 : 4;
        r->items = (VmpEntryPair *)realloc(
            r->items, new_capacity * sizeof(VmpEntryPair));
        r->capacity = new_capacity;
    }

    size_t slot = r->count++;
    r->items[slot].dex = r->dex;
    r->items[slot].record = record;

    /*
     * sub_BF614 的关键副作用：+0x0C 原先保存 group，
     * 方法被放入向量后覆盖为 thunk slot。
     */
    record->group_or_thunk_slot = (uint32_t)slot;
    return slot;
}

/*
 * 真实 thunk 模板的 0x88 字节逻辑布局：
 *
 *   template+0x00  保存寄存器并构造 va_list
 *   template+0x4C  ADR X0, template+0x6C
 *   template+0x50  LDR X28, [patched target]
 *   template+0x54  BLR X28
 *   template+0x58  FMOV D0,X0
 *   template+0x64  RET
 *   template+0x68  目标函数/占位数据
 *   template+0x6C  被 ADR 取到的 slot identity
 *
 * sub_55310 不是从 identity 处读取 method_idx，而是用地址差计算 slot。
 */
static void *identity_for_slot(DexRuntime *dex, size_t slot) {
    return dex->thunk_base + slot * dex->thunk_stride + 0x6C;
}

static size_t slot_from_identity(DexRuntime *dex, const void *identity) {
    const uint8_t *first_identity = dex->thunk_base + 0x6C;
    const uint8_t *p = (const uint8_t *)identity;
    if (p < first_identity) return (size_t)-1;

    size_t delta = (size_t)(p - first_identity);
    if (delta % dex->thunk_stride != 0) return (size_t)-1;
    size_t slot = delta / dex->thunk_stride;
    if (slot >= dex->entry_count) return (size_t)-1;
    return slot;
}

static VmpEntryPair lookup_method_by_thunk(DexRuntime *dex,
                                           const void *identity) {
    VmpEntryPair none = {0, 0};
    size_t slot = slot_from_identity(dex, identity);
    if (slot == (size_t)-1) return none;
    return dex->entries[slot];
}

/*
 * C 无法可移植地伪造“当前函数的 AArch64 X1..X7 保存区”，所以用一个显式快照结构
 * 表达模板完成后的状态。这个函数对应 thunk 在 BLR sub_53584 前已经做完的工作。
 */
static void explain_build_aarch64_va_list(
    ThunkSavedArguments *saved,
    jobject original_x1_this,
    jobject original_x2_bundle) {

    memset(saved, 0, sizeof(*saved));
    saved->x1_to_x7[0] = (uint64_t)(uintptr_t)original_x1_this;
    saved->x1_to_x7[1] = (uint64_t)(uintptr_t)original_x2_bundle;

    /*
     * 真模板：gr_top=SP+0xC0，gr_offs=-56，二者相加指向 SP+0x88=X1。
     * 此处数组布局不同，但保持“第一个 va_arg 是 X1、第二个是 X2”的等价关系。
     */
    saved->ap.stack   = NULL;
    saved->ap.gr_top  = (uint8_t *)&saved->x1_to_x7[7];
    saved->ap.vr_top  = saved->vector_register_save_area + 0x80;
    saved->ap.gr_offs = -(int32_t)(7 * sizeof(uint64_t));
    saved->ap.vr_offs = -128;
}

/* 只演示 AArch64 va_arg 对通用寄存器参数的消费方式。 */
static uint64_t aarch64_va_arg_general(AArch64VaList *ap) {
    if (ap->gr_offs < 0) {
        uint8_t *address = ap->gr_top + ap->gr_offs;
        ap->gr_offs += 8;
        return *(const uint64_t *)address;
    }

    uint64_t value = *(const uint64_t *)ap->stack;
    ap->stack += 8;
    return value;
}

/*
 * 统一 C 入口的语义原型。
 * 真地址 sub_53584；真 thunk 传参：X0=identity, X1=JNIEnv*, X2=va_list*。
 */
uint64_t unified_vmp_native_bridge(void *thunk_identity,
                                   JniRuntime *jni,
                                   AArch64VaList *args,
                                   DexRuntime *registry_owner,
                                   const VmpConfig *config) {
    VmpEntryPair pair = lookup_method_by_thunk(registry_owner, thunk_identity);
    if (!pair.dex || !pair.record) return 0;

    DexMethodIdView method =
        dex_get_method_id(&pair.dex->header, pair.record->method_idx);
    DexCodeItemView code =
        dex_get_code_item(&pair.dex->header, pair.record->code_off);

    VmpFrame *frame = vmp_frame_create(jni, &code);
    if (!frame) return 0;

    /*
     * 真入口先解析 method_id/proto_id，再按实例/静态和 shorty 消费 va_list。
     * 本调用为实例方法：(this, Bundle)，最终必须进入最后两个 Dalvik vreg。
     */
    marshal_instance_method_arguments(frame, &pair.dex->header, method, args);

    /* 0x5525C..0x55294 的精确低字节公式。 */
    frame->selector = config->selector;
    frame->decode_seed = (uint8_t)(
          config->selector
        ^ code.ins_size
        ^ pair.record->declaring_class_idx
        ^ code.registers_size
        ^ method.name_idx);
    frame->method_idx = pair.record->method_idx;

    /*
     * 对 onCreate：
     *   selector=0x69
     *   ins_size=2
     *   class_idx=475(低字节 DB)
     *   registers=3
     *   name_idx=11063(低字节 37)
     *   decode_seed=0x84
     *   context.key=0x84 XOR 0x2C=0xA8
     */

    uint64_t result = vmp_interpreter_entry_placeholder(jni, pair.dex, frame);
    vmp_frame_destroy(frame);
    return result;
}

/*
 * 该函数把一次真实 onCreate JNI 调用走过 thunk 的过程写成普通 C。
 * 真机器码还会保存 Q0..Q7，并在返回前 FMOV D0,X0；这里省略寄存器指令本身。
 */
uint64_t generated_oncreate_thunk_model(
    DexRuntime *dex,
    size_t slot,
    JniRuntime *jni,
    jobject activity_this,
    jobject bundle,
    const VmpConfig *config) {

    ThunkSavedArguments saved;
    explain_build_aarch64_va_list(&saved, activity_this, bundle);

    void *identity = identity_for_slot(dex, slot);
    return unified_vmp_native_bridge(identity, jni, &saved.ap, dex, config);
}

/*
 * interface11(2) 的原理模型。RegisterNatives 用注释表示，不依赖 Android。
 */
size_t interface11_register_group_model(
    VmpRegistry *registry,
    VmpMethodRecordRuntime **all_records,
    size_t all_count,
    uint32_t requested_group) {

    size_t registered = 0;
    for (size_t i = 0; i < all_count; ++i) {
        VmpMethodRecordRuntime *record = all_records[i];
        if (record->group_or_thunk_slot != requested_group) continue;

        size_t slot = registry_append(registry, record);
        ++registered;

        NativeMethodLike native = {
            .name = "onCreate", /* 真 SO 从 string_ids[name_idx] 解析 */
            .signature = "(Landroid/os/Bundle;)V", /* 真 SO 从 proto_id 生成 */
            .function = registry->dex->thunk_base + slot * 0x88
        };

        /*
         * 真调用：JNIEnv->RegisterNatives(MainActivityClass, &native, 1)。
         * 这里不执行，因为项目只解释 SO 的构造逻辑。
         */
        (void)native;
    }

    registry->dex->entries = registry->items;
    registry->dex->entry_count = registry->count;
    return registered;
}

/* 让后续源码能清楚看到通用参数读取的本质。 */
uint64_t thunk_take_next_general_argument(AArch64VaList *args) {
    return aarch64_va_arg_general(args);
}
