<?php
declare(strict_types=1);

/*
 * 纯静态 DEX 还原器。输入仅为壳 classes.dex；不会加载 APK/SO，也不连接设备。
 * 算法常量来自真实 SO 的 IDA 反汇编：
 *   sub_5EAEC -> makekey(rawConfig, size, config+0x0A, config+0x1C, 0)
 *   sub_C00AC -> RC4 KSA
 *   sub_C019C/0xC01C4 -> i+=2, j+=S[i]+1 的 PRGA
 *   sub_44480 -> LZMA、0x70 字节头 XOR、string_data 区二次 RC4
 */

const CONFIG_SEED = 222;
const PRGA_I0 = 3;
const PRGA_J0 = 5;
const MAX_OUTPUT = 134217728;

function fail(string $message): void { throw new RuntimeException($message); }
function need(string $data, int $offset, int $length, string $name): void {
    if ($offset < 0 || $length < 0 || $offset > strlen($data) - $length) fail($name . ' 越界');
}
function u8(string $data, int $offset): int { need($data, $offset, 1, 'u8'); return ord($data[$offset]); }
function u16le(string $data, int $offset): int { need($data, $offset, 2, 'u16'); return unpack('v', substr($data, $offset, 2))[1]; }
function u32le(string $data, int $offset): int { need($data, $offset, 4, 'u32'); return unpack('V', substr($data, $offset, 4))[1]; }
function p32le(int $value): string { return pack('V', $value); }
function align4(int $value): int { return ($value + 3) & ~3; }

/** IDA 恢复的 makekey(char*, size_t, char*, int&, int) 完整整数逻辑。 */
function makeKey(string $input, int &$seed, int $flag): string {
    $length = strlen($input);
    $output = str_repeat("\0", 16);
    $rolling = 2;
    for ($i = 0; $i < $length; $i++) {
        $byte = ord($input[$i]);
        $rolling = (($rolling * 31) + $byte) & 0xFF;
        $output[$i % 16] = chr($byte);
    }
    $accumulator = 2 * $length;
    for ($i = 0; $i < $length; $i++, $accumulator++) {
        $byte = ord($input[$i]);
        $mixByte = (($byte ^ $i) ^ (($accumulator * 5) & 0xFF)) & 0xFF;
        $index = $i % 16;
        $old = ord($output[$index]);
        $low = (($old & 0x0F) ^ $rolling);
        $high = ((($old >> 4) & 0x0F) ^ $rolling);
        $output[$index] = chr((($rolling ^ $seed) ^ ($low | $high)) & 0xFF);
        $seed = ($seed ^ ($mixByte ^ ($accumulator + $rolling + $length + $flag))) & 0xFFFFFFFF;
    }
    return $output;
}

function rc4State(string $key): array {
    if (strlen($key) !== 16) fail('DEX RC4 密钥必须为 16 字节');
    $s = range(0, 255);
    $j = 0;
    for ($i = 0; $i < 256; $i++) {
        $j = ($j + $s[$i] + ord($key[$i % 16])) & 0xFF;
        $tmp = $s[$i]; $s[$i] = $s[$j]; $s[$j] = $tmp;
    }
    return ['s' => $s, 'i' => PRGA_I0, 'j' => PRGA_J0];
}

function rc4Crypt(string $input, array &$state): string {
    $out = $input;
    $s = $state['s']; $i = $state['i']; $j = $state['j'];
    $length = strlen($input);
    for ($n = 0; $n < $length; $n++) {
        $i = ($i + 2) & 0xFF;
        $j = ($j + $s[$i] + 1) & 0xFF;
        $tmp = $s[$i]; $s[$i] = $s[$j]; $s[$j] = $tmp;
        $out[$n] = chr(ord($input[$n]) ^ $s[($s[$i] + $s[$j]) & 0xFF]);
    }
    $state = ['s' => $s, 'i' => $i, 'j' => $j];
    return $out;
}

