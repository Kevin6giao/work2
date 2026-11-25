import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import org.tukaani.xz.LZMAInputStream;

/** Small file adapter for the raw-LZMA envelope used by the protected DEX records. */
public final class RawLzmaDecoder {
    public static void main(String[] args) throws Exception {
        if (args.length != 5) {
            throw new IllegalArgumentException("usage: input output uncompressedSize propsByte dictSize");
        }
        long unpackedSize = Long.parseLong(args[2]);
        byte propsByte = (byte) Integer.parseInt(args[3]);
        int dictSize = Integer.parseInt(args[4]);
        long written = 0;
        try (InputStream source = new BufferedInputStream(new FileInputStream(args[0]));
             InputStream lzma = new LZMAInputStream(source, unpackedSize, propsByte, dictSize);
             OutputStream output = new BufferedOutputStream(new FileOutputStream(args[1]))) {
            byte[] buffer = new byte[65536];
            for (int count; (count = lzma.read(buffer)) != -1; ) {
                output.write(buffer, 0, count);
                written += count;
            }
        }
        if (written != unpackedSize) {
            throw new IllegalStateException("decoded length " + written + " != " + unpackedSize);
        }
    }
}
