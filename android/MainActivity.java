package org.dadflix.tv;

import android.app.Activity;
import android.os.*;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import android.graphics.Color;
import android.Manifest;
import android.content.pm.PackageManager;
import java.io.ByteArrayInputStream;

public class MainActivity extends Activity {
 private static final String ORIGIN="https://dadflix.invalid/";
 private WebView web;
 private UsbPlayer player;

 @Override protected void onCreate(Bundle b){
  super.onCreate(b);
  if(Build.VERSION.SDK_INT<=28&&checkSelfPermission(Manifest.permission.READ_EXTERNAL_STORAGE)!=PackageManager.PERMISSION_GRANTED)
   requestPermissions(new String[]{Manifest.permission.READ_EXTERNAL_STORAGE},1);
  else open();
 }
 @Override public void onRequestPermissionsResult(int code,String[] names,int[] results){
  if(code==1)open();
 }
 private void open(){
  final UsbArchive archive;
  try{archive=new UsbArchive(getAssets());}
  catch(Exception unavailable){
   TextView error=new TextView(this);
   error.setGravity(Gravity.CENTER);error.setTextSize(23);
   error.setText("DADFLIX\nSignierten USB-Speicher und Leserecht prüfen.\nDanach die App erneut öffnen.");
   setContentView(error);return;
  }
  FrameLayout frame=new FrameLayout(this);
  frame.setBackgroundColor(Color.BLACK);
  web=new WebView(this);web.setBackgroundColor(Color.TRANSPARENT);
  player=new UsbPlayer(frame,web,archive,false);
  frame.addView(web);setContentView(frame);
  WebSettings cfg=web.getSettings();
  cfg.setAllowFileAccess(false);cfg.setAllowContentAccess(false);
  cfg.setDomStorageEnabled(true);cfg.setJavaScriptEnabled(true);
  web.setWebViewClient(new WebViewClient(){
   @Override public boolean shouldOverrideUrlLoading(WebView w,String url){return true;}
   @Override public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
    String address=r.getUrl().toString();
    if(address.startsWith(ORIGIN))try{return archive.route(address.substring(ORIGIN.length()));}catch(Exception ignored){}
    return new WebResourceResponse("text/plain","UTF-8",404,"Not found",null,new ByteArrayInputStream(new byte[0]));
   }
  });
  web.setWebChromeClient(new WebChromeClient(){
   @Override public boolean onJsPrompt(WebView w,String url,String name,String value,JsPromptResult out){
    if((ORIGIN+"index.html").equals(url)&&"dadflix-video".equals(name)&&hasWindowFocus())
     out.confirm(player.command(value)?"1":"0");
    else out.cancel();
    return true;
   }
  });
  web.loadUrl(ORIGIN+"index.html");web.requestFocus();
 }
 @Override public void onBackPressed(){
  if(web==null){finish();return;}
  web.evaluateJavascript("window.dadflixBack && window.dadflixBack()",v->{if(!"true".equals(v))finish();});
 }
 @Override protected void onPause(){
  if(player!=null)player.stop();
  if(web!=null){web.evaluateJavascript("window.dadflixBack && window.dadflixBack()",null);web.onPause();}
  super.onPause();
 }
 @Override protected void onResume(){super.onResume();if(web!=null)web.onResume();}
 @Override protected void onDestroy(){if(player!=null)player.stop();if(web!=null)web.destroy();super.onDestroy();}
}
