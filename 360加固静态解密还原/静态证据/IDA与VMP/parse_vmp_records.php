<?php
// Temporary static-analysis helper for the custom "lm" block appended to a DEX.
// PHP 7.1 compatible; it does not modify the input DEX.

if ($argc < 2) {
    fwrite(STDERR, "usage: php parse_vmp_records.php <dex>\n");
    exit(2);
}

$path = $argv[1];
$dex = file_get_contents($path);
if ($dex === false || strlen($dex) < 0x70 || substr($dex, 0, 4) !== "dex\n") {
    fwrite(STDERR, "invalid dex: {$path}\n");
    exit(1);
}

function u16le($s, $o) { return unpack('v', substr($s, $o, 2))[1]; }
function u32le($s, $o) { return unpack('V', substr($s, $o, 4))[1]; }
function uleb($s, &$o) {
    $v = 0; $shift = 0;
    do {
        $b = ord($s[$o++]);
        $v |= (($b & 0x7f) << $shift);
        $shift += 7;
    } while (($b & 0x80) !== 0 && $shift < 35);
    return $v;
}
function ulebAt($s, &$o, &$encodedLen) {
    $start = $o;
    $v = uleb($s, $o);
    $encodedLen = $o - $start;
    return $v;
}
function dexString($dex, $stringIdsOff, $idx) {
    $o = u32le($dex, $stringIdsOff + 4 * $idx);
    uleb($dex, $o);
    $end = strpos($dex, "\0", $o);
    return substr($dex, $o, $end - $o);
}

$fileSize = u32le($dex, 0x20);
$stringIdsOff = u32le($dex, 0x3c);
$typeIdsOff = u32le($dex, 0x44);
$protoIdsOff = u32le($dex, 0x4c);
$methodIdsOff = u32le($dex, 0x5c);
$classDefsOff = u32le($dex, 0x64);
$classDefsSize = u32le($dex, 0x60);
$dataSize = u32le($dex, 0x68);
$dataOff = u32le($dex, 0x6c);
$lmOff = $dataOff + $dataSize;

$magic = substr($dex, $lmOff, 4);
$encLen = u32le($dex, $lmOff + 4);
$key = (ord($dex[0x60]) + 1) & 0xff; // exact sub_BAC64 derivation
$payload = substr($dex, $lmOff + 8, $encLen);
for ($i = 0; $i < strlen($payload); $i++) {
    $payload[$i] = chr(ord($payload[$i]) ^ $key);
}

$tailLen = u32le($payload, strlen($payload) - 4);
$recordCountOff = strlen($payload) - $tailLen - 8;
$recordCount = u32le($payload, $recordCountOff);
$tailOff = strlen($payload) - $tailLen - 4;

printf("dex=%s\nactual=0x%X file_size=0x%X data_end=0x%X\n", $path, strlen($dex), $fileSize, $lmOff);
printf("lm_magic=%s version=%u enc_len=0x%X xor_key=0x%02X\n",
    bin2hex(substr($magic, 0, 3)), ord($magic[3]), $encLen, $key);
printf("record_count=%u record_count_off=0x%X tail_off=0x%X tail_len=0x%X\n",
    $recordCount, $recordCountOff, $tailOff, $tailLen);
printf("tail_first64=%s\n", bin2hex(substr($payload, $tailOff, min(64, $tailLen))));

