package com.polemarxos.lightsout;

import android.app.Activity;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageInstaller;
import android.net.ConnectivityManager;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.util.Log;
import android.webkit.JavascriptInterface;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import org.json.JSONObject;

/**
 * Finds a newer version in hub/feed.json of the repo, downloads its APK and hands it to Android to install.
 * On Wi-Fi it downloads by itself, on mobile data it asks first. Android accepts the APK only if it carries the same signature.
 * The Google Play build has none of this (BuildConfig.SELF_UPDATE is false): Play updates its own apps.
 */
public final class Updater {
    private static final String TAG = "LightsOutUpdate", FEED = "https://raw.githubusercontent.com/polemarxos/Light-Out-Patient-Zero/main/hub/feed.json", DONE = "com.polemarxos.lightsout.INSTALLED";
    private final Activity act;
    private volatile String state = "", version = "", apk = "", sha = "";
    private volatile int percent;
    private volatile long size, checked;
    private volatile boolean busy;

    private final BroadcastReceiver result = new BroadcastReceiver() {
        @SuppressWarnings("deprecation") @Override public void onReceive(Context c, Intent i) {
            int s = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
            Log.i(TAG, "install status " + s + " " + i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE));
            if (s == PackageInstaller.STATUS_PENDING_USER_ACTION) {
                Intent ask = i.getParcelableExtra(Intent.EXTRA_INTENT);
                set("ready"); if (ask != null) act.startActivity(ask);
            } else if (s == PackageInstaller.STATUS_FAILURE_ABORTED) set("ready");
            else if (s != PackageInstaller.STATUS_SUCCESS) { file().delete(); set("err"); }
        }
    };

    Updater(Activity a) {
        act = a;
        IntentFilter f = new IntentFilter(DONE);
        if (Build.VERSION.SDK_INT >= 33) a.registerReceiver(result, f, Context.RECEIVER_NOT_EXPORTED); else a.registerReceiver(result, f);
    }
    void close() { act.unregisterReceiver(result); }

    @JavascriptInterface public String state() {
        try { return new JSONObject().put("s", state).put("v", version).put("p", percent).put("mb", Math.round(size / 1e6)).toString(); } catch (Exception e) { return "{\"s\":\"\"}"; }
    }
    /** The button of the title screen: download, or install when the file is here. */
    @JavascriptInterface public void go() {
        if (busy) return;
        if (state.equals("ready") || state.equals("perm")) run(this::install);
        else if (state.equals("new")) run(this::download);
        else { checked = 0; check(); }
    }

    /** At the start and when the player comes back, at most once in three hours. */
    void check() {
        if (state.equals("perm") && allowed()) { run(this::install); return; }
        if (busy || System.currentTimeMillis() - checked < 3 * 3600_000L) return;
        checked = System.currentTimeMillis();
        run(() -> {
            JSONObject j = new JSONObject(text(FEED));
            if (j.getLong("versionCode") <= BuildConfig.VERSION_CODE) { file().delete(); set("none"); return; }
            if (!version.equals(j.getString("versionName"))) percent = 0;
            version = j.getString("versionName"); apk = j.getString("apk"); sha = j.optString("sha256"); size = j.optLong("size");
            if (!apk.startsWith("https://github.com/polemarxos/")) throw new Exception("odd address " + apk);
            if (whole()) set("ready");
            else if (!act.getSystemService(ConnectivityManager.class).isActiveNetworkMetered()) download();
            else set("new");
        });
    }

    private interface Job { void run() throws Exception; }
    private void run(Job j) {
        if (busy) return; busy = true;
        new Thread(() -> { try { j.run(); } catch (Exception e) { Log.w(TAG, "update", e); checked = 0; if (!version.isEmpty()) set("err"); } finally { busy = false; } }, "update").start();
    }
    private void set(String s) {
        state = s; Log.i(TAG, s + " " + version + " " + percent + "%");
        act.runOnUiThread(() -> ((MainActivity) act).tell(state()));
    }
    private File file() { return new File(act.getFilesDir(), "update.apk"); }

    private static HttpURLConnection open(String u) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(u).openConnection();
        c.setConnectTimeout(20000); c.setReadTimeout(30000); c.setRequestProperty("User-Agent", "LightsOut"); return c;
    }
    private static String text(String u) throws Exception {
        HttpURLConnection c = open(u); c.setUseCaches(false);
        try (InputStream in = c.getInputStream(); ByteArrayOutputStream o = new ByteArrayOutputStream()) {
            byte[] b = new byte[8192]; for (int n; (n = in.read(b)) > 0; ) o.write(b, 0, n); return o.toString("UTF-8");
        } finally { c.disconnect(); }
    }

    /** Downloads to a part file. A broken download goes on from where it stopped. */
    private void download() throws Exception {
        File part = new File(act.getFilesDir(), "update-" + version + ".part");
        File[] old = act.getFilesDir().listFiles((d, n) -> n.endsWith(".part") && !n.equals(part.getName())); if (old != null) for (File f : old) f.delete();
        file().delete(); set("load");
        for (int go = 0; ; go++) try {
            long have = part.length(); HttpURLConnection c = open(apk);
            if (have > 0) c.setRequestProperty("Range", "bytes=" + have + "-");
            int code = c.getResponseCode();
            if (code != 200 && code != 206) { part.delete(); throw new Exception("answer " + code); }
            boolean more = code == 206; if (!more) have = 0; long all = have + c.getContentLengthLong(); if (size <= 0) size = all;
            if (act.getFilesDir().getUsableSpace() < (all - have) + all + 50_000_000L) throw new Exception("not enough space");
            try (InputStream in = c.getInputStream(); OutputStream o = new FileOutputStream(part, more)) {
                byte[] b = new byte[1 << 16]; int last = -1;
                for (int n; (n = in.read(b)) > 0; ) { o.write(b, 0, n); have += n; int p = (int) (100 * have / Math.max(1, all)); if (p != last) { last = percent = p; if (p % 2 == 0) set("load"); } }
            } finally { c.disconnect(); }
            if (have < all) throw new Exception("cut at " + have);
            break;
        } catch (Exception e) { if (go >= 4) throw e; Thread.sleep(3000L << go); }
        if (!part.renameTo(file()) || !whole()) { file().delete(); part.delete(); throw new Exception("the file is not whole"); }
        set("ready");
    }

    /** The file is complete, of this app and newer than the running version. */
    private boolean whole() throws Exception {
        File f = file(); if (!f.exists()) return false;
        android.content.pm.PackageInfo p = act.getPackageManager().getPackageArchiveInfo(f.getPath(), 0);
        if (p == null || !act.getPackageName().equals(p.packageName) || !version.equals(p.versionName)) return false;
        if (sha.isEmpty()) return true;
        MessageDigest d = MessageDigest.getInstance("SHA-256");
        try (InputStream in = new FileInputStream(f)) { byte[] b = new byte[1 << 16]; for (int n; (n = in.read(b)) > 0; ) d.update(b, 0, n); }
        StringBuilder s = new StringBuilder(); for (byte b : d.digest()) s.append(String.format("%02x", b));
        return sha.equalsIgnoreCase(s.toString());
    }

    private boolean allowed() { return act.getPackageManager().canRequestPackageInstalls(); }
    private void install() throws Exception {
        if (!allowed()) {
            set("perm");
            act.startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + act.getPackageName()))); return;
        }
        set("work");
        PackageInstaller in = act.getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams p = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        p.setAppPackageName(act.getPackageName()); p.setSize(file().length());
        if (Build.VERSION.SDK_INT >= 31) p.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED);
        try (PackageInstaller.Session s = in.openSession(in.createSession(p))) {
            try (InputStream i = new FileInputStream(file()); OutputStream o = s.openWrite("game", 0, file().length())) { byte[] b = new byte[1 << 16]; for (int n; (n = i.read(b)) > 0; ) o.write(b, 0, n); s.fsync(o); }
            int flags = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0);
            s.commit(PendingIntent.getBroadcast(act, 1, new Intent(DONE).setPackage(act.getPackageName()), flags).getIntentSender());
        }
    }
}
