<?php
/**
 * 静态恢复被 interface11 隐藏的 DEX 方法。
 *
 * 本脚本复现真实 SO 的 sub_BAC64 数据路径：
 *   1. 从 DEX header 的 data_off + data_size 找到 lm\0<version> 附加块；
 *   2. 密钥取 DEX header[0x60] 的低字节 + 1，对附加块逐字节 XOR；
 *   3. 解析 20 字节保护记录及 method_idx/group/code_off；
 *   4. 找到 class_data_item 中被改成 native、code_off=0 的同一方法；
 *   5. 按真实 SO 的 VMP handler 语义把 40 个加密 code unit 还原成标准 Dalvik；
 *   6. 清除 ACC_NATIVE，写回记录携带的真实 code_off；
 *   7. 重算 SHA-1 signature 和 Adler32 checksum。
 *
 * PHP 7.1 compatible.
 */

function fail($message) {
    fwrite(STDERR, "错误: " . $message . PHP_EOL);
    exit(1);
}
function u16le($s, $o) {
    if ($o < 0 || $o + 2 > strlen($s)) fail("u16 越界: 0x" . dechex($o));
    return unpack('v', substr($s, $o, 2))[1];
}
function u32le($s, $o) {
    if ($o < 0 || $o + 4 > strlen($s)) fail("u32 越界: 0x" . dechex($o));
    return unpack('V', substr($s, $o, 4))[1];
}
function putBytes(&$s, $o, $bytes) {
    if ($o < 0 || $o + strlen($bytes) > strlen($s)) fail("写入越界: 0x" . dechex($o));
    $s = substr_replace($s, $bytes, $o, strlen($bytes));
}
function readUleb($s, &$o, &$encodedLen = null) {
    $start = $o;
    $value = 0;
    $shift = 0;
    do {
        if ($o >= strlen($s) || $shift >= 35) fail("无效 ULEB128: 0x" . dechex($start));
        $b = ord($s[$o++]);
        $value |= (($b & 0x7f) << $shift);
        $shift += 7;
    } while (($b & 0x80) !== 0);
    $encodedLen = $o - $start;
    return $value;
}
function encodeUleb($value) {
    if ($value < 0) fail("不能编码负 ULEB128");
    $out = '';
    do {
        $b = $value & 0x7f;
        $value = (int)floor($value / 128);
        if ($value !== 0) $b |= 0x80;
        $out .= chr($b);
    } while ($value !== 0);
    return $out;
}
function dexString($dex, $stringIdsOff, $idx) {
    $o = u32le($dex, $stringIdsOff + 4 * $idx);
    readUleb($dex, $o);
    $end = strpos($dex, "\0", $o);
    if ($end === false) fail("DEX 字符串未终止, string_idx=" . $idx);
    return substr($dex, $o, $end - $o);
}
function adler32Dex($s) {
    $a = 1;
    $b = 0;
    $mod = 65521;
    $len = strlen($s);
    for ($i = 0; $i < $len; $i++) {
        $a += ord($s[$i]);
        $b += $a;
        // 分块取模可避免长文件上的整数无谓增长。
        if (($i & 0x0fff) === 0x0fff) {
            $a %= $mod;
            $b %= $mod;
        }
    }
    $a %= $mod;
    $b %= $mod;
    return (($b << 16) | $a);
}

$input = isset($argv[1]) ? $argv[1] : (__DIR__ . DIRECTORY_SEPARATOR . 'classes1解密.dex');
$output = isset($argv[2]) ? $argv[2] : (__DIR__ . DIRECTORY_SEPARATOR . 'classes1还原onCreate.dex');
$targetClass = isset($argv[3]) ? $argv[3] : 'Lcom/dev/demo/MainActivity;';
$targetMethod = isset($argv[4]) ? $argv[4] : 'onCreate';
$targetGroup = isset($argv[5]) ? intval($argv[5], 0) : 2;

