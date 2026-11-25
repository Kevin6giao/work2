#include "../include/vmp_model.h"

#include <string.h>

/*
 * 本文件用 VmpFrame 的 v0/v1/v2 重写 18 个 handler 的效果。
 * 与 05 文件的“直接 C 展开”不同，这里保留 pending-result 和虚拟寄存器，
 * 更接近真实 SO 解释器 handler 的工作方式。
 */

static void h_invoke_static_mark(VmExecutionState *vm) {
    vm->jni->call_static_void(vm->jni, METHOD_STUBAPP_MARK, NULL, 0);
    vm->pending.valid = 0;
}

static void h_invoke_super_activity_oncreate(VmExecutionState *vm) {
    JValueLike a[1];
    jobject receiver = vmp_frame_get_object(vm->frame, 1); /* v1=this */
    a[0].l = vmp_frame_get_object(vm->frame, 2);            /* v2=Bundle */
    vm->jni->call_nonvirtual_void(vm->jni, receiver,
                                  METHOD_ACTIVITY_ON_CREATE, a, 1);
    vm->pending.valid = 0;
}

static void h_sget_i32(VmExecutionState *vm, uint32_t dst,
                       uint32_t field_idx) {
    int32_t value = vm->jni->get_static_int_field(vm->jni, field_idx);
    vmp_frame_put_i32(vm->frame, dst, value);
}

static void h_invoke_set_content_view(VmExecutionState *vm) {
    JValueLike a[1];
    a[0].i = vmp_frame_get_i32(vm->frame, 2);
    vm->jni->call_virtual_void(vm->jni,
                               vmp_frame_get_object(vm->frame, 1),
                               METHOD_MAIN_SET_CONTENT_VIEW, a, 1);
    vm->pending.valid = 0;
}

static void h_invoke_find_view_by_id(VmExecutionState *vm) {
    JValueLike a[1];
    a[0].i = vmp_frame_get_i32(vm->frame, 2);
    vm->pending.value.l = vm->jni->call_virtual_object(
        vm->jni,
        vmp_frame_get_object(vm->frame, 1),
        METHOD_MAIN_FIND_VIEW_BY_ID,
        a, 1);
    vm->pending.shorty_type = 'L';
    vm->pending.valid = 1;
}

static void h_move_result_object(VmExecutionState *vm, uint32_t dst) {
    if (!vm->pending.valid || vm->pending.shorty_type != 'L') return;
    vmp_frame_put_object(vm->frame, dst, vm->pending.value.l);
    memset(&vm->pending, 0, sizeof(vm->pending));
}

static void h_check_cast(VmExecutionState *vm, uint32_t reg,
                         uint32_t type_idx) {
    jobject value = vmp_frame_get_object(vm->frame, reg);
    value = vm->jni->check_cast(vm->jni, value, type_idx);
    vmp_frame_put_object(vm->frame, reg, value);
}

static void h_iput_object(VmExecutionState *vm,
                          uint32_t value_reg,
                          uint32_t object_reg,
                          uint32_t field_idx) {
    vm->jni->set_object_field(vm->jni,
                              vmp_frame_get_object(vm->frame, object_reg),
                              field_idx,
                              vmp_frame_get_object(vm->frame, value_reg));
}

static void h_new_instance(VmExecutionState *vm, uint32_t dst,
                           uint32_t type_idx) {
    jobject obj = vm->jni->alloc_object(vm->jni, type_idx);
    vmp_frame_put_object(vm->frame, dst, obj);
}

static void h_invoke_listener_init(VmExecutionState *vm) {
    JValueLike a[1];
    jobject listener = vmp_frame_get_object(vm->frame, 0);
    a[0].l = vmp_frame_get_object(vm->frame, 1);
    vm->jni->call_nonvirtual_void(vm->jni, listener,
                                  METHOD_MAIN_1_INIT, a, 1);
    vm->pending.valid = 0;
}

static void h_invoke_set_listener(VmExecutionState *vm) {
    JValueLike a[1];
    jobject button = vmp_frame_get_object(vm->frame, 2);
    a[0].l = vmp_frame_get_object(vm->frame, 0);
    vm->jni->call_virtual_void(vm->jni, button,
                               METHOD_BUTTON_SET_ON_CLICK, a, 1);
    vm->pending.valid = 0;
}

static void h_return_void(VmExecutionState *vm) {
    vm->returned = 1;
    vm->return_bits = 0;
}

void explain_oncreate_handlers(VmExecutionState *vm) {
    /*
     * 真实解释器由 ctx->pc 取密文、解 opcode 后跳到 handler。
     * 此函数按照已静态还原的 PC 顺序直接调用对应语义，目的是单步观察寄存器变化。
     */

    h_invoke_static_mark(vm);                                      /* PC 0 */
    h_invoke_super_activity_oncreate(vm);                          /* PC 3 */
    h_sget_i32(vm, 2, FIELD_R_LAYOUT_ACTIVITY_MAIN);               /* PC 6 */
    h_invoke_set_content_view(vm);                                 /* PC 8 */
    h_sget_i32(vm, 2, FIELD_R_ID_EDIT_TEXT_INPUT);                 /* PC 11 */
    h_invoke_find_view_by_id(vm);                                  /* PC 13 */
    h_move_result_object(vm, 2);                                   /* PC 16 */
    h_check_cast(vm, 2, TYPE_EDIT_TEXT);                           /* PC 17 */
    h_iput_object(vm, 2, 1, FIELD_MAIN_EDIT_TEXT_INPUT);           /* PC 19 */
    h_sget_i32(vm, 2, FIELD_R_ID_BUTTON_TEST);                     /* PC 21 */
    h_invoke_find_view_by_id(vm);                                  /* PC 23 */
    h_move_result_object(vm, 2);                                   /* PC 26 */
    h_check_cast(vm, 2, TYPE_BUTTON);                              /* PC 27 */
    h_iput_object(vm, 2, 1, FIELD_MAIN_BUTTON_TEST);               /* PC 29 */
    h_new_instance(vm, 0, TYPE_MAIN_ACTIVITY_1);                   /* PC 31 */
    h_invoke_listener_init(vm);                                    /* PC 33 */
    h_invoke_set_listener(vm);                                     /* PC 36 */
    h_return_void(vm);                                             /* PC 39 */
}

