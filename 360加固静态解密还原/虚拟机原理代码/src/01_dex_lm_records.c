#include "../include/vmp_model.h"

#include <stdlib.h>
#include <string.h>

/*
 * 对应真实 SO 的“找到 DEX 固定表 + 解析 lm 保护记录”阶段。
 * 所有读操作都显式采用 little-endian，避免把文件结构误写成依赖编译器对齐的 C struct。
 */

uint16_t read_u16_le(const uint8_t *p) {
    return (uint16_t)p[0] | ((uint16_t)p[1] << 8);
}

uint32_t read_u32_le(const uint8_t *p) {
    return (uint32_t)p[0]
         | ((uint32_t)p[1] << 8)
         | ((uint32_t)p[2] << 16)
         | ((uint32_t)p[3] << 24);
}

int dex_open_view(const uint8_t *b, size_t size, DexHeaderView *out) {
    if (!b || !out || size < 0x70) return 0;
    if (memcmp(b, "dex\n", 4) != 0) return 0;

    memset(out, 0, sizeof(*out));
    out->base             = b;
    out->physical_size    = size;
    out->file_size        = read_u32_le(b + 0x20);
    out->map_off          = read_u32_le(b + 0x34);
    out->string_ids_size  = read_u32_le(b + 0x38);
    out->string_ids_off   = read_u32_le(b + 0x3C);
    out->type_ids_size    = read_u32_le(b + 0x40);
    out->type_ids_off     = read_u32_le(b + 0x44);
    out->proto_ids_size   = read_u32_le(b + 0x48);
    out->proto_ids_off    = read_u32_le(b + 0x4C);
    out->field_ids_size   = read_u32_le(b + 0x50);
    out->field_ids_off    = read_u32_le(b + 0x54);
    out->method_ids_size  = read_u32_le(b + 0x58);
    out->method_ids_off   = read_u32_le(b + 0x5C);
    out->class_defs_size  = read_u32_le(b + 0x60);
    out->class_defs_off   = read_u32_le(b + 0x64);
    out->data_size        = read_u32_le(b + 0x68);
    out->data_off         = read_u32_le(b + 0x6C);

    /*
     * 关键区别：header.file_size 是标准 DEX 的逻辑长度；本样本物理文件更长，
     * lm 块就在 data_off+data_size 之后。不能只把 file_size 当作可读上限。
     */
    if (out->file_size > size) return 0;
    if ((uint64_t)out->data_off + out->data_size > size) return 0;
    return 1;
}

DexMethodIdView dex_get_method_id(const DexHeaderView *dex, uint32_t index) {
    DexMethodIdView m = {0, 0, 0};
    if (!dex || index >= dex->method_ids_size) return m;

    const uint8_t *p = dex->base + dex->method_ids_off + (size_t)index * 8;
    m.class_idx = read_u16_le(p + 0);
    m.proto_idx = read_u16_le(p + 2);
    m.name_idx  = read_u32_le(p + 4);
    return m;
}

DexCodeItemView dex_get_code_item(const DexHeaderView *dex, uint32_t code_off) {
    DexCodeItemView c;
    memset(&c, 0, sizeof(c));
    if (!dex || code_off == 0 || (uint64_t)code_off + 16 > dex->physical_size)
        return c;

    const uint8_t *p = dex->base + code_off;
    c.address          = p;
    c.registers_size   = read_u16_le(p + 0);
    c.ins_size         = read_u16_le(p + 2);
    c.outs_size        = read_u16_le(p + 4);
    c.tries_size       = read_u16_le(p + 6);
    c.debug_info_off   = read_u32_le(p + 8);
    c.insns_size       = read_u32_le(p + 12);
    c.encrypted_insns  = (const uint16_t *)(p + 16);

    if ((uint64_t)code_off + 16 + (uint64_t)c.insns_size * 2 > dex->physical_size)
        memset(&c, 0, sizeof(c));
    return c;
}