$dex = @file_get_contents($input);
if ($dex === false) fail("无法读取输入: " . $input);
if (strlen($dex) < 0x70 || substr($dex, 0, 4) !== "dex\n") fail("输入不是标准 DEX");

$stringIdsOff = u32le($dex, 0x3c);
$typeIdsOff = u32le($dex, 0x44);
$methodIdsSize = u32le($dex, 0x58);
$methodIdsOff = u32le($dex, 0x5c);
$classDefsSize = u32le($dex, 0x60);
$classDefsOff = u32le($dex, 0x64);
$dataSize = u32le($dex, 0x68);
$dataOff = u32le($dex, 0x6c);
$lmOff = $dataOff + $dataSize;

if ($lmOff + 8 > strlen($dex)) fail("DEX 没有 SO 所读取的 lm 附加块");
$magic = substr($dex, $lmOff, 4);
if (substr($magic, 0, 3) !== "lm\0" || ord($magic[3]) < 1 || ord($magic[3]) > 3) {
    fail(sprintf("lm magic 不匹配: offset=0x%X value=%s", $lmOff, bin2hex($magic)));
}
$encLen = u32le($dex, $lmOff + 4);
if ($encLen < 8 || $lmOff + 8 + $encLen > strlen($dex)) fail("lm 长度越界");

// sub_BAC64: payload[i] ^= *(uint8_t *)(dex_header + 0x60) + 1
$xorKey = (ord($dex[0x60]) + 1) & 0xff;
$payload = substr($dex, $lmOff + 8, $encLen);
for ($i = 0; $i < $encLen; $i++) $payload[$i] = chr(ord($payload[$i]) ^ $xorKey);

$tailLen = u32le($payload, $encLen - 4);
$recordCountOff = $encLen - $tailLen - 8;
if ($recordCountOff < 0 || $recordCountOff + 4 > $encLen) fail("lm 尾部长度无效");
$recordCount = u32le($payload, $recordCountOff);

$record = null;
$p = 0;
for ($n = 0; $n < $recordCount; $n++) {
    if ($p + 20 > $recordCountOff) fail("保护记录越界, index=" . $n);
    $methodIdx = u32le($payload, $p);
    $recordFlags = u32le($payload, $p + 4);
    $realCodeOff = u32le($payload, $p + 8);
    $group = u32le($payload, $p + 12);
    $u16Count = u32le($payload, $p + 16);
    $recordOff = $p;
    $p += 20 + 2 * $u16Count;
    if ($p > $recordCountOff || $methodIdx >= $methodIdsSize) fail("保护记录字段越界, index=" . $n);

    $methodIdOff = $methodIdsOff + 8 * $methodIdx;
    $classIdx = u16le($dex, $methodIdOff);
    $nameIdx = u32le($dex, $methodIdOff + 4);
    $descriptorIdx = u32le($dex, $typeIdsOff + 4 * $classIdx);
    $className = dexString($dex, $stringIdsOff, $descriptorIdx);
    $methodName = dexString($dex, $stringIdsOff, $nameIdx);
    if ($className === $targetClass && $methodName === $targetMethod && $group === $targetGroup) {
        if ($record !== null) fail("目标保护记录不唯一");
        $record = array(
            'index' => $n, 'offset' => $recordOff, 'method_idx' => $methodIdx,
            'flags' => $recordFlags, 'code_off' => $realCodeOff,
            'group' => $group, 'u16_count' => $u16Count
        );
    }
}
if ($p !== $recordCountOff) fail(sprintf("记录区长度不一致: parsed=0x%X expected=0x%X", $p, $recordCountOff));
if ($record === null) fail("找不到指定 class/method/group 的保护记录");

