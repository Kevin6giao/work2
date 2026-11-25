<?php
// Read-only helper: derive the global 16-byte key from the shell DEX, decrypt
// the lm-v3 0x100-byte-row table, and test both table directions on a method.

if ($argc < 3) { fwrite(STDERR, "usage: php analyze_vmp_table.php <shell-dex> <real-dex>\n"); exit(2); }
function u32($s,$o){return unpack('V',substr($s,$o,4))[1];}
function align4($v){return ($v+3)&~3;}
function makeKey($input,&$seed){
    $out=str_repeat("\0",16); $rolling=2; $len=strlen($input);
    for($i=0;$i<$len;$i++){ $b=ord($input[$i]); $rolling=(($rolling*31)+$b)&0xff; $out[$i%16]=chr($b); }
    $acc=2*$len;
    for($i=0;$i<$len;$i++,$acc++){
        $b=ord($input[$i]); $mix=(($b^$i)^(($acc*5)&0xff))&0xff; $idx=$i%16; $old=ord($out[$idx]);
        $low=(($old&15)^$rolling); $high=((($old>>4)&15)^$rolling);
        $out[$idx]=chr((($rolling^$seed)^($low|$high))&0xff);
        $seed=($seed^($mix^($acc+$rolling+$len)))&0xffffffff;
    }
    return $out;
}
function deriveKey($shell){
    $map=u32($shell,0x34); $count=u32($shell,$map); $logical=align4($map+4+12*$count);
    $meta=$logical+12; $decoded=substr($shell,$meta);
    for($i=0;$i<strlen($decoded);$i++)$decoded[$i]=chr(ord($decoded[$i])^0xc6);
    $last=-1;
    for($p=0;$p+12<=strlen($decoded);$p++) if(substr($decoded,$p,4)==="\x10\x2b\0\0"){
        $kl=u32($decoded,$p+4);$el=u32($decoded,$p+8);
        if($el>=0x60&&$el<=0x6f)$vl=$el^0x40;elseif($el>=0x70&&$el<=0x7f)$vl=$el^0x60;else $vl=$el;
        $end=$p+12+$kl+$vl;if($end<=strlen($decoded))$last=$end;
    }
    if($last<0)throw new Exception('rawConfig not found');
    $seed=222; return makeKey(substr($shell,$meta,$last),$seed);
}
function rc4x($input,$key){
    $s=range(0,255);$j=0;
    for($i=0;$i<256;$i++){$j=($j+$s[$i]+ord($key[$i%16]))&255;$t=$s[$i];$s[$i]=$s[$j];$s[$j]=$t;}
    $i=3;$j=5;$out=$input;
    for($n=0;$n<strlen($out);$n++){$i=($i+2)&255;$j=($j+$s[$i]+1)&255;$t=$s[$i];$s[$i]=$s[$j];$s[$j]=$t;$out[$n]=chr(ord($out[$n])^$s[($s[$i]+$s[$j])&255]);}
    return $out;
}
$shell=file_get_contents($argv[1]);$dex=file_get_contents($argv[2]);$key=deriveKey($shell);
$lm=u32($dex,0x68)+u32($dex,0x6c);$len=u32($dex,$lm+4);$p=substr($dex,$lm+8,$len);$k=(ord($dex[0x60])+1)&255;
for($i=0;$i<$len;$i++)$p[$i]=chr(ord($p[$i])^$k);
$tailLen=u32($p,$len-4);$tailOff=$len-$tailLen-4;$table=rc4x(substr($p,$tailOff,$tailLen),$key);
$codeOff=u32($p,8);$insnCount=u32($dex,$codeOff+12);$cipher=substr($dex,$codeOff+16,2*$insnCount);
$direct='';$inverse='';
for($i=0;$i<strlen($cipher);$i++){
    $row=substr($table,$i*256,256);$c=ord($cipher[$i]);$direct.=$row[$c];$pos=strpos($row,chr($c));$inverse.=chr($pos===false?0:$pos);
}
printf("key=%s table_len=0x%X rows=%u code_off=0x%X code_bytes=%u\n",bin2hex($key),strlen($table),strlen($table)>>8,$codeOff,strlen($cipher));
printf("table_first32=%s\n",bin2hex(substr($table,0,32)));
printf("cipher =%s\n",bin2hex($cipher));
printf("rc4    =%s\n",bin2hex(rc4x($cipher,$key)));
printf("direct =%s\n",bin2hex($direct));
printf("inverse=%s\n",bin2hex($inverse));
$signatureHash = -672009692; // diagnostic only; derived by temp/SignatureHash.java
$selectedRow = ($signatureHash & 0xff) % (strlen($table) >> 8);
$map = substr($table, $selectedRow * 256, 256);
printf("signature_hash=%d low_byte=0x%02X selected_row=%u\n", $signatureHash, $signatureHash & 0xff, $selectedRow);

