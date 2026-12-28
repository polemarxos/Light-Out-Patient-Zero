package com.polemarxos.lightsout;

import android.app.Activity;
import android.content.ClipData;
import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Intent;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import android.util.Base64;
import android.webkit.JavascriptInterface;
import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;

/** The map at the end of a game, as a picture or a film: hands that one file to the app the player picks. It gives nothing else away. */
public class Pictures extends ContentProvider {
    private static volatile String type = "image/jpeg";
    private static String ending() { return type.equals("video/mp4") ? ".mp4" : type.equals("video/webm") ? ".webm" : ".jpg"; }

    /** The door for the page. */
    static final class Door {
        private final Activity a;
        Door(Activity a) { this.a = a; }
        @JavascriptInterface public void share(String jpeg) { send(jpeg, "image/jpeg"); }
        @JavascriptInterface public void film(String data, String kind) { send(data, "video/webm".equals(kind) ? "video/webm" : "video/mp4"); }
        private void send(String data, String kind) {
            try {
                byte[] b = Base64.decode(data, Base64.DEFAULT);
                if (b.length < 100 || b.length > 60_000_000) return;
                type = kind;
                try (FileOutputStream o = new FileOutputStream(new File(a.getCacheDir(), "map.out"))) { o.write(b); }
                Uri u = Uri.parse("content://" + a.getPackageName() + ".pictures/" + System.currentTimeMillis() + ending());
                Intent i = new Intent(Intent.ACTION_SEND).setType(kind).putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                i.setClipData(ClipData.newRawUri(null, u));
                a.runOnUiThread(() -> { try { a.startActivity(Intent.createChooser(i, null)); } catch (Exception ignored) { } });
            } catch (Exception ignored) { }
        }
    }

    private File file() { return new File(getContext().getCacheDir(), "map.out"); }
    @Override public boolean onCreate() { return true; }
    @Override public String getType(Uri u) { return type; }
    @Override public ParcelFileDescriptor openFile(Uri u, String mode) throws FileNotFoundException {
        if (!"r".equals(mode)) throw new FileNotFoundException("read only");
        return ParcelFileDescriptor.open(file(), ParcelFileDescriptor.MODE_READ_ONLY);
    }
    @Override public Cursor query(Uri u, String[] p, String s, String[] a, String o) {
        MatrixCursor c = new MatrixCursor(new String[] { OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE });
        c.addRow(new Object[] { "Lights Out" + ending(), file().length() });
        return c;
    }
    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int delete(Uri u, String s, String[] a) { return 0; }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { return 0; }
}