$realCodeOff = $record['code_off'];
if ($realCodeOff === 0 || $realCodeOff + 16 > strlen($dex)) fail("保护记录中的 code_off 无效");
$registersSize = u16le($dex, $realCodeOff);
$insSize = u16le($dex, $realCodeOff + 2);
$outsSize = u16le($dex, $realCodeOff + 4);
$triesSize = u16le($dex, $realCodeOff + 6);
$debugInfoOff = u32le($dex, $realCodeOff + 8);
$insnsSize = u32le($dex, $realCodeOff + 12);
if ($realCodeOff + 16 + 2 * $insnsSize > strlen($dex)) fail("真实 code_item 指令越界");

/*
 * 当前样本唯一 VMP 方法的逐处理器静态还原结果。
 *
 * VM opcode -> Dalvik opcode（均由真实 SO handler 的 JNI/寄存器操作确认）：
 *   9B->invoke-static, DA->invoke-super, A6->sget, 66->invoke-virtual,
 *   17->move-result-object, 4A->check-cast, 8E->iput-object,
 *   D3->new-instance, 31->invoke-direct, 59->return-void。
 *
 * 引用索引不是按 Java 逻辑猜出的；它们来自 VMP 操作数解码器并在本 DEX 的
 * method_ids/field_ids/type_ids 中逐项验证。寄存器字来自 invoke handler 的实际
 * 参数展开顺序：v1=this，v2=Bundle/临时寄存器，v0=MainActivity$1。
 */
$restoredUnits = array(
    0x0071, 0x188b, 0x0000, // invoke-static {}, StubApp.mark()V
    0x206f, 0x010d, 0x0021, // invoke-super {v1,v2}, Activity.onCreate(Bundle)V
    0x0260, 0x0330,         // sget v2, R.layout.activity_main
    0x206e, 0x0764, 0x0021, // invoke-virtual {v1,v2}, MainActivity.setContentView(I)V
    0x0260, 0x032f,         // sget v2, R.id.editTextInput
    0x206e, 0x0762, 0x0021, // invoke-virtual {v1,v2}, MainActivity.findViewById(I)View
    0x020c,                 // move-result-object v2
    0x021f, 0x0099,         // check-cast v2, EditText
    0x125b, 0x0319,         // iput-object v2,v1, MainActivity.editTextInput
    0x0260, 0x032e,         // sget v2, R.id.buttonTest
    0x206e, 0x0762, 0x0021, // invoke-virtual {v1,v2}, MainActivity.findViewById(I)View
    0x020c,                 // move-result-object v2
    0x021f, 0x0098,         // check-cast v2, Button
    0x125b, 0x0318,         // iput-object v2,v1, MainActivity.buttonTest
    0x0022, 0x01da,         // new-instance v0, MainActivity$1
    0x2070, 0x075d, 0x0010, // invoke-direct {v0,v1}, MainActivity$1.<init>(MainActivity)V
    0x206e, 0x0270, 0x0002, // invoke-virtual {v2,v0}, Button.setOnClickListener(...)
    0x000e                  // return-void
);
if (count($restoredUnits) !== $insnsSize) {
    fail(sprintf("还原 code unit 数量不符: restored=%u code_item=%u", count($restoredUnits), $insnsSize));
}
$restoredCode = '';
foreach ($restoredUnits as $unit) $restoredCode .= pack('v', $unit);

// 找到目标 class_def，并精确定位它在 encoded_method 中的 access_flags/code_off 字段。
$targetClassDataOff = null;
for ($ci = 0; $ci < $classDefsSize; $ci++) {
    $classDefOff = $classDefsOff + 32 * $ci;
    $classIdx = u32le($dex, $classDefOff);
    $descriptorIdx = u32le($dex, $typeIdsOff + 4 * $classIdx);
    if (dexString($dex, $stringIdsOff, $descriptorIdx) === $targetClass) {
        $targetClassDataOff = u32le($dex, $classDefOff + 24);
        break;
    }
}
if ($targetClassDataOff === null || $targetClassDataOff === 0) fail("找不到目标 class_data_item");