$p = 0;
for ($n = 0; $n < $recordCount; $n++) {
    if ($p + 20 > $recordCountOff) {
        printf("TRUNCATED at record %u, p=0x%X\n", $n, $p);
        break;
    }
    $methodIdx = u32le($payload, $p);
    $flags = u32le($payload, $p + 4);
    $codeOff = u32le($payload, $p + 8);
    $group = u32le($payload, $p + 12);
    $u16Count = u32le($payload, $p + 16);
    $extraOff = $p + 20;
    $p += 20 + 2 * $u16Count;

    $mo = $methodIdsOff + 8 * $methodIdx;
    $classIdx = u16le($dex, $mo);
    $protoIdx = u16le($dex, $mo + 2);
    $nameIdx = u32le($dex, $mo + 4);
    $descriptorIdx = u32le($dex, $typeIdsOff + 4 * $classIdx);
    $className = dexString($dex, $stringIdsOff, $descriptorIdx);
    $methodName = dexString($dex, $stringIdsOff, $nameIdx);

    if ($group === 2 || $className === 'Lcom/dev/demo/MainActivity;') {
        $extra = substr($payload, $extraOff, 2 * $u16Count);
        printf("REC#%u payload_off=0x%X method_idx=%u class=%s name=%s proto_idx=%u flags=0x%X code_off=0x%X group=%u u16_count=%u\n",
            $n, $extraOff - 20, $methodIdx, $className, $methodName, $protoIdx,
            $flags, $codeOff, $group, $u16Count);
        printf("  extra_u16=%s\n", implode(' ', array_map(function($x) { return sprintf('%04X', $x); },
            $u16Count ? array_values(unpack('v*', $extra)) : array())));
        if ($codeOff && $codeOff + 16 <= strlen($dex)) {
            printf("  code_item: regs=%u ins=%u outs=%u tries=%u debug_off=0x%X insns_size=%u\n",
                u16le($dex, $codeOff), u16le($dex, $codeOff + 2), u16le($dex, $codeOff + 4),
                u16le($dex, $codeOff + 6), u32le($dex, $codeOff + 8), u32le($dex, $codeOff + 12));
        }
    }
}
printf("records_end=0x%X expected_count_field=0x%X delta=%d\n", $p, $recordCountOff, $recordCountOff - $p);

// Locate and decode MainActivity's class_data_item, preserving exact byte offsets.
for ($ci = 0; $ci < $classDefsSize; $ci++) {
    $cd = $classDefsOff + 32 * $ci;
    $classIdx = u32le($dex, $cd);
    $descriptorIdx = u32le($dex, $typeIdsOff + 4 * $classIdx);
    if (dexString($dex, $stringIdsOff, $descriptorIdx) !== 'Lcom/dev/demo/MainActivity;') continue;
    $classDataOff = u32le($dex, $cd + 24);
    printf("MainActivity class_def_idx=%u class_def_off=0x%X class_data_off=0x%X\n", $ci, $cd, $classDataOff);
    $q = $classDataOff;
    $sizes = array(uleb($dex, $q), uleb($dex, $q), uleb($dex, $q), uleb($dex, $q));
    printf("  sizes static=%u instance=%u direct=%u virtual=%u entries_off=0x%X\n",
        $sizes[0], $sizes[1], $sizes[2], $sizes[3], $q);
    for ($section = 0; $section < 4; $section++) {
        $lastIdx = 0;
        for ($j = 0; $j < $sizes[$section]; $j++) {
            $entryOff = $q;
            $diff = ulebAt($dex, $q, $diffLen);
            $lastIdx += $diff;
            $flagsOff = $q; $af = ulebAt($dex, $q, $flagsLen);
            $codeOff = null; $codeLen = 0; $codeFieldOff = 0;
            if ($section >= 2) {
                $codeFieldOff = $q;
                $codeOff = ulebAt($dex, $q, $codeLen);
            }
            if ($section >= 2) {
                $mo = $methodIdsOff + 8 * $lastIdx;
                $nameIdx = u32le($dex, $mo + 4);
                $name = dexString($dex, $stringIdsOff, $nameIdx);
                printf("  %s#%u entry=0x%X method_idx=%u name=%s flags=0x%X(flags@0x%X,len=%u) code_off=0x%X(code@0x%X,len=%u) end=0x%X\n",
                    $section === 2 ? 'direct' : 'virtual', $j, $entryOff, $lastIdx, $name, $af,
                    $flagsOff, $flagsLen, $codeOff, $codeFieldOff, $codeLen, $q);
            }
        }
    }
    printf("  class_data_end=0x%X next32=%s\n", $q, bin2hex(substr($dex, $q, 32)));
}
