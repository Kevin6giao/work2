# Evidence Model and Static-Recovery Reference

## Contents

1. Evidence hierarchy
2. Binary-reading rules
3. File-offset translation
4. Generic serialized layouts
5. Transform recognition
6. Compression and private containers
7. ELF reconstruction checks
8. DEX reconstruction checks
9. JNI and extracted-method evidence
10. Falsification rules

## 1. Evidence hierarchy

Rank evidence in this order:

1. Raw bytes plus a parser whose boundaries close exactly.
2. Machine instructions showing loads, stores, arithmetic, and calls.
3. Cross-references connecting producer and consumer functions.
4. Independent format validators and cryptographic checksums.
5. Equivalent behavior in another ABI build.
6. Decompiler pseudocode.
7. Names, strings, entropy, and visual similarity.

Use weak evidence to find candidates, never to close a claim. Record a claim as proven only when inputs, transform, output, and at least one independent invariant agree.

## 2. Binary-reading rules

- Treat example structures as notation, not universal formats.
- Determine endianness from code or outer format.
- Use packed serialization semantics; compiler padding is not evidence.
- Record the load width for every field: `u8`, `s8`, `u16`, `s16`, `u32`, `u64`, pointer, or LEB128.
- Preserve signed extension, zero extension, truncation, wraparound, and unaligned reads.
- Check `offset <= size` and `length <= size - offset` before slicing.
- Distinguish file offsets, relative virtual addresses, runtime virtual addresses, DEX data offsets, ZIP offsets, and indices.
- Treat a flexible array as bounded only by a proven outer length.

For each custom object, maintain a table:

| Relative offset | Width | Meaning | Producer | Consumer | Confidence |
|---:|---:|---|---|---|---|
| `+0x00` | 4 | candidate magic/flags | file bytes | parser A | observed |
| `+0x04` | 4 | candidate body length | packer | bounds check B | proven after closure |

## 3. File-offset translation

For a virtual address `va` inside an ELF `PT_LOAD` segment:

```text
segment.p_vaddr <= va < segment.p_vaddr + segment.p_filesz
file_offset = segment.p_offset + (va - segment.p_vaddr)
```

For memory-only bytes in the BSS tail:

```text
segment.p_vaddr + segment.p_filesz <= va
va < segment.p_vaddr + segment.p_memsz
```

No source file bytes exist for that range. Determine the initializer from code rather than reading past the segment.

For PIE/shared objects, static tools may show an image base. Normalize to RVA before comparing architectures. Never subtract a guessed base when program headers can establish the mapping.

## 4. Generic serialized layouts

These layouts are analytical templates only. Add, remove, or reorder fields according to actual accesses.

### 4.1 Referenced blob

```c
struct BlobRefDisk {
    uint32_t offset;
    uint32_t size;
    uint32_t flags;
    uint32_t checksum_or_reserved;
};
```

Prove whether `offset` is absolute, container-relative, payload-relative, or virtual. Prove whether `size` includes the header.

### 4.2 Cipher configuration

```c
struct CipherConfigDisk {
    uint8_t  magic[magic_size];
    uint16_t version;
    uint16_t flags;
    uint32_t total_size;
    uint32_t key_source_offset;
    uint32_t key_source_size;
    uint32_t table_count;
    uint8_t  variable_data[];
};
```

Common traps:

- A displayed hexadecimal string may be an identifier, not decoded key bytes.
- A parser may XOR a copy to expose tags while key derivation still consumes the original bytes.
- A “key length” may count bits, words, odd/even positions, or include a terminator.
- Table cardinality may be derived from a bit count or overridden by another field.

### 4.3 Encrypted record

```c
struct EncryptedRecordDisk {
    uint32_t record_size;
    uint32_t encrypted_size;
    uint32_t plain_size_or_flags;
    uint8_t  body[];
};
```

Determine whether `record_size` includes itself, the remaining header, padding, and a plaintext suffix. Use the parser's cursor update as authoritative evidence.

### 4.4 Compression envelope

```c
struct CompressionEnvelopeDisk {
    uint8_t  codec_or_properties[variable];
    uint64_t unpacked_size;
    uint32_t packed_size;
    uint8_t  packed_data[packed_size];
};
```

Field order and widths vary. Accept a codec interpretation only when properties are legal and every length closes on the record boundary.

### 4.5 Private ELF container

```c
struct PrivateElfDisk {
    uint32_t format_version;
    uint32_t flags;
    uint32_t ehdr_size;
    uint32_t phdr_size;
    uint32_t segment_table_size;
    uint32_t relocation_table_size;
    uint32_t image_size;
    uint8_t  payload[];
};
```

The container may store a masked ELF header, detached program headers, segment fragments, compressed pages, imports, exports, and private relocations. Infer order from the private mapper.

### 4.6 Appended DEX container

```c
struct DexContainerDisk {
    uint8_t  magic[variable];
    uint32_t payload_size;
    uint32_t config_size;
    uint8_t  raw_config[config_size];
    uint32_t record_count;
    uint8_t  records[];
};
```

Do not generalize any magic or field order. Locate the container from the native parser and verify against physical bytes.

### 4.7 JNI registration

```c
typedef struct {
    const char *name;
    const char *signature;
    void       *fnPtr;
} JNINativeMethod;
```

On 64-bit targets the conceptual fields remain three pointers. Arrays can be stack-built, heap-built, decrypted, or materialized from metadata. JNI descriptors provide stronger evidence than guessed C prototypes.

### 4.8 Extracted-method metadata