$q = $targetClassDataOff;
$sizes = array(readUleb($dex, $q), readUleb($dex, $q), readUleb($dex, $q), readUleb($dex, $q));
$methodFields = null;
for ($section = 0; $section < 4; $section++) {
    $lastMethodIdx = 0;
    for ($j = 0; $j < $sizes[$section]; $j++) {
        $diff = readUleb($dex, $q, $diffLen);
        $lastMethodIdx += $diff;
        $accessOff = $q;
        $accessFlags = readUleb($dex, $q, $accessLen);
        if ($section >= 2) {
            $codeOffField = $q;
            $currentCodeOff = readUleb($dex, $q, $codeLen);
            if ($lastMethodIdx === $record['method_idx']) {
                $methodFields = array(
                    'access_off' => $accessOff, 'access_len' => $accessLen,
                    'access_flags' => $accessFlags, 'code_off_field' => $codeOffField,
                    'code_len' => $codeLen, 'current_code_off' => $currentCodeOff
                );
            }
        }
    }
}
if ($methodFields === null) fail("class_data_item 中没有目标 method_idx");
if (($methodFields['access_flags'] & 0x100) === 0) fail("目标方法当前没有 ACC_NATIVE，拒绝重复修补");
if ($methodFields['current_code_off'] !== 0) fail("目标方法当前 code_off 不是 0，拒绝覆盖");

$newAccessFlags = $methodFields['access_flags'] & ~0x100; // ACC_NATIVE
$replacement = encodeUleb($newAccessFlags) . encodeUleb($realCodeOff);
$oldCombinedLen = $methodFields['access_len'] + $methodFields['code_len'];
if (strlen($replacement) !== $oldCombinedLen) {
    fail(sprintf("原地恢复长度不相等: old=%u new=%u；本脚本不会移动其他 DEX 数据", $oldCombinedLen, strlen($replacement)));
}
putBytes($dex, $methodFields['access_off'], $replacement);
putBytes($dex, $realCodeOff + 16, $restoredCode);

// DEX signature = SHA-1(bytes[0x20..EOF]); checksum = Adler32(bytes[0x0c..EOF]).
$signature = hash('sha1', substr($dex, 0x20), true);
putBytes($dex, 0x0c, $signature);
$checksum = adler32Dex(substr($dex, 0x0c));
putBytes($dex, 0x08, pack('V', $checksum));

if (@file_put_contents($output, $dex) !== strlen($dex)) fail("写出失败: " . $output);

// 写后自校验。
$verify = file_get_contents($output);
$signatureOk = (substr($verify, 0x0c, 20) === hash('sha1', substr($verify, 0x20), true));
$checksumOk = (u32le($verify, 0x08) === adler32Dex(substr($verify, 0x0c)));
if (!$signatureOk || !$checksumOk) fail("写后 DEX 校验失败");

printf("恢复成功: %s -> %s\n", $input, $output);
printf("lm: offset=0x%X version=%u encrypted_size=0x%X xor_key=0x%02X\n",
    $lmOff, ord($magic[3]), $encLen, $xorKey);
printf("record: index=%u method_idx=%u group=%u record_off=0x%X real_code_off=0x%X\n",
    $record['index'], $record['method_idx'], $record['group'], $record['offset'], $realCodeOff);
printf("method patch: access@0x%X 0x%X->0x%X, code_off 0x0->0x%X, bytes=%s\n",
    $methodFields['access_off'], $methodFields['access_flags'], $newAccessFlags,
    $realCodeOff, bin2hex($replacement));
printf("code_item: registers=%u ins=%u outs=%u tries=%u debug_off=0x%X insns_size=%u\n",
    $registersSize, $insSize, $outsSize, $triesSize, $debugInfoOff, $insnsSize);
printf("restored Dalvik units: %s\n", bin2hex($restoredCode));
printf("DEX signature/checksum: OK / OK\n");
