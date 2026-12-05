package com.wordladder.app;

import android.app.Activity;
import android.app.Dialog;
import android.content.DialogInterface;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.content.res.AssetFileDescriptor;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.media.PlaybackParams;
import android.os.Build;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.text.Html;
import android.text.method.LinkMovementMethod;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.Locale;

public class MainActivity extends Activity {
    private WebView web;
    private SharedPreferences sp;
    private TextToSpeech tts;
    private MediaPlayer mp;

    private static final String PRIVACY_URL = "https://word-ladder-8mf.pages.dev/privacy.html";
    private static final String CONTACT_MAIL = "304507849@qq.com";
    private static final int BRAND = 0xFF12B886;

    private int dp(float v) {
        return (int) (getResources().getDisplayMetrics().density * v + 0.5f);
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        sp = getSharedPreferences("wl", MODE_PRIVATE);

        tts = new TextToSpeech(this, new TextToSpeech.OnInitListener() {
            public void onInit(int status) {
                if (status == TextToSpeech.SUCCESS) {
                    tts.setLanguage(Locale.US);
                    tts.setSpeechRate(0.9f);
                }
            }
        });

        if (sp.getBoolean("privacy_agreed", false)) {
            startApp();
        } else {
            showPrivacyDialog();
        }
    }

    /** 首次启动的隐私政策弹窗（自定义样式） */
    private void showPrivacyDialog() {
        final Dialog d = new Dialog(this);
        d.requestWindowFeature(Window.FEATURE_NO_TITLE);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        GradientDrawable card = new GradientDrawable();
        card.setColor(Color.WHITE);
        card.setCornerRadius(dp(20));
        root.setBackground(card);
        root.setPadding(dp(22), dp(20), dp(22), dp(16));

        TextView title = new TextView(this);
        title.setText("欢迎使用 词阶");
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 19);
        title.setTextColor(0xFF16281F);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        root.addView(title);

        TextView sub = new TextView(this);
        sub.setText("隐私政策与用户协议");
        sub.setTextSize(TypedValue.COMPLEX_UNIT_SP, 12);
        sub.setTextColor(0xFF9AA5A0);
        sub.setPadding(0, dp(4), 0, dp(10));
        root.addView(sub);

