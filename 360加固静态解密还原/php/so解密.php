<?php
declare(strict_types=1);

/*
 * libjiagu_a64.so 静态解密器（仅解析文件，不加载或执行目标 SO）
 *
 * 数据链：
 *   外层 ELF64 程序头 -> 可执行 PT_LOAD -> AArch64 常量构造指令
 *   -> 密文 VA/长度、配置 VA/长度 -> 配置位表派生密钥
 *   -> RC4 KSA -> 枚举壳 PRGA 的入口 i/j -> zlib 容器
 *   -> 解码容器块 -> 将第一个块还原为真实 ELF 的程序头表。
 *
 * 脚本没有固化本样本的密钥、文件偏移、VA、密文长度、配置长度、
 * PRGA 初始 i/j、容器 XOR 掩码、块数量、真实 ELF 大小或程序头数量。
 */

const PT_LOAD = 1;
const PF_X = 1;
const MAX_PLAIN_SIZE = 134217728; // 格式安全上限，不是样本参数（128 MiB）

// 使用 void 而非 PHP 8.1 的 never，使脚本可直接运行于用户现有的 PHP 7.1。
function fail(string $message): void
{
    throw new RuntimeException($message);
}

function need(string $data, int $offset, int $length, string $what): void
{
    if ($offset < 0 || $length < 0 || $offset > strlen($data) - $length) {
        fail($what . ' 越界');
    }
}

function u8(string $data, int $offset): int
{
    need($data, $offset, 1, 'u8');
    return ord($data[$offset]);
}

function u16le(string $data, int $offset): int
{
    need($data, $offset, 2, 'u16');
    return unpack('vvalue', substr($data, $offset, 2))['value'];
}

function s16le(string $data, int $offset): int
{
    $value = u16le($data, $offset);
    return $value >= 0x8000 ? $value - 0x10000 : $value;
}

function u32le(string $data, int $offset): int
{
    need($data, $offset, 4, 'u32');
    return unpack('Vvalue', substr($data, $offset, 4))['value'];
}

function u64le(string $data, int $offset): int
{
    need($data, $offset, 8, 'u64');
    $parts = unpack('Vlow/Vhigh', substr($data, $offset, 8));
    if ((PHP_INT_SIZE < 8 && $parts['high'] !== 0) || $parts['high'] > 0x7FFFFFFF) {
        fail('本工具不支持超过 PHP 有符号 64 位范围的 ELF 地址');
    }
    return $parts['low'] + ($parts['high'] << 32);
}

function hexValue(int $value): string
{
    return '0x' . strtoupper(dechex($value));
}

/** 读取 ELF64 little-endian 的 PT_LOAD 映射；所有后续 VA 都由它换算。 */
function parseLoadSegments(string $so): array
{
    need($so, 0, 64, 'ELF64 文件头');
    if (substr($so, 0, 4) !== "\x7FELF" || u8($so, 4) !== 2 || u8($so, 5) !== 1) {
        fail('输入不是 little-endian ELF64');
    }
    if (u16le($so, 18) !== 0xB7) {
        fail('输入 ELF 不是 AArch64 (EM_AARCH64)');
    }

    $phoff = u64le($so, 32);
    $phentsize = u16le($so, 54);
    $phnum = u16le($so, 56);
    if ($phentsize < 56 || $phnum < 1 || $phnum > 4096) {
        fail('ELF 程序头布局异常');
    }
    need($so, $phoff, $phentsize * $phnum, 'ELF 程序头表');

    $segments = [];
    for ($n = 0; $n < $phnum; $n++) {
        $p = $phoff + $n * $phentsize;
        if (u32le($so, $p) !== PT_LOAD) {
            continue;
        }
        $segment = [
            'flags' => u32le($so, $p + 4),
            'offset' => u64le($so, $p + 8),
            'vaddr' => u64le($so, $p + 16),
            'filesz' => u64le($so, $p + 32),
            'memsz' => u64le($so, $p + 40),
        ];
        need($so, $segment['offset'], $segment['filesz'], 'PT_LOAD 文件范围');
        $segments[] = $segment;
    }
    if ($segments === []) {
        fail('ELF 没有 PT_LOAD');
    }
    return $segments;
}

