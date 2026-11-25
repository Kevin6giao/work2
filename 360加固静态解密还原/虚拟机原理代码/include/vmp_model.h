#ifndef VMP_MODEL_H
#define VMP_MODEL_H

/*
 * 本工程是根据目标样本真实 SO 的 AArch64 静态反汇编整理出的“可读模型”。
 * 它不是通用脱壳器，也不追求直接编译；目标是让数据从 Java/DEX 进入 SO，
 * 再进入 VMP frame 的全过程可以像普通 C 项目一样逐文件阅读。
 *
 * 命名原则：
 *   1. 地址、偏移、计算式来自真实样本时，在注释中写出 IDA VA；
 *   2. 无符号函数使用 sub_XXXXX 原名，同时给一个语义化包装名；
 *   3. 尚不能从静态证据稳定命名的字段保留 opaque/reserved 名称；
 *   4. jobject/JNIEnv 等仅用不透明指针表达，不依赖真实 jni.h。
 */

#include <stddef.h>
#include <stdint.h>

typedef void *jobject;
typedef void *jclass;
typedef void *jmethodID;
typedef void *jfieldID;
typedef struct JNIEnvLike JNIEnvLike;

typedef union JValueLike {
    uint8_t  z;
    int8_t   b;
    uint16_t c;
    int16_t  s;
    int32_t  i;
    int64_t  j;
    float    f;
    double   d;
    jobject  l;
} JValueLike;

/* --------------------------- DEX 固定格式 --------------------------- */

typedef struct DexHeaderView {
    const uint8_t *base;
    size_t physical_size;

    uint32_t file_size;
    uint32_t map_off;
    uint32_t string_ids_size;
    uint32_t string_ids_off;
    uint32_t type_ids_size;
    uint32_t type_ids_off;
    uint32_t proto_ids_size;
    uint32_t proto_ids_off;
    uint32_t field_ids_size;
    uint32_t field_ids_off;
    uint32_t method_ids_size;
    uint32_t method_ids_off;
    uint32_t class_defs_size;
    uint32_t class_defs_off;
    uint32_t data_size;
    uint32_t data_off;
} DexHeaderView;

/* method_id_item 固定 8 字节。 */
typedef struct DexMethodIdView {
    uint16_t class_idx;
    uint16_t proto_idx;
    uint32_t name_idx;
} DexMethodIdView;

/* proto_id_item 固定 12 字节。 */
typedef struct DexProtoIdView {
    uint32_t shorty_idx;
    uint32_t return_type_idx;
    uint32_t parameters_off;
} DexProtoIdView;

/* code_item 的前 16 字节；insns 紧随其后。 */
typedef struct DexCodeItemView {
    const uint8_t *address;
    uint16_t registers_size;
    uint16_t ins_size;
    uint16_t outs_size;
    uint16_t tries_size;
    uint32_t debug_info_off;
    uint32_t insns_size;
    const uint16_t *encrypted_insns;
} DexCodeItemView;

/* -------------------------- lm v3 附加块 --------------------------- */

typedef struct LmBlockView {
    size_t file_offset;             /* 本样本 0x42B878 */
    uint8_t version;                /* 3 */
    uint32_t encrypted_length;      /* 0x641C */
    uint8_t outer_xor_byte;         /* 从 DEX+0x60 派生，本样本 0x31 */
    uint8_t *plain_payload;         /* 外层 XOR 后的 payload */

    uint32_t record_count;
    size_t record_count_offset;     /* payload 内偏移，本样本 0x14 */
    uint8_t *encrypted_map_table;   /* payload+0x18 */
    uint32_t encrypted_map_length;  /* 0x6400 */
} LmBlockView;

/* 磁盘记录实际是 0x14 + extra_count*2 字节的变长结构。 */
typedef struct LmMethodRecordDiskView {
    uint32_t method_idx;            /* +0x00，本样本 1891 */
    uint32_t flags;                 /* +0x04 */
    uint32_t code_off;              /* +0x08，本样本 0x37B0D0 */
    uint32_t group;                 /* +0x0C，本样本 2 */
    uint32_t extra_u16_count;       /* +0x10，本样本 0 */
    const uint16_t *extra;
} LmMethodRecordDiskView;

