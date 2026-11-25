import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/**
 * 只做静态容器解析：从 APK 的 classes.dex 尾部提取加固元数据和内层密文块。
 * 所有生成文件必须位于 temp 目录中。
 */
public final class StaticContainerParser {
    private static final byte[] RECORD_MAGIC = {0x10, 0x2b, 0, 0};

    public static void main(String[] args) throws Exception {
        Path apk = Path.of(args.length > 0 ? args[0] : "demo.apk").toAbsolutePath().normalize();
        Path out = Path.of(args.length > 1 ? args[1] : "temp/static-container").toAbsolutePath().normalize();
        Path tempRoot = Path.of("temp").toAbsolutePath().normalize();
        if (!out.startsWith(tempRoot)) throw new IllegalArgumentException("输出目录必须位于 temp 中: " + out);
        Files.createDirectories(out);

        byte[] dex = readZipEntry(apk, "classes.dex");
        byte[] appId = readZipEntry(apk, "assets/.jgapp");
        Files.write(out.resolve("shell_classes.dex"), dex);
        Files.write(out.resolve("jgapp.bin"), appId);

        int mapOff = u32(dex, 0x34);
        int mapCount = u32(dex, mapOff);
        int logicalEnd = align4(mapOff + 4 + mapCount * 12);
        if (logicalEnd + 12 > dex.length || dex[logicalEnd] != 0x71 || dex[logicalEnd + 1] != 0x68) {
            throw new IOException("未找到 qh 加固尾部容器");
        }
        int outerLength = u32(dex, logicalEnd + 4);
        if (outerLength != dex.length - logicalEnd - 9) {
            throw new IOException("外层长度不匹配: " + outerLength);
        }

        int metadataStart = logicalEnd + 12;
        byte[] transformed = new byte[dex.length - metadataStart];
        for (int i = 0; i < transformed.length; i++) transformed[i] = (byte) (dex[metadataStart + i] ^ 0xc6);
        List<Integer> markers = findMarkers(transformed);
        if (markers.isEmpty()) throw new IOException("未找到元数据记录");

        StringBuilder table = new StringBuilder("offset\tkey\tvalue\n");
        int binaryRelative = -1;
        for (int n = 0; n < markers.size(); n++) {
            int p = markers.get(n);
            int keyLen = u32(transformed, p + 4);
            int valueLen = decodeLength(u32(transformed, p + 8));
            int end = checkedAdd(p, 12, keyLen, valueLen);
            if (end > transformed.length) throw new IOException("元数据记录越界: 0x" + Integer.toHexString(p));
            String key = decodeText(transformed, p + 12, keyLen);
            String value = decodeText(transformed, p + 12 + keyLen, valueLen);
            table.append(String.format("0x%x\t%s\t%s%n", p, key, value));
            if (n == markers.size() - 1) binaryRelative = end;
        }
        Files.writeString(out.resolve("metadata.tsv"), table, StandardCharsets.UTF_8);

        int cursor = metadataStart + binaryRelative;
        int blockCount = u32(dex, cursor);
        cursor += 4;
        StringBuilder blocks = new StringBuilder("index\trecord_offset\trecord_length\tcipher_length\n");
        for (int i = 0; i < blockCount; i++) {
            int recordOffset = cursor;
            int recordLength = u32(dex, cursor);
            cursor += 4;
            int cipherLength = u32(dex, cursor);
            cursor += 4;
            if (recordLength != cipherLength + 4 || cursor + cipherLength > dex.length) {
                throw new IOException("密文块长度不匹配: block=" + i);
            }
            byte[] cipher = new byte[cipherLength];
            System.arraycopy(dex, cursor, cipher, 0, cipherLength);
            Files.write(out.resolve("cipher_block_" + i + ".bin"), cipher);
            blocks.append(String.format("%d\t0x%x\t%d\t%d%n", i, recordOffset, recordLength, cipherLength));
            cursor += cipherLength;
        }
        Files.writeString(out.resolve("blocks.tsv"), blocks, StandardCharsets.UTF_8);
        Files.write(out.resolve("terminator.bin"), java.util.Arrays.copyOfRange(dex, cursor, dex.length));

        System.out.printf("APK: %s%nDEX logical end: 0x%x%nMetadata records: %d%nBlocks: %d%nRemaining terminator: %d byte(s)%nOutput: %s%n",
                apk, logicalEnd, markers.size(), blockCount, dex.length - cursor, out);
    }

    private static byte[] readZipEntry(Path apk, String name) throws IOException {
        try (ZipFile zip = new ZipFile(apk.toFile())) {
            ZipEntry entry = zip.getEntry(name);
            if (entry == null) throw new IOException("APK 缺少 " + name);
            try (InputStream in = zip.getInputStream(entry)) { return in.readAllBytes(); }
        }
    }

    private static List<Integer> findMarkers(byte[] data) {
        List<Integer> result = new ArrayList<>();
        for (int i = 0; i + 12 <= data.length; i++) {
            if (data[i] == RECORD_MAGIC[0] && data[i + 1] == RECORD_MAGIC[1]
                    && data[i + 2] == 0 && data[i + 3] == 0) result.add(i);
        }
        return result;
    }

    private static int decodeLength(int value) {
        if (value >= 0x60 && value <= 0x6f) return value ^ 0x40;
        if (value >= 0x70 && value <= 0x7f) return value ^ 0x60;
        return value;
    }

    private static String decodeText(byte[] data, int off, int len) {
        StringBuilder out = new StringBuilder(len);
        for (int i = 0; i < len; i++) {
            int v = data[off + i] & 0xff;
            boolean wrapped = v >= 0xc0;
            if (wrapped) v -= 0xc0;
            if (wrapped) v ^= 0x40;
            else if (v >= 0x50 && v <= 0x5f) v ^= 0x60;
            else if ((v >= 0x10 && v <= 0x3f) || (v >= 0x60 && v <= 0x6f)) v ^= 0x40;
            if (v == '\t' || v == '\n' || v == '\r' || v < 0x20 || v >= 0x7f) out.append(String.format("\\x%02x", v));
            else out.append((char) v);
        }
        return out.toString();
    }

    private static int u32(byte[] b, int off) throws IOException {
        if (off < 0 || off + 4 > b.length) throw new IOException("u32 越界: 0x" + Integer.toHexString(off));
        return ByteBuffer.wrap(b, off, 4).order(ByteOrder.LITTLE_ENDIAN).getInt();
    }

    private static int checkedAdd(int... values) throws IOException {
        long sum = 0;
        for (int value : values) sum += value;
        if (sum < 0 || sum > Integer.MAX_VALUE) throw new IOException("整数溢出");
        return (int) sum;
    }

    private static int align4(int value) { return (value + 3) & ~3; }
}
