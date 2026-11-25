#include "../include/vmp_model.h"

#include <stdlib.h>
#include <string.h>

static size_t align4(size_t value) {
    return (value + 3u) & ~(size_t)3u;
}

size_t locate_shell_raw_config(const uint8_t *shell, size_t size,
                               const uint8_t **raw_begin) {
    if (!shell || size < 0x70 || !raw_begin) return 0;

    uint32_t map_off = read_u32_le(shell + 0x34);
    if ((uint64_t)map_off + 4 > size) return 0;
    uint32_t map_count = read_u32_le(shell + map_off);

    size_t logical_end = align4((size_t)map_off + 4 + (size_t)map_count * 12);
    size_t meta_off = logical_end + 12;
    if (meta_off >= size) return 0;

    size_t decoded_len = size - meta_off;
    uint8_t *decoded = (uint8_t *)malloc(decoded_len);
    if (!decoded) return 0;
    for (size_t i = 0; i < decoded_len; ++i)
        decoded[i] = shell[meta_off + i] ^ 0xC6;

    /*
     * 与 PHP 验证脚本相同：扫描 tag=0x00002B10 的配置记录，
     * 取最后一个结构完整的记录末尾作为 rawConfig 长度。
     */
    size_t last_end = 0;
    for (size_t p = 0; p + 12 <= decoded_len; ++p) {
        if (read_u32_le(decoded + p) != 0x00002B10) continue;

        uint32_t key_len = read_u32_le(decoded + p + 4);
        uint32_t encoded_value_len = read_u32_le(decoded + p + 8);
        uint32_t value_len;

        if (encoded_value_len >= 0x60 && encoded_value_len <= 0x6F)
            value_len = encoded_value_len ^ 0x40;
        else if (encoded_value_len >= 0x70 && encoded_value_len <= 0x7F)
            value_len = encoded_value_len ^ 0x60;
        else
            value_len = encoded_value_len;

        size_t end = p + 12 + key_len + value_len;
        if (end <= decoded_len) last_end = end;
    }

    free(decoded);
    if (last_end == 0) return 0;

    /* 注意：makeKey 接收原始 shell 字节，不是 XOR 0xC6 后的副本。 */
    *raw_begin = shell + meta_off;
    return last_end;
}

void derive_table_key(const uint8_t *input, size_t len,
                      uint32_t *seed_in_out, uint8_t out[16]) {
    uint8_t rolling = 2;
    memset(out, 0, 16);

    for (size_t i = 0; i < len; ++i) {
        uint8_t b = input[i];
        rolling = (uint8_t)(rolling * 31u + b);
        out[i % 16] = b;
    }

    uint32_t seed = *seed_in_out;       /* 调用者传入 222。 */
    uint64_t acc = 2u * len;
    for (size_t i = 0; i < len; ++i, ++acc) {
        uint8_t b = input[i];
        uint8_t mix = (uint8_t)((b ^ (uint8_t)i) ^ (uint8_t)(acc * 5u));
        size_t idx = i % 16;
        uint8_t old = out[idx];
        uint8_t low  = (uint8_t)((old & 0x0F) ^ rolling);
        uint8_t high = (uint8_t)(((old >> 4) & 0x0F) ^ rolling);
        out[idx] = (uint8_t)(rolling ^ seed ^ (low | high));
        seed ^= (uint32_t)mix ^ (uint32_t)(acc + rolling + len);
    }
    *seed_in_out = seed;
}

void decrypt_modified_rc4(const uint8_t *input, size_t len,
                          const uint8_t key[16], uint8_t *output) {
    uint8_t s[256];
    for (unsigned i = 0; i < 256; ++i) s[i] = (uint8_t)i;

    /* KSA 与 RC4 相同。 */
    uint8_t j = 0;
    for (unsigned i = 0; i < 256; ++i) {
        j = (uint8_t)(j + s[i] + key[i % 16]);
        uint8_t t = s[i]; s[i] = s[j]; s[j] = t;
    }

    /* PRGA 是真实 SO 的修改版：初始 3/5，i 每次 +2，j 额外 +1。 */
    uint8_t i = 3;
    j = 5;
    for (size_t n = 0; n < len; ++n) {
        i = (uint8_t)(i + 2);
        j = (uint8_t)(j + s[i] + 1);
        uint8_t t = s[i]; s[i] = s[j]; s[j] = t;
        output[n] = input[n] ^ s[(uint8_t)(s[i] + s[j])];
    }
}

static uint16_t compose_decoded(uint8_t hi, uint8_t lo, uint8_t key,
                                uint8_t mask, uint8_t c0, uint8_t c1) {
    /* unsigned 减法低 8 位，等价于 AArch64 指令最终取 byte 的行为。 */
    uint8_t hd = (uint8_t)(hi - key);
    uint8_t ld = (uint8_t)(lo - key);
    uint8_t h = (uint8_t)(hd ^ ((hd & mask) == 0 ? c0 : c1));
    uint8_t l = (uint8_t)(ld ^ ((ld & mask) == 0 ? c0 : c1));
    return (uint16_t)(((uint16_t)(h ^ key) << 8) | (uint8_t)(l ^ key));
}

uint16_t decode_opcode_unit(uint16_t raw, uint8_t key, int fvp_is_one) {
    uint8_t lo = (uint8_t)raw;
    uint8_t hi = (uint8_t)(raw >> 8);
    if (fvp_is_one)
        return compose_decoded(hi, lo, key, 0x10, 0xE2, 0xE7);

    /* fvp!=1 分支也保留，虽然当前 onCreate 不走它。 */
    uint8_t ha = (uint8_t)(hi + 0xF0);
    uint8_t la = (uint8_t)(lo + 0xF0);
    uint8_t h = (uint8_t)(ha ^ ((ha & 1) == 0 ? 0x2E : 0x7E));
    uint8_t l = (uint8_t)(la ^ ((la & 1) == 0 ? 0x2E : 0x7E));
    return (uint16_t)(((uint16_t)(h ^ key) << 8) | (uint8_t)(l ^ key));
}

uint16_t decode_operand_unit(uint16_t raw, uint8_t key, int fvp_is_one) {
    uint8_t lo = (uint8_t)raw;
    uint8_t hi = (uint8_t)(raw >> 8);
    if (fvp_is_one)
        return compose_decoded(hi, lo, key, 0x20, 0xD2, 0xD7);

    uint8_t ha = (uint8_t)(hi + 0xEE);
    uint8_t la = (uint8_t)(lo + 0xEE);
    uint8_t h = (uint8_t)(ha ^ ((ha & 4) == 0 ? 0x2D : 0x7D));
    uint8_t l = (uint8_t)(la ^ ((la & 2) == 0 ? 0x2D : 0x7D));
    return (uint16_t)(((uint16_t)(h ^ key) << 8) | (uint8_t)(l ^ key));
}

uint16_t decode_reference_unit(uint16_t raw, uint8_t key) {
    return compose_decoded((uint8_t)(raw >> 8), (uint8_t)raw,
                           key, 0x40, 0xB2, 0xB7);
}

uint8_t map_vm_opcode(const DecodeContext *ctx, const VmpConfig *config,
                      uint16_t decoded_unit) {
    uint8_t low = (uint8_t)decoded_unit;
    if (!ctx || !ctx->dex || !config) return low;

    if (config->mode == 3) {
        uint32_t row = config->selector % ctx->dex->opcode_map_rows;
        return ctx->dex->opcode_map[row * 256u + low];
    }
    if (config->mode == 2)
        return ctx->dex->opcode_map[low];
    return low;
}