function vaToOffset(array $segments, int $va, int $length = 1): int
{
    foreach ($segments as $segment) {
        $delta = $va - $segment['vaddr'];
        if ($delta >= 0 && $length >= 0 && $delta <= $segment['filesz'] - $length) {
            return $segment['offset'] + $delta;
        }
    }
    fail('VA ' . hexValue($va) . ' 不在文件支持的 PT_LOAD 范围内');
}

function offsetToVa(array $segment, int $offset): int
{
    return $segment['vaddr'] + ($offset - $segment['offset']);
}

function isAdrp(int $instruction, int $rd): bool
{
    // 大于 0x7fffffff 的掩码使用补码十进制，兼容当前 32 位 PHP 7.1。
    return (($instruction & -1627389921) === (-1879048192 | $rd)); // 9F00001F / 90000000
}

function decodeAdrp(int $instruction, int $pc): int
{
    $imm21 = ((($instruction >> 5) & 0x7FFFF) << 2) | (($instruction >> 29) & 3);
    if (($imm21 & 0x100000) !== 0) {
        $imm21 -= 0x200000;
    }
    return ($pc & ~0xFFF) + ($imm21 << 12);
}

function isAddImm64(int $instruction, int $rd, int $rn): bool
{
    return (($instruction & -16776193) === (-1862270976 | ($rn << 5) | $rd)); // FF0003FF / 91000000
}

function decodeAddImmediate(int $instruction): int
{
    $value = ($instruction >> 10) & 0xFFF;
    return (($instruction >> 22) & 1) !== 0 ? $value << 12 : $value;
}

function isMovzW(int $instruction, int $rd): bool
{
    return (($instruction & 0x7F80001F) === (0x52800000 | $rd));
}

function isMovkW(int $instruction, int $rd): bool
{
    return (($instruction & 0x7F80001F) === (0x72800000 | $rd));
}

function decodeMoveWideValue(int $instruction): int
{
    return (($instruction >> 5) & 0xFFFF) << ((($instruction >> 21) & 3) * 16);
}

function applyMovk(int $old, int $instruction): int
{
    $shift = (($instruction >> 21) & 3) * 16;
    $mask = 0xFFFF << $shift;
    return ($old & ~$mask) | ((($instruction >> 5) & 0xFFFF) << $shift);
}

/**
 * 从加载函数自身的指令恢复四个运行参数。
 *
 * 壳使用：
 *   ADRP X8,page(cipher); MOVZ W9,len.low; ADD X8,X8,lo12;
 *   MOVK W9,len.high,LSL#16
 * 构造密文指针/长度；稍后以 ADRP+ADD 构造配置指针，以 MOVZ W2
 * 传递配置长度。候选必须同时通过 PT_LOAD、相邻范围、BM 配置头和
 * 配置内自报长度验证，避免把普通常量构造误识别成解密入口。
 */
