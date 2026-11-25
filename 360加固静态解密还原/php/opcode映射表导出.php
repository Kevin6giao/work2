<?php
// PHP 7.1 compatible.
// 纯静态导出真实 DEX 尾部 lm 数据中的 VMP opcode 映射表。
// 最终 key、lm 偏移、表长度和行数都从输入文件解析，不硬编码样本值。

if ($argc < 4) {
    fwrite(STDERR, "用法: php opcode映射表导出.php <壳classes.dex> <真实dex> <输出目录> [selector]\n");
    exit(2);
}

$shellPath = $argv[1];
$realDexPath = $argv[2];
$outputDir = $argv[3];
$selector = isset($argv[4]) ? intval($argv[4], 0) : 0;

function failNow($message) {
    fwrite(STDERR, "错误: " . $message . "\n");
    exit(1);
}

function readFileStrict($path) {
    $data = @file_get_contents($path);
    if ($data === false) failNow("无法读取 " . $path);
    return $data;
}

function checkedSlice($data, $offset, $length, $name) {
    $size = strlen($data);
    if ($offset < 0 || $length < 0 || $offset > $size || $length > $size - $offset) {
        failNow(sprintf("%s 越界: off=0x%X len=0x%X file=0x%X", $name, $offset, $length, $size));
    }
    return substr($data, $offset, $length);
}

function u32le($data, $offset, $name) {
    return unpack('V', checkedSlice($data, $offset, 4, $name))[1];
}

function align4($value) {
    return ($value + 3) & ~3;
}

// 与真实 SO 的 makekey 数据流一致；$seed 会被原地更新。
function makeKey($input, &$seed) {
    $output = str_repeat("\0", 16);
    $rolling = 2;
    $length = strlen($input);

    for ($i = 0; $i < $length; $i++) {
        $byte = ord($input[$i]);
        $rolling = (($rolling * 31) + $byte) & 0xFF;
        $output[$i % 16] = chr($byte);
    }

    $accumulator = 2 * $length;
    for ($i = 0; $i < $length; $i++, $accumulator++) {
        $byte = ord($input[$i]);
        $mix = (($byte ^ $i) ^ (($accumulator * 5) & 0xFF)) & 0xFF;
        $index = $i % 16;
        $old = ord($output[$index]);
        $low = (($old & 0x0F) ^ $rolling);
        $high = ((($old >> 4) & 0x0F) ^ $rolling);
        $output[$index] = chr((($rolling ^ $seed) ^ ($low | $high)) & 0xFF);
        $seed = ($seed ^ ($mix ^ ($accumulator + $rolling + $length))) & 0xFFFFFFFF;
    }
    return $output;
}

function deriveGlobalKey($shellDex, &$rawConfigLength, &$rawConfigHash) {
    if (substr($shellDex, 0, 4) !== "dex\n") failNow('壳输入不是 DEX');

    $mapOffset = u32le($shellDex, 0x34, 'map_off');
    $mapCount = u32le($shellDex, $mapOffset, 'map_count');
    $logicalEnd = align4($mapOffset + 4 + 12 * $mapCount);
    $metadataOffset = $logicalEnd + 12;
    $encoded = checkedSlice($shellDex, $metadataOffset, strlen($shellDex) - $metadataOffset, '壳 DEX 配置尾部');
    $decoded = $encoded;

    for ($i = 0; $i < strlen($decoded); $i++) {
        $decoded[$i] = chr(ord($decoded[$i]) ^ 0xC6);
    }

    $lastEnd = -1;
    for ($p = 0; $p + 12 <= strlen($decoded); $p++) {
        if (substr($decoded, $p, 4) !== "\x10\x2B\x00\x00") continue;
        $keyLength = u32le($decoded, $p + 4, 'config.key_length');
        $encodedLength = u32le($decoded, $p + 8, 'config.value_length');
        if ($encodedLength >= 0x60 && $encodedLength <= 0x6F) {
            $valueLength = $encodedLength ^ 0x40;
        } elseif ($encodedLength >= 0x70 && $encodedLength <= 0x7F) {
            $valueLength = $encodedLength ^ 0x60;
        } else {
            $valueLength = $encodedLength;
        }
        $candidateEnd = $p + 12 + $keyLength + $valueLength;
        if ($candidateEnd <= strlen($decoded)) $lastEnd = $candidateEnd;
    }

    if ($lastEnd < 0) failNow('未能从壳 DEX 静态确定 rawConfig 边界');
    $rawConfig = checkedSlice($shellDex, $metadataOffset, $lastEnd, '原始 rawConfig');
    $rawConfigLength = strlen($rawConfig);
    $rawConfigHash = hash('sha256', $rawConfig);
    $seed = 222;
    return makeKey($rawConfig, $seed);
}