/** 定位 qh 尾容器，并返回原始配置及两个带长度的密文记录。 */
function parseContainer(string $dex): array {
    need($dex, 0, 0x70, 'DEX header');
    if (substr($dex, 0, 4) !== "dex\n") fail('输入不是 DEX');
    $mapOff = u32le($dex, 0x34);
    $mapCount = u32le($dex, $mapOff);
    $logicalEnd = align4($mapOff + 4 + $mapCount * 12);
    need($dex, $logicalEnd, 12, 'qh header');
    if (substr($dex, $logicalEnd, 2) !== 'qh') fail('未找到 qh 尾容器');
    $outerLength = u32le($dex, $logicalEnd + 4);
    if ($outerLength !== strlen($dex) - $logicalEnd - 9) fail('qh 外层长度不匹配');

    $metadataStart = $logicalEnd + 12;
    $decoded = substr($dex, $metadataStart);
    for ($i = 0, $n = strlen($decoded); $i < $n; $i++) $decoded[$i] = chr(ord($decoded[$i]) ^ 0xC6);
    $markers = [];
    for ($i = 0, $limit = strlen($decoded) - 12; $i <= $limit; $i++) {
        if (substr($decoded, $i, 4) === "\x10\x2B\x00\x00") $markers[] = $i;
    }
    if (!$markers) fail('配置记录为空');
    $binaryRelative = -1;
    foreach ($markers as $p) {
        $keyLength = u32le($decoded, $p + 4);
        $encodedLength = u32le($decoded, $p + 8);
        if ($encodedLength >= 0x60 && $encodedLength <= 0x6F) $valueLength = $encodedLength ^ 0x40;
        elseif ($encodedLength >= 0x70 && $encodedLength <= 0x7F) $valueLength = $encodedLength ^ 0x60;
        else $valueLength = $encodedLength;
        $binaryRelative = $p + 12 + $keyLength + $valueLength;
        if ($binaryRelative > strlen($decoded)) fail('配置记录越界');
    }
    $rawConfig = substr($dex, $metadataStart, $binaryRelative);
    $cursor = $metadataStart + $binaryRelative;
    $blockCount = u32le($dex, $cursor); $cursor += 4;
    if ($blockCount < 1 || $blockCount > 32) fail('异常 DEX 块数量');
    $records = [];
    for ($id = 0; $id < $blockCount; $id++) {
        $recordLength = u32le($dex, $cursor); $cursor += 4;
        $encryptedLength = u32le($dex, $cursor); $cursor += 4;
        if ($recordLength < 4 || $encryptedLength > $recordLength - 4) fail('DEX 记录长度无效');
        $payloadLength = $recordLength - 4;
        need($dex, $cursor, $payloadLength, 'DEX record payload');
        $records[] = [
            'encrypted' => substr($dex, $cursor, $encryptedLength),
            'tail' => substr($dex, $cursor + $encryptedLength, $payloadLength - $encryptedLength),
            'recordLength' => $recordLength,
            'encryptedLength' => $encryptedLength,
        ];
        $cursor += $payloadLength;
    }
    return ['rawConfig' => $rawConfig, 'records' => $records, 'logicalEnd' => $logicalEnd];
}

function decodeRawLzma(string $envelope, string $tempDir, int $id): string {
    need($envelope, 0, 13, 'LZMA envelope');
    $props = u8($envelope, 0);
    $dictionary = u32le($envelope, 1);
    $outputLength = u32le($envelope, 5);
    $packedLength = u32le($envelope, 9);
    if ($outputLength < 0x70 || $outputLength > MAX_OUTPUT) fail('LZMA 输出长度异常');
    if ($packedLength !== strlen($envelope) - 13) fail('LZMA 压缩长度不闭合');
    $inputPath = $tempDir . DIRECTORY_SEPARATOR . 'dex_lzma_' . getmypid() . '_' . $id . '.bin';
    $outputPath = $tempDir . DIRECTORY_SEPARATOR . 'dex_plain_' . getmypid() . '_' . $id . '.bin';
    if (file_put_contents($inputPath, substr($envelope, 13)) !== $packedLength) fail('无法写入 LZMA 临时输入');
    $root = dirname(__DIR__);
    $helper = $root . DIRECTORY_SEPARATOR . 'jar' . DIRECTORY_SEPARATOR . 'raw-lzma-decoder.jar';
    $xz = $root . DIRECTORY_SEPARATOR . 'jar' . DIRECTORY_SEPARATOR . 'xz-1.10.jar';
    $classpath = $helper . PATH_SEPARATOR . $xz;
    $command = 'java -cp ' . escapeshellarg($classpath) . ' RawLzmaDecoder '
        . escapeshellarg($inputPath) . ' ' . escapeshellarg($outputPath) . ' '
        . $outputLength . ' ' . $props . ' ' . $dictionary;
    exec($command, $lines, $status);
    @unlink($inputPath);
    if ($status !== 0 || !is_file($outputPath)) { @unlink($outputPath); fail('raw LZMA 解压失败'); }
    $plain = file_get_contents($outputPath); @unlink($outputPath);
    if ($plain === false || strlen($plain) !== $outputLength) fail('LZMA 输出长度不匹配');
    return $plain;
}

/**
 * sub_446E8 的 fastLevel!=2 分支判据。
 * 这里检查的每个字段都来自真实 SO 使用的 13 字节 LZMA 包装头，
 * 用于在不硬编码某个样本配置值的前提下选择压缩分支。
 */
function isRawLzmaEnvelope(string $data): bool {
    if (strlen($data) < 13) return false;
    $property = u8($data, 0);
    if ($property >= 9 * 5 * 5) return false; // lc/lp/pb 的合法编码范围
    $outputLength = u32le($data, 5);
    $packedLength = u32le($data, 9);
    return $outputLength >= 0x70
        && $outputLength <= MAX_OUTPUT
        && $packedLength === strlen($data) - 13;
}

function xorHeader(string $dex, int $mask): string {
    need($dex, 0, 0x70, '加密 DEX header');
    for ($i = 0; $i < 0x70; $i++) $dex[$i] = chr(ord($dex[$i]) ^ ($mask & 0xFF));
    return $dex;
}