function locateEncryptedRanges(string $so, array $segments): array
{
    $matches = [];
    foreach ($segments as $segment) {
        if (($segment['flags'] & PF_X) === 0) {
            continue;
        }
        $start = $segment['offset'];
        $end = $start + $segment['filesz'];
        for ($p = $start; $p + 20 <= $end; $p += 4) {
            $a = u32le($so, $p);
            $b = u32le($so, $p + 4);
            $c = u32le($so, $p + 8);
            $d = u32le($so, $p + 12);
            if (!isAdrp($a, 8) || !isMovzW($b, 9) ||
                !isAddImm64($c, 8, 8) || !isMovkW($d, 9)) {
                continue;
            }

            $pc = offsetToVa($segment, $p);
            $cipherVa = decodeAdrp($a, $pc) + decodeAddImmediate($c);
            $cipherLen = applyMovk(decodeMoveWideValue($b), $d);
            if ($cipherLen < 6 || $cipherLen > strlen($so)) {
                continue;
            }

            for ($q = $p + 16; $q + 8 <= min($end, $p + 0x100); $q += 4) {
                $qa = u32le($so, $q);
                $qb = u32le($so, $q + 4);
                if (!isAdrp($qa, 1) || !isAddImm64($qb, 1, 1)) {
                    continue;
                }
                $configVa = decodeAdrp($qa, offsetToVa($segment, $q)) + decodeAddImmediate($qb);
                for ($r = $q + 8; $r + 4 <= min($end, $q + 0x40); $r += 4) {
                    $ri = u32le($so, $r);
                    if (!isMovzW($ri, 2)) {
                        continue;
                    }
                    $configLen = decodeMoveWideValue($ri);
                    try {
                        $cipherOff = vaToOffset($segments, $cipherVa, $cipherLen);
                        $configOff = vaToOffset($segments, $configVa, $configLen);
                    } catch (RuntimeException $ignored) {
                        continue;
                    }
                    if ($configLen < 54 || $cipherOff + $cipherLen !== $configOff ||
                        substr($so, $configOff, 2) !== 'BM' ||
                        u32le($so, $configOff + 2) !== $configLen) {
                        continue;
                    }
                    $matches[] = [
                        'loaderVa' => $pc,
                        'cipherVa' => $cipherVa,
                        'cipherOff' => $cipherOff,
                        'cipherLen' => $cipherLen,
                        'configVa' => $configVa,
                        'configOff' => $configOff,
                        'configLen' => $configLen,
                    ];
                }
            }
        }
    }
    if (count($matches) !== 1) {
        fail('解密入口候选数量应为 1，实际为 ' . count($matches));
    }
    return $matches[0];
}

/** 按壳的位表奇偶编码恢复密钥；密钥字节本身不出现在脚本中。 */
function deriveKey(string $config): string
{
    if (strlen($config) < 54 || substr($config, 0, 2) !== 'BM' ||
        u32le($config, 2) !== strlen($config)) {
        fail('配置头或自报长度无效');
    }
    $keyCount = s16le($config, 6);
    $flag = u16le($config, 8);
    $body = substr($config, 14);
    $bits = s16le($body, 14);
    if ($bits < 0 || $bits > 8) {
        $tableCount = 0;
    } else {
        $tableCount = 1 << $bits;
        $override = u32le($body, 32);
        if ($override !== 0) {
            $tableCount = $override;
        }
    }
    $source = 40 + 16 * $tableCount;
    $keyLen = $keyCount === 0 ? 0 : ($flag === 0 ? $keyCount : $keyCount - 1);
    if ($keyLen < 1 || $keyLen > 4096 || $source < 0 ||
        $source > strlen($body) - $keyLen * 8) {
        fail('配置中的密钥位表布局无效');
    }

    $key = '';
    for ($n = 0; $n < $keyLen; $n++) {
        $value = 0;
        for ($bit = 7; $bit >= 0; $bit--) {
            $x = ord($body[$source++]);
            $parity = (($x >> 0) ^ ($x >> 2) ^ ($x >> 4) ^ ($x >> 6)) & 1;
            $value |= $parity << $bit;
        }
        $key .= chr($value);
    }
    return $key;
}

/** 壳中的标准 RC4 KSA。 */
function rc4Ksa(string $key): array
{
    $keyLen = strlen($key);
    if ($keyLen === 0) {
        fail('空密钥');
    }
    $s = range(0, 255);
    $j = 0;
    for ($i = 0; $i < 256; $i++) {
        $j = ($j + $s[$i] + ord($key[$i % $keyLen])) & 0xFF;
        [$s[$i], $s[$j]] = [$s[$j], $s[$i]];
    }
    return $s;
}