// 真实 SO 使用的修改版 RC4：标准 KSA，非标准 PRGA。
function decryptMapTable($ciphertext, $key) {
    $state = range(0, 255);
    $j = 0;
    for ($i = 0; $i < 256; $i++) {
        $j = ($j + $state[$i] + ord($key[$i % strlen($key)])) & 0xFF;
        $tmp = $state[$i]; $state[$i] = $state[$j]; $state[$j] = $tmp;
    }

    $i = 3;
    $j = 5;
    $plaintext = $ciphertext;
    for ($n = 0; $n < strlen($plaintext); $n++) {
        $i = ($i + 2) & 0xFF;
        $j = ($j + $state[$i] + 1) & 0xFF;
        $tmp = $state[$i]; $state[$i] = $state[$j]; $state[$j] = $tmp;
        $stream = $state[($state[$i] + $state[$j]) & 0xFF];
        $plaintext[$n] = chr(ord($plaintext[$n]) ^ $stream);
    }
    return $plaintext;
}

function permutationStatus($row) {
    if (strlen($row) !== 256) return array(false, array(), array());
    $counts = array_fill(0, 256, 0);
    for ($i = 0; $i < 256; $i++) $counts[ord($row[$i])]++;
    $missing = array(); $duplicates = array();
    for ($i = 0; $i < 256; $i++) {
        if ($counts[$i] === 0) $missing[] = $i;
        if ($counts[$i] > 1) $duplicates[$i] = $counts[$i];
    }
    return array(count($missing) === 0 && count($duplicates) === 0, $missing, $duplicates);
}

function hexMatrixMarkdown($row, $title, $directionText) {
    $out = "## " . $title . "\n\n" . $directionText . "\n\n";
    $out .= "| 输入高位 \\ 低位 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |\n";
    $out .= "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n";
    for ($high = 0; $high < 16; $high++) {
        $out .= sprintf("| **%Xx** |", $high);
        for ($low = 0; $low < 16; $low++) {
            $out .= sprintf(" `%02X` |", ord($row[$high * 16 + $low]));
        }
        $out .= "\n";
    }
    return $out . "\n";
}

$shellDex = readFileStrict($shellPath);
$realDex = readFileStrict($realDexPath);
if (substr($realDex, 0, 4) !== "dex\n") failNow('真实 DEX 输入无效');

$rawConfigLength = 0;
$rawConfigHash = '';
$globalKey = deriveGlobalKey($shellDex, $rawConfigLength, $rawConfigHash);

$dataSize = u32le($realDex, 0x68, 'data_size');
$dataOffset = u32le($realDex, 0x6C, 'data_off');
$lmOffset = $dataOffset + $dataSize;
$lmMagic = checkedSlice($realDex, $lmOffset, 4, 'lm.magic');
if (substr($lmMagic, 0, 2) !== 'lm') failNow('DEX 逻辑数据尾部没有 lm 容器');

$payloadLength = u32le($realDex, $lmOffset + 4, 'lm.payload_length');
$payload = checkedSlice($realDex, $lmOffset + 8, $payloadLength, 'lm.payload');
$outerXorKey = (ord($realDex[0x60]) + 1) & 0xFF;
for ($i = 0; $i < strlen($payload); $i++) {
    $payload[$i] = chr(ord($payload[$i]) ^ $outerXorKey);
}

if (strlen($payload) < 4) failNow('lm payload 太短');
$tableLength = u32le($payload, strlen($payload) - 4, 'lm.table_length');
if ($tableLength === 0 || ($tableLength % 256) !== 0) failNow('映射表长度不是 256 的整数倍');
$tableOffset = strlen($payload) - 4 - $tableLength;
$tableCiphertext = checkedSlice($payload, $tableOffset, $tableLength, '加密映射表');
$table = decryptMapTable($tableCiphertext, $globalKey);
$rowCount = intdiv(strlen($table), 256);
if ($rowCount <= 0) failNow('映射表没有有效行');

$selectedRowIndex = (($selector % $rowCount) + $rowCount) % $rowCount;
$selectedRow = substr($table, $selectedRowIndex * 256, 256);
list($selectedIsPermutation, $missing, $duplicates) = permutationStatus($selectedRow);

$validPermutationRows = 0;
for ($rowIndex = 0; $rowIndex < $rowCount; $rowIndex++) {
    list($ok) = permutationStatus(substr($table, $rowIndex * 256, 256));
    if ($ok) $validPermutationRows++;
}