int lm_open_and_decrypt(const DexHeaderView *dex, LmBlockView *out) {
    if (!dex || !out) return 0;
    memset(out, 0, sizeof(*out));

    /* sub_BAC64 使用 data_off+data_size 定位，而不是搜索字符串 "lm"。 */
    size_t lm_off = (size_t)dex->data_off + dex->data_size;
    if (lm_off + 8 > dex->physical_size) return 0;

    const uint8_t *lm = dex->base + lm_off;
    if (lm[0] != 'l' || lm[1] != 'm' || lm[2] != 0) return 0;
    if (lm[3] < 1 || lm[3] > 3) return 0;

    uint32_t encrypted_len = read_u32_le(lm + 4);
    if ((uint64_t)lm_off + 8 + encrypted_len > dex->physical_size) return 0;

    uint8_t *plain = (uint8_t *)malloc(encrypted_len);
    if (!plain) return 0;

    /*
     * IDA sub_BAC64：LDRB DEX+0x60 -> ADD #1 -> EOR payload byte。
     * 本样本 class_defs_size 的低字节是 0x30，所以得到 0x31。
     */
    uint8_t xor_byte = (uint8_t)(dex->base[0x60] + 1);
    for (uint32_t i = 0; i < encrypted_len; ++i)
        plain[i] = lm[8 + i] ^ xor_byte;

    if (encrypted_len < 8) {
        free(plain);
        return 0;
    }

    /*
     * payload 尾部最后 4 字节保存 tail_len。
     * record_count 位于：len - tail_len - 8；
     * tail/table 位于：  len - tail_len - 4。
     */
    uint32_t tail_len = read_u32_le(plain + encrypted_len - 4);
    if ((uint64_t)tail_len + 8 > encrypted_len) {
        free(plain);
        return 0;
    }

    size_t count_off = encrypted_len - tail_len - 8;
    size_t tail_off  = encrypted_len - tail_len - 4;

    out->file_offset            = lm_off;
    out->version                = lm[3];
    out->encrypted_length       = encrypted_len;
    out->outer_xor_byte         = xor_byte;
    out->plain_payload          = plain;
    out->record_count_offset    = count_off;
    out->record_count           = read_u32_le(plain + count_off);
    out->encrypted_map_table    = plain + tail_off;
    out->encrypted_map_length   = tail_len;
    return 1;
}

int lm_get_record(const LmBlockView *lm, uint32_t wanted,
                  LmMethodRecordDiskView *out) {
    if (!lm || !out || wanted >= lm->record_count) return 0;

    size_t p = 0;
    for (uint32_t i = 0; i < lm->record_count; ++i) {
        if (p + 0x14 > lm->record_count_offset) return 0;
        const uint8_t *r = lm->plain_payload + p;
        uint32_t extra_count = read_u32_le(r + 0x10);
        size_t next = p + 0x14 + (size_t)extra_count * 2;
        if (next > lm->record_count_offset) return 0;

        if (i == wanted) {
            out->method_idx       = read_u32_le(r + 0x00);
            out->flags            = read_u32_le(r + 0x04);
            out->code_off         = read_u32_le(r + 0x08);
            out->group            = read_u32_le(r + 0x0C);
            out->extra_u16_count  = extra_count;
            out->extra            = (const uint16_t *)(r + 0x14);
            return 1;
        }
        p = next;
    }
    return 0;
}

VmpMethodRecordRuntime *runtime_record_from_disk(
    const DexHeaderView *dex, const LmMethodRecordDiskView *disk) {
    if (!dex || !disk || disk->method_idx >= dex->method_ids_size) return NULL;

    VmpMethodRecordRuntime *r =
        (VmpMethodRecordRuntime *)calloc(1, sizeof(*r));
    if (!r) return NULL;

    r->method_idx          = disk->method_idx;
    r->flags               = disk->flags;
    r->code_off            = disk->code_off;
    r->group_or_thunk_slot = disk->group; /* 此时仍是 group。 */
    r->extra_u16_count     = disk->extra_u16_count;

    /* sub_BAC64 从 method_ids[method_idx].class_idx 写入 +0x28。 */
    DexMethodIdView m = dex_get_method_id(dex, disk->method_idx);
    r->declaring_class_idx = m.class_idx;
    return r;
}

