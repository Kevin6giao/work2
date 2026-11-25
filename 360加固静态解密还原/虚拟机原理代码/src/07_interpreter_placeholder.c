#include "../include/vmp_model.h"

#include <string.h>

/*
 * 用户要求：虚拟机解释器入口本身只写占位。
 *
 * 真调用对应 sub_61900(jni_runtime, dex_object, frame)。在进入这里之前，以下数据
 * 已经全部准备好：
 *
 *   dex->dex_base             真实 DEX 内存基址
 *   dex->opcode_map           由壳配置 key + 修改 RC4 解出的 100*256 表
 *   dex->opcode_map_rows      100
 *   frame->code_item          dex_base+0x37B0D0
 *   frame->vreg_ref[1]        MainActivity this
 *   frame->vreg_ref[2]        Bundle
 *   frame->decode_seed        0x84
 *   frame->selector           0x69
 *   frame->method_idx         1891
 *
 * 真解释器会在 0x7DD94 构造下面的 DecodeContext，然后进入 0x62118 调度环。
 */
uint64_t vmp_interpreter_entry_placeholder(JniRuntime *jni,
                                           DexRuntime *dex,
                                           VmpFrame *frame) {
    DecodeContext context;
    memset(&context, 0, sizeof(context));

    context.pc = frame->code_item->address + 0x10;
    context.key = (uint8_t)(frame->decode_seed ^ 0x2C);
    context.dex = dex;
    context.execution_tag = frame->method_idx;

    VmExecutionState state;
    memset(&state, 0, sizeof(state));
    state.jni = jni;
    state.dex = dex;
    state.frame = frame;
    state.decode = &context;

    /*
     * 真正的实现应是：
     *
     * while (!state.returned) {
     *     raw = read_u16_le(context.pc);
     *     decoded = decode_opcode_unit(raw, context.key, config.fvp_is_one);
     *     vm_opcode = map_vm_opcode(&context, &config, decoded);
     *     handler = select_compact_or_extended_handler(vm_opcode);
     *     handler(&state);  // handler 自行解后续 operand/reference unit 并推进 pc
     * }
     *
     * 按要求这里不复刻整个大型解释器。若要观察本 onCreate 的 handler 效果，
     * 阅读/调用 06_handlers_for_oncreate.c 的 explain_oncreate_handlers(&state)。
     */
    (void)state;
    return 0;
}