/** 壳的变形 PRGA：i += 2，j += S[i] + 1，然后交换并取流字节。 */
function cryptModifiedRc4(string $input, array $initialS, int $i, int $j): string
{
    $s = $initialS;
    $output = $input;
    $length = strlen($input);
    for ($n = 0; $n < $length; $n++) {
        $i = ($i + 2) & 0xFF;
        $j = ($j + $s[$i] + 1) & 0xFF;
        [$s[$i], $s[$j]] = [$s[$j], $s[$i]];
        $output[$n] = chr(ord($input[$n]) ^ $s[($s[$i] + $s[$j]) & 0xFF]);
    }
    return $output;
}

function decryptPrefix(string $input, array $initialS, int $i, int $j, int $count): string
{
    return cryptModifiedRc4(substr($input, 0, $count), $initialS, $i, $j);
}

/**
 * 壳进入 PRGA 时的 i/j 不由 KSA 返回值表达，因此静态枚举 16 位状态。
 * 使用 [u32 解压长度][RFC1950 zlib 头] 筛选，再用完整 inflate 作证明。
 */
function decryptAndInflate(string $encrypted, string $key): array
{
    $initialS = rc4Ksa($key);
    for ($i0 = 0; $i0 < 256; $i0++) {
        for ($j0 = 0; $j0 < 256; $j0++) {
            $prefix = decryptPrefix($encrypted, $initialS, $i0, $j0, 6);
            $declared = u32le($prefix, 0);
            $cmf = u8($prefix, 4);
            $flg = u8($prefix, 5);
            if ($declared <= 0x1000 || $declared > MAX_PLAIN_SIZE ||
                $cmf !== 0x78 || ((($cmf << 8) | $flg) % 31) !== 0) {
                continue;
            }
            $envelope = cryptModifiedRc4($encrypted, $initialS, $i0, $j0);
            $plain = @gzuncompress(substr($envelope, 4));
            if ($plain !== false && strlen($plain) === $declared) {
                return [
                    'i' => $i0,
                    'j' => $j0,
                    'declared' => $declared,
                    'zlibHeader' => substr($envelope, 4, 2),
                    'container' => $plain,
                ];
            }
        }
    }
    fail('未找到能通过 zlib 完整性和长度验证的 PRGA 初始状态');
}

/**
 * 容器：1 字节 XOR 掩码，随后是若干 [u32 长度][掩码编码块]，
 * 再紧接原始 ELF。块数由下一位置的 ELF magic 判定，不写死为当前样本值。
 */
function restoreRealElf(string $container): array
{
    if (strlen($container) < 65) {
        fail('解压容器过短');
    }
    $mask = u8($container, 0);
    $cursor = 1;
    $blocks = [];
    while (substr($container, $cursor, 4) !== "\x7FELF") {
        if (count($blocks) >= 32) {
            fail('容器块数超过安全上限，未找到真实 ELF');
        }
        need($container, $cursor, 4, '容器块长度');
        $size = u32le($container, $cursor);
        $cursor += 4;
        if ($size < 1) {
            fail('容器含空块');
        }
        need($container, $cursor, $size, '容器块');
        $encoded = substr($container, $cursor, $size);
        $decoded = '';
        for ($n = 0; $n < $size; $n++) {
            $decoded .= chr(ord($encoded[$n]) ^ $mask);
        }
        $blocks[] = $decoded;
        $cursor += $size;
    }
    if ($blocks === []) {
        fail('容器缺少被抽离的程序头块');
    }

    $elf = substr($container, $cursor);
    need($elf, 0, 64, '真实 ELF 文件头');
    if (substr($elf, 0, 4) !== "\x7FELF" || u8($elf, 4) !== 2 || u8($elf, 5) !== 1) {
        fail('容器尾部不是 little-endian ELF64');
    }
    $phoff = u64le($elf, 32);
    $phentsize = u16le($elf, 54);
    $phnum = u16le($elf, 56);
    $phsize = $phentsize * $phnum;
    if ($phentsize < 56 || $phnum < 1 || strlen($blocks[0]) !== $phsize) {
        fail('抽离块与真实 ELF 自报的程序头表大小不一致');
    }
    need($elf, $phoff, $phsize, '真实 ELF 程序头写回范围');
    $elf = substr($elf, 0, $phoff) . $blocks[0] . substr($elf, $phoff + $phsize);
    return [
        'elf' => $elf,
        'blocks' => $blocks,
        'mask' => $mask,
        'rawStart' => $cursor,
        'blockSizes' => array_map('strlen', $blocks),
        'phoff' => $phoff,
        'phentsize' => $phentsize,
        'phnum' => $phnum,
    ];
}