/*
 * sub_BAC64 构造的运行时记录约 0x68 字节。
 * 只给已经由指令确认的字段命名；空白部分不能因为本样本恰好为 0 就猜用途。
 */
typedef struct VmpMethodRecordRuntime {
    uint32_t method_idx;            /* +0x00 */
    uint32_t flags;                 /* +0x04 */
    uint32_t code_off;              /* +0x08 */
    uint32_t group_or_thunk_slot;   /* +0x0C：初始化前 group，之后 slot */
    uint32_t extra_u16_count;       /* +0x10 */
    uint8_t opaque_14_27[0x14];
    uint32_t declaring_class_idx;   /* +0x28 */
    uint8_t opaque_2c_67[0x3C];
} VmpMethodRecordRuntime;

/* sub_BF614 维护的向量元素固定 16 字节。 */
typedef struct VmpEntryPair {
    struct DexRuntime *dex;
    VmpMethodRecordRuntime *record;
} VmpEntryPair;

typedef struct VmpRegistry {
    struct DexRuntime *dex;
    VmpEntryPair *items;
    size_t count;
    size_t capacity;
} VmpRegistry;

/* -------------------------- 映射表及配置 --------------------------- */

typedef struct VmpConfig {
    /* 真实对象中还有很多配置项；这里只保留本调用链确实读取的内容。 */
    uint8_t fvp_is_one;
    uint8_t mode;                   /* sub_7DF0C 的模式，本样本为 3 */
    uint8_t selector;               /* 真实单例 +0x28，本样本为 0x69 */
} VmpConfig;

typedef struct DexRuntime {
    /* 真实 SO 中 [dex_object+0] 是 dex_base。 */
    const uint8_t *dex_base;
    DexHeaderView header;

    /* 下列两项对应 sub_7DF0C 读取的真实对象 +0x150/+0x158。 */
    uint8_t *opcode_map;            /* 100*256 解密表 */
    uint32_t opcode_map_rows;       /* 100 */

    VmpEntryPair *entries;
    size_t entry_count;

    uint8_t *thunk_base;
    size_t thunk_stride;            /* 0x88 */
} DexRuntime;

/* -------------------------- AArch64 JNI ABI ----------------------- */

/*
 * thunk 在自身栈上构造的标准 AArch64 va_list。
 * 字段偏移严格对应模板 0x186EE8 的存储次序。
 */
typedef struct AArch64VaList {
    uint8_t *stack;                 /* +0x00：原 SP */
    uint8_t *gr_top;                /* +0x08：通用寄存器保存区顶部 */
    uint8_t *vr_top;                /* +0x10：SIMD 保存区顶部 */
    int32_t gr_offs;                /* +0x18：初始 -56 */
    int32_t vr_offs;                /* +0x1C：初始 -128 */
} AArch64VaList;

/*
 * 这是便于阅读的 thunk 栈模型，不要求 C 编译器生成与模板完全相同的栈布局。
 * 原模板实际保存 X1..X7 和 Q0..Q7，再让 va_list 指向保存区。
 */
typedef struct ThunkSavedArguments {
    uint8_t vector_register_save_area[0x80];
    uint64_t x1_to_x7[7];
    AArch64VaList ap;
} ThunkSavedArguments;

/* -------------------------- VMP frame ----------------------------- */

typedef struct ObjectSlot {
    jobject ref;                    /* +0x00 */
    uint32_t state;                 /* +0x08，初始 1 */
    uint32_t reserved;              /* +0x0C */
} ObjectSlot;

typedef struct OpaqueHelperObject {
    uint8_t bytes[0x18];
} OpaqueHelperObject;