// Exact low 16-bit semantics of sub_8B52C.  The function reads one encrypted
// code unit, consults config key "fvp", and returns a transformed code unit.
function fetchUnit(int $raw, int $key, bool $fvpOne): int {
    $lo = $raw & 0xff; $hi = ($raw >> 8) & 0xff; $key &= 0xff;
    if ($fvpOne) {
        $hd = ($hi - $key) & 0xffffffff;
        $ld = ($lo - $key) & 0xffffffff;
        $h = (($hd & 0xff) ^ (($hd & 0x10) === 0 ? 0xe2 : 0xe7)) & 0xff;
        $l = (($ld & 0xff) ^ (($ld & 0x10) === 0 ? 0xe2 : 0xe7)) & 0xff;
    } else {
        $ha = ($hi + 0xf0) & 0xffffffff;
        $la = ($raw + 0xf0) & 0xffffffff;
        $h = (($ha & 0xff) ^ (($ha & 1) === 0 ? 0x2e : 0x7e)) & 0xff;
        $l = (($la & 0xff) ^ (($la & 1) === 0 ? 0x2e : 0x7e)) & 0xff;
    }
    return (($h ^ $key) << 8) | ($l ^ $key);
}
$methodIdsOff = u32($dex, 0x5c);
$classIdx = unpack('v', substr($dex, $methodIdsOff + 8*u32($p,0), 2))[1];
$evidenceRow = 0;        // config+0x28 normal/default selector; see sub_5EBA4/C32C4
$methodNameIndex = u32($dex, $methodIdsOff + 8 * u32($p,0) + 4);
$evidenceKey = (0 ^ 2 ^ $classIdx ^ 3 ^ $methodNameIndex ^ 0x2C) & 0xff;
                         // selector ^ ins_size ^ class_idx ^ regs ^ method_ids[method]+4(name_idx) ^ 0x2C
$evidenceMap = substr($table, $evidenceRow * 256, 256);
$evidenceUnits = ''; $evidenceOps = '';
for ($n = 0; $n < $insnCount; $n++) {
    $raw = unpack('v', substr($cipher, 2 * $n, 2))[1];
    $u = fetchUnit($raw, $evidenceKey, true);
    $evidenceUnits .= sprintf('%04x', $u);
    $evidenceOps .= sprintf('%02x', ord($evidenceMap[$u & 0xff]));
}
printf("evidence fvp=1 row=%u key=0x%02X units=%s mapped_low_opcodes=%s\n",
    $evidenceRow, $evidenceKey, $evidenceUnits, $evidenceOps);