if (!is_dir($outputDir) && !@mkdir($outputDir, 0777, true)) failNow('无法创建输出目录');
$prefix = sprintf('vmp_opcode_row_%02u', $selectedRowIndex);
$tableBinPath = $outputDir . DIRECTORY_SEPARATOR . 'vmp_opcode_table_all.bin';
$rowBinPath = $outputDir . DIRECTORY_SEPARATOR . $prefix . '.bin';
$csvPath = $outputDir . DIRECTORY_SEPARATOR . $prefix . '.csv';
$mdPath = $outputDir . DIRECTORY_SEPARATOR . $prefix . '.md';

file_put_contents($tableBinPath, $table);
file_put_contents($rowBinPath, $selectedRow);

$inverse = array_fill(0, 256, -1);
for ($input = 0; $input < 256; $input++) $inverse[ord($selectedRow[$input])] = $input;
$csv = "encoded_low_byte,vm_opcode,inverse_encoded_byte\r\n";
for ($input = 0; $input < 256; $input++) {
    $output = ord($selectedRow[$input]);
    $csv .= sprintf("0x%02X,0x%02X,0x%02X\r\n", $input, $output, $inverse[$output]);
}
file_put_contents($csvPath, $csv);

$inverseBytes = '';
for ($opcode = 0; $opcode < 256; $opcode++) $inverseBytes .= chr($inverse[$opcode] < 0 ? 0 : $inverse[$opcode]);

$md = "# VMP opcode 映射表静态导出\n\n";
$md .= "## 导出信息\n\n";
$md .= sprintf("- selector：`0x%02X`\n", $selector & 0xFF);
$md .= sprintf("- 选中行：`0x%02X %% %u = %u`\n", $selector & 0xFF, $rowCount, $selectedRowIndex);
$md .= sprintf("- 完整表长度：`0x%X`（%u 行 × 256 字节）\n", strlen($table), $rowCount);
$md .= sprintf("- 完整表 SHA-256：`%s`\n", hash('sha256', $table));
$md .= sprintf("- 第 %u 行 SHA-256：`%s`\n", $selectedRowIndex, hash('sha256', $selectedRow));
$md .= sprintf("- rawConfig：`0x%X` 字节，SHA-256 `%s`\n", $rawConfigLength, $rawConfigHash);
$md .= sprintf("- 静态派生的 16 字节表 key：`%s`\n", bin2hex($globalKey));
$md .= sprintf("- lm 外层 XOR key：`0x%02X`\n", $outerXorKey);
$md .= sprintf("- 完整置换行：`%u/%u`\n", $validPermutationRows, $rowCount);
$md .= sprintf("- 当前行是否为 `0..255` 一一置换：**%s**\n\n", $selectedIsPermutation ? '是' : '否');
$md .= "> 正向查询公式：`vmOpcode = row[decodedCodeUnit & 0xFF]`。表的输入不是原始 DEX opcode，而是方法级 code-unit 解码后的低字节。\n\n";
$md .= hexMatrixMarkdown($selectedRow, '正向表：编码低字节 → VM opcode', '行列共同组成输入字节，例如行 `Ax`、列 `5` 表示输入 `0xA5`。单元格是映射后的 VM opcode。');
if ($selectedIsPermutation) {
    $md .= hexMatrixMarkdown($inverseBytes, '逆向表：VM opcode → 编码低字节', '行列共同组成目标 VM opcode，单元格是能映射到该 opcode 的输入低字节。');
}
$md .= "## 本方法中已经由 handler 数据流确认的 VM opcode\n\n";
$md .= "| VM opcode | 已确认语义类别 |\n|---:|---|\n";
$known = array(
    0x9B => 'invoke-static', 0xDA => 'invoke-super', 0xA6 => 'sget',
    0x66 => 'invoke-virtual', 0x17 => 'move-result-object', 0x4A => 'check-cast',
    0x8E => 'iput-object', 0xD3 => 'new-instance', 0x31 => 'invoke-direct',
    0x59 => 'return-void'
);
foreach ($known as $opcode => $meaning) $md .= sprintf("| `0x%02X` | `%s` |\n", $opcode, $meaning);
$md .= "\n> 其余表项只能说明内部 opcode 编号，不能仅凭排列直接命名语义；必须继续对应真实 SO 的 handler 分发表逐项确认。\n";
file_put_contents($mdPath, $md);

printf("完整表: %s\n", $tableBinPath);
printf("选中行: %s\n", $rowBinPath);
printf("CSV: %s\n", $csvPath);
printf("报告: %s\n", $mdPath);
printf("rows=%u permutation_rows=%u selector=0x%02X selected_row=%u table_sha256=%s row_sha256=%s\n",
    $rowCount, $validPermutationRows, $selector & 0xFF, $selectedRowIndex,
    hash('sha256', $table), hash('sha256', $selectedRow));