/* sub_57758 构造的 0x80 字节对象。 */
typedef struct VmpFrame {
    struct VmpFrame *parent;        /* +0x00 */
    struct VmpFrame *child;         /* +0x08 */
    struct JniRuntime *jni;         /* +0x10 */
    uint32_t register_count;        /* +0x18 */
    uint32_t pad_1c;
    DexCodeItemView *code_item;     /* +0x20 */
    uint32_t frame_flags;           /* +0x28 */
    uint32_t pad_2c;
    uint32_t *vreg32;               /* +0x30 */
    ObjectSlot **vreg_ref;          /* +0x38 */
    uint64_t reserved_40;           /* +0x40 */
    uint8_t decode_seed;            /* +0x48 */
    uint8_t selector;               /* +0x49 */
    uint16_t reserved_4a;
    uint32_t method_idx;            /* +0x4C */
    OpaqueHelperObject helper_a;    /* +0x50 */
    OpaqueHelperObject helper_b;    /* +0x68 */
} VmpFrame;

/* 0x7DD94 分配的 0x20 字节对象。 */
typedef struct DecodeContext {
    const uint8_t *pc;              /* +0x00，指向加密 code unit */
    uint8_t key;                    /* +0x08 */
    uint8_t reserved_09_0f[7];
    DexRuntime *dex;                /* +0x10 */
    uint32_t execution_tag;         /* +0x18，不误命名为 selector */
    uint32_t reserved_1c;
} DecodeContext;

/* -------------------------- JNI 语义包装 --------------------------- */

/*
 * 真实 SO 通过一层大型虚表包装 JNIEnv。这里把本 onCreate 需要的语义化接口列出，
 * 以便 handler 代码能清楚表达“VM 最终调用了什么”。
 */
typedef struct JniRuntime {
    JNIEnvLike *env;

    void (*call_static_void)(struct JniRuntime *, uint32_t method_idx,
                             const JValueLike *args, size_t argc);
    void (*call_nonvirtual_void)(struct JniRuntime *, jobject receiver,
                                 uint32_t method_idx,
                                 const JValueLike *args, size_t argc);
    void (*call_virtual_void)(struct JniRuntime *, jobject receiver,
                              uint32_t method_idx,
                              const JValueLike *args, size_t argc);
    jobject (*call_virtual_object)(struct JniRuntime *, jobject receiver,
                                   uint32_t method_idx,
                                   const JValueLike *args, size_t argc);
    int32_t (*get_static_int_field)(struct JniRuntime *, uint32_t field_idx);
    void (*set_object_field)(struct JniRuntime *, jobject receiver,
                             uint32_t field_idx, jobject value);
    jobject (*check_cast)(struct JniRuntime *, jobject value,
                          uint32_t type_idx);
    jobject (*alloc_object)(struct JniRuntime *, uint32_t type_idx);
    void (*delete_managed_ref)(struct JniRuntime *, jobject ref);
} JniRuntime;

/* invoke handler 产生的结果先放 pending result，再由 move-result 取走。 */
typedef struct VmPendingResult {
    JValueLike value;
    char shorty_type;               /* 'V','L','I' 等 */
    uint8_t valid;
} VmPendingResult;

typedef struct VmExecutionState {
    JniRuntime *jni;
    DexRuntime *dex;
    VmpFrame *frame;
    DecodeContext *decode;
    VmPendingResult pending;
    uint8_t returned;
    uint64_t return_bits;
} VmExecutionState;

/* -------------------------- 样本已确认索引 ------------------------- */

enum OnCreateDexIndex {
    METHOD_ACTIVITY_ON_CREATE       = 269,
    METHOD_BUTTON_SET_ON_CLICK      = 624,
    METHOD_MAIN_FIND_VIEW_BY_ID     = 1890,
    METHOD_MAIN_SET_CONTENT_VIEW    = 1892,
    METHOD_MAIN_1_INIT              = 1885,
    METHOD_STUBAPP_MARK             = 6283,

    FIELD_MAIN_BUTTON_TEST          = 792,
    FIELD_MAIN_EDIT_TEXT_INPUT      = 793,
    FIELD_R_ID_BUTTON_TEST          = 814,
    FIELD_R_ID_EDIT_TEXT_INPUT      = 815,
    FIELD_R_LAYOUT_ACTIVITY_MAIN    = 816,