function decryptStringSpan(string $dex, string $key): string {
    $count = u32le($dex, 0x38);
    $table = u32le($dex, 0x3C);
    if ($count < 2) return $dex;
    need($dex, $table, $count * 4, 'string_ids');
    $first = u32le($dex, $table);
    $last = u32le($dex, $table + 4 * ($count - 1));
    if ($last < $first) fail('string_data 偏移逆序');
    need($dex, $first, $last - $first, 'string_data 加密区');
    $state = rc4State($key); // IDA: sub_BFD98 再创建一个新的 rc4 对象
    $plain = rc4Crypt(substr($dex, $first, $last - $first), $state);
    return substr($dex, 0, $first) . $plain . substr($dex, $last);
}

/** 壳在内存中不重算这两个字段；输出文件需按 DEX 规范修复，便于静态工具验证。 */
function repairDexHeader(string $dex): string {
    need($dex, 0, 0x70, 'DEX');
    $signature = sha1(substr($dex, 32), true);
    $dex = substr_replace($dex, $signature, 12, 20);
    $adlerHex = hash('adler32', substr($dex, 12));
    return substr_replace($dex, strrev(hex2bin($adlerHex)), 8, 4);
}

function validateDex(string $dex): array {
    need($dex, 0, 0x70, 'DEX');
    if (substr($dex, 0, 4) !== "dex\n" || $dex[7] !== "\0") fail('DEX magic 无效');
    if (u32le($dex, 0x20) !== strlen($dex) || u32le($dex, 0x24) !== 0x70 || u32le($dex, 0x28) !== 0x12345678) fail('DEX header 字段无效');
    $signature = sha1(substr($dex, 32), true);
    if (!hash_equals(substr($dex, 12, 20), $signature)) fail('DEX SHA-1 signature 不匹配');
    // 以十六进制比较，兼容用户提供的 32 位 PHP 7.1（避免无符号 32 位数转成 float）。
    $adlerHex = strtolower(hash('adler32', substr($dex, 12)));
    $storedAdlerHex = strtolower(bin2hex(strrev(substr($dex, 8, 4))));
    if ($storedAdlerHex !== $adlerHex) fail('DEX Adler32 不匹配');
    return ['sha256' => strtoupper(hash('sha256', $dex)), 'sha1' => strtoupper(bin2hex($signature)), 'adler32' => strtoupper($adlerHex)];
}

function main(array $argv): void {
    $input = $argv[1] ?? (__DIR__ . DIRECTORY_SEPARATOR . 'classes.dex');
    $data = @file_get_contents($input);
    if ($data === false) fail('无法读取输入：' . $input);
    $container = parseContainer($data);
    $seed = CONFIG_SEED;
    $key = makeKey($container['rawConfig'], $seed, 0);
    $mask = $seed & 0xFF;
    $tempDir = dirname(__DIR__) . DIRECTORY_SEPARATOR . 'temp';
    if (!is_dir($tempDir)) fail('temp 目录不存在');
    printf("qh logical end : 0x%X\n", $container['logicalEnd']);
    printf("raw config     : 0x%X bytes\n", strlen($container['rawConfig']));
    printf("derived key    : %s\n", bin2hex($key));
    printf("header mask    : 0x%02X (makekey seed=0x%08X)\n", $mask, $seed);
    foreach ($container['records'] as $index => $record) {
        $state = rc4State($key);
        $envelope = rc4Crypt($record['encrypted'], $state);
        if (isRawLzmaEnvelope($envelope)) {
            // IDA 0x447xx--0x4488C: fastLevel != 2。
            // 解密前缀、LZMA 解压、拼接尾部并恢复头；该路径直接跳到 LABEL_39，
            // 不会执行 0x448A8 的 string_data 二次 RC4。
            $plain = decodeRawLzma($envelope, $tempDir, $index + 1) . $record['tail'];
            $plain = xorHeader($plain, $mask);
            $mode = 'RC4+LZMA';
        } else {
            // IDA 0x44858--0x44A18: fastLevel == 2。
            // 该路径不解压，复制记录正文、恢复头，再对 string_data 区间执行新 RC4 实例。
            $plain = xorHeader($record['encrypted'] . $record['tail'], $mask);
            $plain = decryptStringSpan($plain, $key);
            $mode = 'raw+string-RC4';
        }
        $memoryHash = strtoupper(hash('sha256', $plain));
        $plain = repairDexHeader($plain);
        $check = validateDex($plain);
        $output = __DIR__ . DIRECTORY_SEPARATOR . 'classes' . ($index + 1) . '解密.dex';
        if (file_put_contents($output, $plain) !== strlen($plain)) fail('无法完整写出：' . $output);
        printf("classes%d: mode=%s size=0x%X memory-SHA256=%s file-SHA256=%s Adler32=%s -> %s\n", $index + 1, $mode, strlen($plain), $memoryHash, $check['sha256'], $check['adler32'], $output);
    }
}

try { main($argv); }
catch (Throwable $error) { fwrite(STDERR, '[失败] ' . $error->getMessage() . PHP_EOL); exit(1); }
