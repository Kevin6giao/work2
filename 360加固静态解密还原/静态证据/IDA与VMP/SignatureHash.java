import java.io.InputStream;
import java.security.CodeSigner;
import java.security.cert.Certificate;
import java.util.Arrays;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;

/** Computes the value returned by android.content.pm.Signature.hashCode(). */
public final class SignatureHash {
    public static void main(String[] args) throws Exception {
        try (JarFile jar = new JarFile(args[0], true)) {
            JarEntry selected = null;
            for (JarEntry entry : java.util.Collections.list(jar.entries())) {
                if (!entry.isDirectory() && !entry.getName().startsWith("META-INF/")) {
                    try (InputStream in = jar.getInputStream(entry)) {
                        while (in.read() != -1) { /* force v1 signature verification */ }
                    }
                    if (entry.getCodeSigners() != null) {
                        selected = entry;
                        break;
                    }
                }
            }
            if (selected == null) throw new IllegalStateException("no signed APK entry");
            CodeSigner signer = selected.getCodeSigners()[0];
            Certificate cert = signer.getSignerCertPath().getCertificates().get(0);
            byte[] signatureBytes = cert.getEncoded();
            int hash = Arrays.hashCode(signatureBytes);
            System.out.printf("entry=%s%ncert_len=%d%nhash_signed=%d%nhash_u32=0x%08X%nrow_unsigned_mod_100=%d%n",
                    selected.getName(), signatureBytes.length, hash, hash,
                    Integer.remainderUnsigned(hash, 100));
            System.out.printf("row_low_byte_mod_100=%d%n", (hash & 0xff) % 100);
        }
    }
}