    TYPE_BUTTON                     = 152,
    TYPE_EDIT_TEXT                  = 153,
    TYPE_MAIN_ACTIVITY_1            = 474
};

enum OnCreateSampleValue {
    ONCREATE_METHOD_IDX             = 1891,
    ONCREATE_PROTO_IDX              = 1942,
    ONCREATE_NAME_IDX               = 11063,
    ONCREATE_DECLARING_CLASS_IDX    = 475,
    ONCREATE_CODE_OFF               = 0x37B0D0,
    ONCREATE_REGISTERS_SIZE         = 3,
    ONCREATE_INS_SIZE               = 2,
    ONCREATE_OUTS_SIZE              = 2,
    ONCREATE_INSNS_SIZE             = 40,
    ONCREATE_GROUP                  = 2,
    ONCREATE_SELECTOR               = 0x69,
    ONCREATE_MAPPING_ROW            = 5,
    ONCREATE_FRAME_SEED             = 0x84,
    ONCREATE_CONTEXT_KEY            = 0xA8
};

/* -------------------------- 跨文件接口 ----------------------------- */

uint16_t read_u16_le(const uint8_t *p);
uint32_t read_u32_le(const uint8_t *p);
int dex_open_view(const uint8_t *bytes, size_t size, DexHeaderView *out);
DexMethodIdView dex_get_method_id(const DexHeaderView *dex, uint32_t method_idx);
DexCodeItemView dex_get_code_item(const DexHeaderView *dex, uint32_t code_off);

int lm_open_and_decrypt(const DexHeaderView *dex, LmBlockView *out);
int lm_get_record(const LmBlockView *lm, uint32_t index,
                  LmMethodRecordDiskView *out);
VmpMethodRecordRuntime *runtime_record_from_disk(
    const DexHeaderView *dex, const LmMethodRecordDiskView *disk);

size_t locate_shell_raw_config(const uint8_t *shell_dex, size_t shell_size,
                               const uint8_t **raw_begin);
void derive_table_key(const uint8_t *raw, size_t len,
                      uint32_t *seed_in_out, uint8_t out_key[16]);
void decrypt_modified_rc4(const uint8_t *input, size_t len,
                          const uint8_t key[16], uint8_t *output);

uint16_t decode_opcode_unit(uint16_t raw, uint8_t key, int fvp_is_one);
uint16_t decode_operand_unit(uint16_t raw, uint8_t key, int fvp_is_one);
uint16_t decode_reference_unit(uint16_t raw, uint8_t key);
uint8_t map_vm_opcode(const DecodeContext *ctx, const VmpConfig *config,
                      uint16_t decoded_unit);

VmpFrame *vmp_frame_create(JniRuntime *jni, DexCodeItemView *code_item);
void vmp_frame_put_object(VmpFrame *frame, uint32_t vreg, jobject ref);
void vmp_frame_put_i32(VmpFrame *frame, uint32_t vreg, int32_t value);
jobject vmp_frame_get_object(VmpFrame *frame, uint32_t vreg);
int32_t vmp_frame_get_i32(VmpFrame *frame, uint32_t vreg);
void vmp_frame_destroy(VmpFrame *frame);

void marshal_instance_method_arguments(VmpFrame *frame,
                                       const DexHeaderView *dex,
                                       DexMethodIdView method,
                                       AArch64VaList *args);

size_t interface11_register_group_model(
    VmpRegistry *registry,
    VmpMethodRecordRuntime **all_records,
    size_t all_count,
    uint32_t requested_group);
uint64_t generated_oncreate_thunk_model(
    DexRuntime *dex,
    size_t slot,
    JniRuntime *jni,
    jobject activity_this,
    jobject bundle,
    const VmpConfig *config);

/* 用户要求解释器入口只做占位：实现位于 06_interpreter_placeholder.c。 */
uint64_t vmp_interpreter_entry_placeholder(JniRuntime *jni,
                                           DexRuntime *dex,
                                           VmpFrame *frame);

/* 为讲清 onCreate，handler 语义在解释器之外单独逐条展开。 */
void explain_oncreate_handlers(VmExecutionState *vm);

#endif