// sub_BAC64 builds a 0x68-byte heap record and sub_53584 stores that record
// address as the VM's initial PC.  Reconstruct the one MainActivity record
// exactly as it exists immediately after parsing (allocator addresses are zero
// here because u16_count is zero and those fields remain null).
$record = str_repeat("\0", 0x68);
$record = substr_replace($record, pack('V', u32($p, 0)), 0x00, 4); // method_idx
$record = substr_replace($record, pack('V', u32($p, 4)), 0x04, 4); // flags
$record = substr_replace($record, pack('V', u32($p, 8)), 0x08, 4); // code_off
$record = substr_replace($record, pack('V', u32($p,12)), 0x0c, 4); // group
$record = substr_replace($record, pack('V', u32($p,16)), 0x10, 4); // u16_count
$record = substr_replace($record, pack('V', $classIdx), 0x28, 4);
printf("vm_record=%s\n", bin2hex($record));
printf("vm_record_units:\n");
for ($n=0; $n<0x68/2; $n++) {
    $raw=unpack('v',substr($record,2*$n,2))[1];
    $fu=fetchUnit($raw,$evidenceKey,true);
    printf("%02u off=%02x raw=%04x fetch=%04x op=%02x operand=%04x ref=%04x\n",
        $n,2*$n,$raw,$fu,ord($evidenceMap[$fu&255]),operandUnit($raw,$evidenceKey,true),indexUnit($raw,$evidenceKey));
}
foreach ([0x2d => 'last/only thunk: mmap zero after slot',
          0xc6 => 'non-last thunk: next-slot template byte 0xeb'] as $kb => $why) {
    printf("thunk_key_candidate key=0x%02x (%s) code_item:\n", $kb, $why);
    for ($n=0; $n<$insnCount; $n++) {
        $raw=unpack('v',substr($cipher,2*$n,2))[1];
        $fu=fetchUnit($raw,$kb,true);
        printf("%02u:%04x/%02x/%04x%s",$n,$fu,ord($evidenceMap[$fu&255]),operandUnit($raw,$kb,true),(($n+1)%4)?" ":"\n");
    }
    if ($insnCount%4) echo "\n";
    printf("thunk_key_candidate key=0x%02x record_first8:\n", $kb);
    for ($n=0; $n<8; $n++) {
        $raw=unpack('v',substr($record,2*$n,2))[1];
        $fu=fetchUnit($raw,$kb,true);
        printf("%02u:%04x/%02x/%04x%s",$n,$fu,ord($evidenceMap[$fu&255]),operandUnit($raw,$kb,true),(($n+1)%4)?" ":"\n");
    }
}
function operandUnit(int $raw, int $key, bool $fvpOne): int {
    $lo=$raw&255; $hi=($raw>>8)&255; $key&=255;
    if ($fvpOne) {
        $hd=($hi-$key)&0xffffffff; $ld=($lo-$key)&0xffffffff;
        $h=(($hd&255) ^ (($hd&0x20)===0 ? 0xd2 : 0xd7))&255;
        $l=(($ld&255) ^ (($ld&0x20)===0 ? 0xd2 : 0xd7))&255;
    } else {
        $ha=($hi+0xee)&0xffffffff; $la=($raw+0xee)&0xffffffff;
        $h=(($ha&255) ^ (($ha&4)===0 ? 0x2d : 0x7d))&255;
        $l=(($la&255) ^ (($la&2)===0 ? 0x2d : 0x7d))&255;
    }
    return ((($h^$key)&255)<<8) | (($l^$key)&255);
}
// sub_8AD60(index, a3=0), normal path when rawConfig has neither fvq=1 nor fv=1.
function indexUnit(int $raw, int $key): int {
    $lo=$raw&255; $hi=($raw>>8)&255; $key&=255;
    $hd=($hi-$key)&0xffffffff; $ld=($lo-$key)&0xffffffff;
    $h=(($hd&255) ^ (($hd&0x40)===0 ? 0xb2 : 0xb7))&255;
    $l=(($ld&255) ^ (($ld&0x40)===0 ? 0xb2 : 0xb7))&255;
    return ((($h^$key)&255)<<8) | (($l^$key)&255);
}
printf("index raw  fetch op operand refidx\n");
for($n=0;$n<$insnCount;$n++){
    $raw=unpack('v',substr($cipher,2*$n,2))[1];
    $fu=fetchUnit($raw,$evidenceKey,true); $ou=operandUnit($raw,$evidenceKey,true);
    printf("%02u %04x %04x %02x %04x %04x\n",$n,$raw,$fu,ord($evidenceMap[$fu&255]),$ou,indexUnit($raw,$evidenceKey));
}
foreach ([0, 0x24, 0x69] as $sel) {
    $kb=$sel^$evidenceKey; $r=$sel%(strlen($table)>>8); $rm=substr($table,$r*256,256);
    printf("selector_candidate=0x%02x row=%u key=0x%02x\n",$sel,$r,$kb);
    for($n=0;$n<$insnCount;$n++){
        $raw=unpack('v',substr($cipher,2*$n,2))[1]; $fu=fetchUnit($raw,$kb,true);
        printf("%02u:%04x/%02x/%04x%s",$n,$fu,ord($rm[$fu&255]),operandUnit($raw,$kb,true),(($n+1)%4)?" ":"\n");
    }
    if($insnCount%4) echo "\n";
}
echo "selector_candidates_first_high_lt_regs:\n";
for($sel=0;$sel<256;$sel++){
    $kb=$sel^$evidenceKey;$row=substr($table,($sel%100)*256,256);
    $u0=fetchUnit(unpack('v',substr($cipher,0,2))[1],$kb,true);
    if((($u0>>8)&255) >= 3) continue;
    $op=ord($row[$u0&255]);
    $o1=operandUnit(unpack('v',substr($cipher,2,2))[1],$kb,true);
    $o2=operandUnit(unpack('v',substr($cipher,4,2))[1],$kb,true);
    printf("sel=%02x row=%u key=%02x first=%04x op=%02x operand1=%04x operand2=%04x\n",$sel,$sel%100,$kb,$u0,$op,$o1,$o2);
}
foreach ([false, true] as $fvpOne) {
    for ($kb = 0; $kb < 256; $kb++) {
        $u0 = fetchUnit(unpack('v', substr($cipher, 0, 2))[1], $kb, $fvpOne);
        if (ord($map[$u0 & 0xff]) !== 0x82) continue;
        $units=[]; $opcodes=[];
        for($n=0;$n<$insnCount;$n++){
            $raw=unpack('v',substr($cipher,2*$n,2))[1];
            $u=fetchUnit($raw,$kb,$fvpOne);$units[]=$u;$opcodes[]=ord($map[$u&0xff]);
        }
        $unitHex=''; foreach($units as $v) $unitHex.=sprintf('%04x',$v);
        $opcodeHex=''; foreach($opcodes as $v) $opcodeHex.=sprintf('%02x',$v);
        printf("fetch_candidate fvp=%u key=0x%02X units=%s mapped_low_opcodes=%s\n",
            $fvpOne?1:0,$kb,$unitHex,$opcodeHex);
    }
}
echo "first_instruction_candidates_for_Activity.onCreate(method_idx=269):\n";
$row0=substr($table,0,256);
for($kb=0;$kb<256;$kb++){
    $raw0=unpack('v',substr($cipher,0,2))[1];
    $raw1=unpack('v',substr($cipher,2,2))[1];
    $raw2=unpack('v',substr($cipher,4,2))[1];
    $u0=fetchUnit($raw0,$kb,true);
    $o1=indexUnit($raw1,$kb);
    $o2=indexUnit($raw2,$kb);
    if($o1===269) printf("key=%02x vmop=%02x first=%04x idx1=%04x idx2=%04x x26_low=%02x\n",
        $kb,ord($row0[$u0&255]),$u0,$o1,$o2,$kb^0xf6);
}
$invokeOps=array_flip([0x0a,0x0d,0x19,0x31,0x66,0x9b,0xb4,0xda,0xdc,0xde]);
echo "selector_bound_first_invoke_candidates(method_idx=269):\n";
for($sel=0;$sel<256;$sel++){
    $kb=$sel^$evidenceKey;$row=substr($table,($sel%100)*256,256);
    $u0=fetchUnit(unpack('v',substr($cipher,0,2))[1],$kb,true);
    $vm=ord($row[$u0&255]);
    $mi=operandUnit(unpack('v',substr($cipher,2,2))[1],$kb,true);
    if(isset($invokeOps[$vm]) && $mi===269)
        printf("selector=%02x row=%u key=%02x vmop=%02x unit0=%04x argword=%04x\n",$sel,$sel%100,$kb,$vm,$u0,indexUnit(unpack('v',substr($cipher,4,2))[1],$kb));
}
echo "pc2_invoke_candidates_row0:\n";
for($kb=0;$kb<256;$kb++){
    $u2=fetchUnit(unpack('v',substr($cipher,4,2))[1],$kb,true);
    $vm=ord($row0[$u2&255]);
    if(!isset($invokeOps[$vm])) continue;
    $mi=operandUnit(unpack('v',substr($cipher,6,2))[1],$kb,true);
    if($mi<12149) printf("key=%02x global_low=%02x op=%02x first=%04x method_idx=%u argword=%04x\n",
        $kb,$kb^0xf6,$vm,$u2,$mi,operandUnit(unpack('v',substr($cipher,8,2))[1],$kb,true));
}
for($r=0;$r<(strlen($table)>>8);$r++){
    $row=substr($table,$r*256,256);$c0=ord($cipher[0]);$d0=ord($row[$c0]);$ip=strpos($row,chr($c0));
    if($d0===0x6f||$ip===0x6f){
        $sameD='';$sameI='';
        for($i=0;$i<strlen($cipher);$i++){$c=ord($cipher[$i]);$sameD.=$row[$c];$q=strpos($row,chr($c));$sameI.=chr($q===false?0:$q);}
        printf("row=%u first direct=%02X inverse=%02X same_direct=%s same_inverse=%s\n",$r,$d0,$ip,bin2hex($sameD),bin2hex($sameI));
    }
}
for($r=0;$r<(strlen($table)>>8);$r++){
    $row=substr($table,$r*256,256);
    if(ord($row[0xc2])===0){
        $same='';for($i=0;$i<strlen($cipher);$i++)$same.=$row[ord($cipher[$i])];
        printf("zero-row=%u decoded=%s\n",$r,bin2hex($same));
    }
}