```c
struct MethodBinding {
    uint32_t method_index;
    uint32_t code_or_metadata_index;
};

struct ExtractedMethodRecord {
    uint32_t group_or_class_index;
    uint32_t method_count;
    uint32_t binding_table_offset;
    uint32_t code_table_offset;
    uint32_t decode_material_offset;
    uint32_t flags;
};
```

The real format may use LEB128, pointer tables, fixed-stride records, or relative offsets. Recover it from cursor increments and allocation sizes.

## 5. Transform recognition

### XOR/add/rotate chains

Preserve operation order and width:

```text
x = u32(x + c1)
x = rol32(x, r)
x = x ^ c2
```

Reordering these operations usually changes the result. Record whether shifts use a masked count and whether arithmetic is signed.

### RC4 and RC4-like permutations

Standard KSA shape:

```text
S[i] = i for i in 0..255
j = 0
for i in 0..255:
    j = (j + S[i] + key[i mod keyLen]) mod 256
    swap(S[i], S[j])
```

Standard PRGA shape:

```text
i = (i + 1) mod 256
j = (j + S[i]) mod 256
swap(S[i], S[j])
K = S[(S[i] + S[j]) mod 256]
out = in XOR K
```

Record every deviation:

- nonzero initial `i` or `j`;
- update before/after swap;
- additional key/table term;
- output index using subtraction, XOR, or another state byte;
- state carry between records;
- skipped initial keystream;
- partial encryption.

Validate a candidate by exact envelope closure, not a recognizable first four plaintext bytes alone.

### TEA-family and custom ARX

Identify the delta constant, word order, round count, sum direction, key-index selection, and block/tail handling. Similar constants do not prove standard TEA/XTEA/XXTEA.

### AES-family

Prove whether a library call or expanded round-key schedule is present. Recover mode, IV, padding, authentication tag, AAD, and counter byte order. A 16-byte key alone is not evidence of AES.

### Key derivation

Represent derivation as a pure function:

```text
derived = KDF(raw_config, seed, identity, record_index, tables, flags)
```

Add explicit types to each intermediate. If the native code relies on 32-bit wraparound, implement masking after every relevant operation in a language with unbounded integers.

## 6. Compression and private containers

Identify compression from code calls and header constraints together:

- zlib/DEFLATE: wrapper type, window bits, expected output size, and stream-end status;
- raw DEFLATE: no zlib header; do not feed it blindly to a wrapped decoder;
- LZMA1: properties byte, dictionary size, uncompressed size, and raw stream boundaries;
- LZMA2/XZ: container magic and check type;
- custom paging: per-page length/flag/checksum and concatenation order.

Require decompressor consumption and output length to match the parsed envelope. Trailing bytes must have an explained role.

## 7. ELF reconstruction checks

Validate at least:

- ELF magic, class, data encoding, version, OS ABI, and machine;
- ELF/program/section header entry sizes and counts;
- all table ranges within the file;
- `PT_LOAD`: `p_filesz <= p_memsz`, valid alignment, and bounded source bytes;
- entry point or constructor targets within executable mappings;
- dynamic string/symbol tables and hashes;
- relocation type valid for the target architecture;
- relocation destination within a mapped writable region during relocation;
- imported symbol names resolve coherently;
- executable regions disassemble to plausible control flow.

Section headers may be absent in valid runtime-oriented ELFs. Program headers and dynamic data are more important for loading.

## 8. DEX reconstruction checks

For standard DEX, validate:

- `magic` and version;
- `header_size == 0x70` for standard versions;
- endian tag;
- header `file_size` equals intended logical file length;
- every ID/data section count and offset is bounded;
- `map_off` is aligned and map items are bounded/non-overlapping as required;
- ULEB128/SLEB128 values terminate;
- class-data method index deltas remain in range;
- non-native/non-abstract methods have valid code items;
- instruction references and branch targets are in range.

DEX integrity fields:

```text
signature = SHA1(file[32:])              -> header[12:32]
checksum  = Adler32(file[12:])            -> header[8:12], little-endian
```

Compute signature first, then checksum. A protection scheme may intentionally leave stale values before loading; report that distinction rather than silently “repairing” evidence.

To find a logical DEX end, parse the map list and all referenced data. Header `file_size` can be deliberately smaller than the physical carrier file.

## 9. JNI and extracted-method evidence

For fixed registration, prove:

```text
FindClass(class_descriptor)
JNINativeMethod[] construction
RegisterNatives(clazz, table, count)
```

For extracted methods, additionally prove:

```text
target class initialization
-> registration trigger(group/index)
-> metadata selection
-> original method name + JNI descriptor
-> generated/shared thunk
-> RegisterNatives(target class)
-> thunk ABI adaptation
-> hidden code lookup/decode
-> interpreter or compiled implementation
```

The first argument after `JNIEnv*` is a receiver for instance methods and `jclass` for static methods. Decode declared arguments from the JNI descriptor, including wide primitive and object handling.

## 10. Falsification rules

Reject or downgrade a hypothesis when any of these occurs:

- a parsed length does not close on a known boundary;
- a claimed key ignores bytes consumed by the derivation code;
- an algorithm works only after a sample-specific offset or key is inserted;
- decrypted magic matches but later structure is invalid;
- decompression succeeds while leaving unexplained bytes or wrong output size;
- reconstructed ELF segments do not match the private mapper's writes;
- reconstructed DEX parses but method/code indices are inconsistent;
- a native registration lacks an exact name/signature pair from the artifact;
- restored Java logic is inferred only from app behavior or method naming;
- cross-architecture evidence contradicts a claimed invariant.

Record failed hypotheses. They prevent future analysts from repeating attractive but incorrect paths.