        View line = new View(this);
        line.setBackgroundColor(0xFFEEF0EE);
        LinearLayout.LayoutParams lpLine = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(1));
        lpLine.bottomMargin = dp(12);
        root.addView(line, lpLine);

        String html = "本应用为英语词汇学习工具，<b>不要求注册登录</b>，"
                + "不收集手机号、姓名、位置、通讯录、相册、设备标识码等任何个人信息。<br><br>"
                + "您的学习记录（已学单词、打卡天数、等级与徽章）<b>仅保存在本机</b>，"
                + "不会上传到服务器，卸载应用即删除。<br><br>"
                + "发音音频按需从官方站点加载，<b>请求中不含任何个人信息</b>；"
                + "断网时自动改用系统语音，学习不受影响。<br><br>"
                + "请您阅读并同意下述条款：<br>"
                + "<a href=\"" + PRIVACY_URL + "\">《词阶隐私政策与用户协议》</a><br><br>"
                + "如有疑问或建议，请联系：" + CONTACT_MAIL;

        TextView body = new TextView(this);
        body.setText(Html.fromHtml(html));
        body.setMovementMethod(LinkMovementMethod.getInstance());
        body.setLinkTextColor(BRAND);
        body.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13.5f);
        body.setTextColor(0xFF3C4642);
        body.setLineSpacing(dp(4), 1f);

        ScrollView sc = new ScrollView(this);
        sc.setVerticalScrollBarEnabled(false);
        sc.addView(body, new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        LinearLayout.LayoutParams lpSc = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f);
        root.addView(sc, lpSc);

        LinearLayout btns = new LinearLayout(this);
        btns.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams lpBtns = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lpBtns.topMargin = dp(18);
        root.addView(btns, lpBtns);

        TextView deny = new TextView(this);
        deny.setText("不同意");
        deny.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15);
        deny.setTextColor(0xFF6B7280);
        deny.setGravity(Gravity.CENTER);
        deny.setPadding(0, dp(13), 0, dp(13));
        GradientDrawable denyBg = new GradientDrawable();
        denyBg.setColor(0xFFF3F4F2);
        denyBg.setCornerRadius(dp(13));
        deny.setBackground(denyBg);
        LinearLayout.LayoutParams lpDeny = new LinearLayout.LayoutParams(0,
                ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        lpDeny.rightMargin = dp(10);
        btns.addView(deny, lpDeny);

        TextView agree = new TextView(this);
        agree.setText("同意并继续");
        agree.setTextSize(TypedValue.COMPLEX_UNIT_SP, 15);
        agree.setTextColor(Color.WHITE);
        agree.setTypeface(Typeface.DEFAULT_BOLD);
        agree.setGravity(Gravity.CENTER);
        agree.setPadding(0, dp(13), 0, dp(13));
        GradientDrawable agreeBg = new GradientDrawable(
                GradientDrawable.Orientation.LEFT_RIGHT,
                new int[]{0xFF1FC98F, BRAND});
        agreeBg.setCornerRadius(dp(13));
        agree.setBackground(agreeBg);
        btns.addView(agree, new LinearLayout.LayoutParams(0,
                ViewGroup.LayoutParams.WRAP_CONTENT, 1.35f));

        agree.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                sp.edit().putBoolean("privacy_agreed", true).apply();
                d.dismiss();
                startApp();
            }
        });
        deny.setOnClickListener(new View.OnClickListener() {
            public void onClick(View v) {
                sp.edit().putBoolean("privacy_agreed", false).apply();
                d.dismiss();
                finish();
            }
        });
        d.setOnCancelListener(new DialogInterface.OnCancelListener() {
            public void onCancel(DialogInterface dialog) {
                finish();
            }
        });

        d.setContentView(root);
        d.setCancelable(false);
        Window w = d.getWindow();
        if (w != null) {
            w.setBackgroundDrawableResource(android.R.color.transparent);
            w.addFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND);
            WindowManager.LayoutParams p = w.getAttributes();
            p.dimAmount = 0.45f;
            w.setAttributes(p);
            int width = getResources().getDisplayMetrics().widthPixels - dp(44);
            if (width > dp(420)) width = dp(420);
            w.setLayout(width, WindowManager.LayoutParams.WRAP_CONTENT);
        }
        d.show();
    }

    private void startApp() {
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowContentAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setTextZoom(100);
        web.setWebViewClient(new WebViewClient());
        web.addJavascriptInterface(new TTSBridge(), "NativeTTS");
        web.addJavascriptInterface(new AudioBridge(), "NativeAudio");
        web.loadUrl("file:///android_asset/index.html");
        setContentView(web, new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
    }


    /** 原生音频播放：在线真人录音与内置音频都用 MediaPlayer，倍速走 PlaybackParams（保留音高） */
    private class AudioBridge {
        @JavascriptInterface
        public boolean playAsset(String path, float speed, int seq) {
            try {
                AssetFileDescriptor afd = getAssets().openFd(path);
                releaseMp();
                mp = new MediaPlayer();
                applyAttr(mp);
                mp.setDataSource(afd.getFileDescriptor(), afd.getStartOffset(), afd.getLength());
                afd.close();
                prepareAndStart(speed, seq);
                return true;
            } catch (Throwable e) {
                releaseMp();
                return false;
            }
        }

        @JavascriptInterface
        public boolean playUrl(String url, float speed, int seq) {
            try {
                releaseMp();
                mp = new MediaPlayer();
                applyAttr(mp);
                mp.setDataSource(url);
                prepareAndStart(speed, seq);
                return true;
            } catch (Throwable e) {
                releaseMp();
                return false;
            }
        }

        @JavascriptInterface
        public void stop() {
            releaseMp();
        }
    }

    private void applyAttr(MediaPlayer p) {
        if (Build.VERSION.SDK_INT >= 21) {
            AudioAttributes a = new AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build();
            p.setAudioAttributes(a);
        }
    }

    private void prepareAndStart(final float speed, final int seq) {
        final MediaPlayer p = mp;
        p.setOnPreparedListener(new MediaPlayer.OnPreparedListener() {
            public void onPrepared(MediaPlayer m) {
                try {
                    m.start();
                    if (Build.VERSION.SDK_INT >= 23) {
                        PlaybackParams pp = m.getPlaybackParams();
                        pp.setPitch(1f);
                        pp.setSpeed(Math.max(0.3f, Math.min(1.6f, speed)));
                        m.setPlaybackParams(pp);
                    }
                } catch (Throwable e) {
                    nativeAudioFail(seq);
                }
            }
        });
        p.setOnErrorListener(new MediaPlayer.OnErrorListener() {
            public boolean onError(MediaPlayer m, int what, int extra) {
                nativeAudioFail(seq);
                return true;
            }
        });
        p.setOnCompletionListener(new MediaPlayer.OnCompletionListener() {
            public void onCompletion(MediaPlayer m) {
                releaseMp();
            }
        });
        p.prepareAsync();
    }

    private void nativeAudioFail(int seq) {
        releaseMp();
        if (web != null) {
            try {
                web.evaluateJavascript("window.__wlAudioFail&&window.__wlAudioFail(" + seq + ")", null);
            } catch (Throwable e) {
            }
        }
    }

    private void releaseMp() {
        try {
            if (mp != null) {
                mp.reset();
                mp.release();
            }
        } catch (Throwable e) {
        }
        mp = null;
    }

    /** 供网页调用的系统语音桥接，用于整句例句朗读 */
    private class TTSBridge {
        @JavascriptInterface
        public boolean speak(String text, String accent, float rate) {
            if (tts == null || text == null || text.trim().length() == 0) return false;
            try {
                tts.setLanguage("us".equals(accent) ? Locale.US : Locale.UK);
                tts.setSpeechRate(Math.max(0.3f, Math.min(1.6f, rate)));
                tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, "wl");
                return true;
            } catch (Throwable e) {
                return false;
            }
        }

        @JavascriptInterface
        public void stop() {
            try {
                if (tts != null) tts.stop();
            } catch (Throwable e) {
            }
        }

        @JavascriptInterface
        public boolean available() {
            return tts != null;
        }
    }

    @Override
    protected void onDestroy() {
        releaseMp();
        try {
            if (tts != null) {
                tts.stop();
                tts.shutdown();
            }
        } catch (Throwable e) {
        }
        super.onDestroy();
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK && web != null && web.canGoBack()) {
            web.goBack();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }
}
