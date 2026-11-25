#include "../include/vmp_model.h"

#include <stdlib.h>
#include <string.h>

/* 03 文件导出的教学辅助函数。 */
extern uint64_t thunk_take_next_general_argument(AArch64VaList *args);

VmpFrame *vmp_frame_create(JniRuntime *jni, DexCodeItemView *code_item) {
    if (!jni || !code_item || code_item->registers_size == 0) return NULL;

    /* sub_53584 先 operator new(0x80)，再调用 sub_57758。 */
    VmpFrame *f = (VmpFrame *)calloc(1, sizeof(VmpFrame));
    if (!f) return NULL;

    f->jni = jni;
    f->register_count = code_item->registers_size;
    f->code_item = code_item;

    /* sub_57758：两个数组分别按 count*4 和 count*8 分配并清零。 */
    f->vreg32 = (uint32_t *)calloc(f->register_count, sizeof(uint32_t));
    f->vreg_ref = (ObjectSlot **)calloc(f->register_count,
                                        sizeof(ObjectSlot *));
    if (!f->vreg32 || !f->vreg_ref) {
        free(f->vreg32);
        free(f->vreg_ref);
        free(f);
        return NULL;
    }
    return f;
}

void vmp_frame_put_i32(VmpFrame *f, uint32_t vreg, int32_t value) {
    if (!f || vreg >= f->register_count) return;
    f->vreg32[vreg] = (uint32_t)value;
}

int32_t vmp_frame_get_i32(VmpFrame *f, uint32_t vreg) {
    if (!f || vreg >= f->register_count) return 0;
    return (int32_t)f->vreg32[vreg];
}

void vmp_frame_put_object(VmpFrame *f, uint32_t vreg, jobject ref) {
    if (!f || vreg >= f->register_count) return;

    ObjectSlot *slot = f->vreg_ref[vreg];
    if (slot && slot->ref == ref) {
        /* sub_55414 的“同一引用快速路径”。 */
        f->vreg32[vreg] = (uint32_t)(uintptr_t)ref;
        return;
    }

    if (!slot) {
        slot = (ObjectSlot *)calloc(1, sizeof(ObjectSlot));
        f->vreg_ref[vreg] = slot;
    }

    slot->ref = ref;
    slot->state = 1;
    f->vreg32[vreg] = (uint32_t)(uintptr_t)ref;
}

jobject vmp_frame_get_object(VmpFrame *f, uint32_t vreg) {
    if (!f || vreg >= f->register_count || !f->vreg_ref[vreg]) return NULL;
    return f->vreg_ref[vreg]->ref;
}

void vmp_frame_destroy(VmpFrame *f) {
    if (!f) return;

    /*
     * sub_554D8 会先去重：不同 vreg 可能指向同一个 ObjectSlot。
     * 这里保留相同语义，避免重复释放 JNI 引用和堆对象。
     */
    for (uint32_t i = 0; i < f->register_count; ++i) {
        ObjectSlot *slot = f->vreg_ref[i];
        if (!slot) continue;

        for (uint32_t j = i + 1; j < f->register_count; ++j) {
            if (f->vreg_ref[j] == slot) f->vreg_ref[j] = NULL;
        }

        if (slot->ref && f->jni->delete_managed_ref)
            f->jni->delete_managed_ref(f->jni, slot->ref);
        free(slot);
        f->vreg_ref[i] = NULL;
    }

    free(f->vreg32);
    free(f->vreg_ref);
    free(f);
}

/*
 * 真 SO 对任意 proto 的规则：
 *   instance this    -> 1 个 slot
 *   L / [            -> 1 个 jobject slot
 *   J / D            -> 2 个 Dalvik slot
 *   其他 primitive   -> 1 个 slot
 *
 * 本函数特化展示已确认的 onCreate(Bundle)V，同时把“为什么目标是 v1/v2”算出来。
 */
void marshal_instance_method_arguments(VmpFrame *frame,
                                       const DexHeaderView *dex,
                                       DexMethodIdView method,
                                       AArch64VaList *args) {
    (void)dex;

    uint32_t register_count = frame->code_item->registers_size; /* 3 */
    uint32_t ins_count      = frame->code_item->ins_size;       /* 2 */
    uint32_t input_base     = register_count - ins_count;       /* 1 */

    /*
     * 第一次通用 va_arg：thunk 保存区中的原 X1，即 JNI 实例对象 this。
     * 真 SO 在 0x54780/0x54790 附近调用 sub_55414。
     */
    jobject instance = (jobject)(uintptr_t)
        thunk_take_next_general_argument(args);
    vmp_frame_put_object(frame, input_base, instance);          /* v1 */

    /*
     * method.proto_idx=1942，经 proto/type_list 解析只有一个 L 类型参数 Bundle。
     * 第二次通用 va_arg 取原 X2，并写入下一个 Dalvik slot。
     */
    if (method.proto_idx == ONCREATE_PROTO_IDX) {
        jobject bundle = (jobject)(uintptr_t)
            thunk_take_next_general_argument(args);
        vmp_frame_put_object(frame, input_base + 1, bundle);     /* v2 */
    }

    /* v0 没有输入，calloc 后保持 0，供 new-instance MainActivity$1 使用。 */
}