function main(array $argv): void
{
    $input = $argv[1] ?? (__DIR__ . DIRECTORY_SEPARATOR . 'libjiagu_a64.so');
    $output = $argv[2] ?? (__DIR__ . DIRECTORY_SEPARATOR . 'libjiagu_a64_decrypted.so');
    $diagnosticDir = $argv[3] ?? null;
    $so = @file_get_contents($input);
    if ($so === false) {
        fail('无法读取输入：' . $input);
    }

    $segments = parseLoadSegments($so);
    $range = locateEncryptedRanges($so, $segments);
    $config = substr($so, $range['configOff'], $range['configLen']);
    $key = deriveKey($config);
    $encrypted = substr($so, $range['cipherOff'], $range['cipherLen']);
    $decryption = decryptAndInflate($encrypted, $key);
    $restored = restoreRealElf($decryption['container']);

    if (@file_put_contents($output, $restored['elf']) !== strlen($restored['elf'])) {
        fail('无法完整写出：' . $output);
    }
    if ($diagnosticDir !== null) {
        if (!is_dir($diagnosticDir) && !@mkdir($diagnosticDir, 0777, true)) {
            fail('无法创建诊断块目录：' . $diagnosticDir);
        }
        foreach ($restored['blocks'] as $index => $block) {
            $path = $diagnosticDir . DIRECTORY_SEPARATOR . 'elf_container_block_' . $index . '.bin';
            if (@file_put_contents($path, $block) !== strlen($block)) {
                fail('无法完整写出诊断块：' . $path);
            }
        }
    }

    printf("loader VA        : %s\n", hexValue($range['loaderVa']));
    printf("cipher VA/off/len: %s / %s / %s\n", hexValue($range['cipherVa']), hexValue($range['cipherOff']), hexValue($range['cipherLen']));
    printf("config VA/off/len: %s / %s / %s\n", hexValue($range['configVa']), hexValue($range['configOff']), hexValue($range['configLen']));
    printf("derived key      : %s (%d bytes)\n", bin2hex($key), strlen($key));
    printf("PRGA initial i/j : %s / %s\n", hexValue($decryption['i']), hexValue($decryption['j']));
    printf("zlib/container   : %s / %s bytes\n", strtoupper(bin2hex($decryption['zlibHeader'])), hexValue($decryption['declared']));
    printf("container mask   : %s\n", hexValue($restored['mask']));
    printf("decoded blocks   : %s\n", implode(', ', array_map('hexValue', $restored['blockSizes'])));
    printf("raw ELF starts   : %s\n", hexValue($restored['rawStart']));
    printf("ELF phoff/size/n : %s / %s / %d\n", hexValue($restored['phoff']), hexValue($restored['phentsize']), $restored['phnum']);
    printf("output size      : %s\n", hexValue(strlen($restored['elf'])));
    printf("output SHA-256   : %s\n", strtoupper(hash('sha256', $restored['elf'])));
    printf("output            : %s\n", realpath($output) ?: $output);
}

try {
    main($argv);
} catch (Throwable $error) {
    fwrite(STDERR, '[失败] ' . $error->getMessage() . PHP_EOL);
    exit(1);
}
