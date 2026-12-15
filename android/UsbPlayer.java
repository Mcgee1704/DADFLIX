package org.dadflix.tv;

import android.media.MediaPlayer;
import android.media.AudioAttributes;
import android.os.*;
import android.view.*;
import android.webkit.WebView;
import android.widget.FrameLayout;
import java.io.*;
import org.json.JSONObject;

/** Plays only files from the signed, currently visible USB catalogue.
 * The WebView draws controls and receives position changes, never the film frames. */
final class UsbPlayer implements SurfaceHolder.Callback {
 private final WebView web;
 private final SurfaceView screen;
 private final UsbArchive archive;
 private final Handler timer=new Handler(Looper.getMainLooper());
 private final boolean probe;
 private MediaPlayer player;
 private LocalFilm stream;
 // MediaExtractor on this TV cannot open exFAT descriptors. The app supplies
 // bytes from the validated file through Android's standard MediaDataSource API.
 private static final class LocalFilm extends android.media.MediaDataSource {
  final RandomAccessFile file;
  final long length;
  // Audio and video packets may be separated by more than one 512 KiB block.
  // Keep the last three aligned blocks so alternating reads do not evict each other.
  private static final int BLOCK=512*1024;
  private final byte[][] cache=new byte[3][];
  private final long[] origins={-1,-1,-1};
  LocalFilm(File source)throws IOException{
   file=new RandomAccessFile(source,"r");length=file.length();
  }
  @Override public long getSize(){return length;}
  @Override public synchronized int readAt(long at,byte[] buf,int off,int count)throws IOException{
   if(count==0)return 0;
   if(at<0||at>=length)return -1;
   long origin=at-at%BLOCK;
   int slot=0;
   while(slot<origins.length&&origins[slot]!=origin)slot++;
   if(slot==origins.length){
    slot--;
    origins[slot]=-1;
    if(cache[slot]==null)cache[slot]=new byte[BLOCK];
    file.seek(origin);
    file.readFully(cache[slot],0,(int)Math.min(BLOCK,length-origin));
   }
   byte[] block=cache[slot];
   for(int i=slot;i>0;i--){cache[i]=cache[i-1];origins[i]=origins[i-1];}
   cache[0]=block;origins[0]=origin;
   int begin=(int)(at-origin),size=(int)Math.min(length-at,Math.min(count,BLOCK-begin));
   System.arraycopy(block,begin,buf,off,size);
   return size;
  }
  @Override public synchronized void close()throws IOException{file.close();}
 }
 private int id,offset,seekMode;
 private boolean surface,prepared,want,waiting,playing,done;
 private float level;
 private long lastMeasure;
 UsbPlayer(FrameLayout frame,WebView web,UsbArchive archive,boolean probe){
  this.web=web;this.archive=archive;this.probe=probe;
  screen=new SurfaceView(frame.getContext());
  screen.setVisibility(View.GONE);
  screen.getHolder().addCallback(this);
  frame.addView(screen,0,new FrameLayout.LayoutParams(-1,-1,Gravity.CENTER));
 }
 private void resize(){
  int w=player.getVideoWidth(),h=player.getVideoHeight();
  if(w<=0||h<=0||web.getWidth()==0||web.getHeight()==0)return;
  double ratio=Math.min(web.getWidth()/(double)w,web.getHeight()/(double)h);
  screen.setLayoutParams(new FrameLayout.LayoutParams((int)Math.round(w*ratio),(int)Math.round(h*ratio),Gravity.CENTER));
 }
 public void surfaceCreated(SurfaceHolder h){
  surface=true;
  if(player!=null)try{player.setDisplay(h);run();}catch(Exception e){failure();}
 }
 public void surfaceChanged(SurfaceHolder holder,int format,int width,int height){}
 public void surfaceDestroyed(SurfaceHolder holder){surface=false;if(player!=null)stop();}
 void stop(){
  timer.removeCallbacksAndMessages(null);
  MediaPlayer old=player;player=null;prepared=playing=waiting=want=done=false;
  if(old!=null)old.release();
  if(stream!=null)try{stream.close();}catch(IOException ignored){}finally{stream=null;}
  screen.setKeepScreenOn(false);screen.setVisibility(View.GONE);
 }
 private void failure(){
  if(player==null)return;
  send("error");stop();
 }
 private void send(String event){
  int position=0,duration=0,w=0,h=0;
  if(prepared&&!event.equals("error")){
   position=player.getCurrentPosition();duration=player.getDuration();
   w=player.getVideoWidth();h=player.getVideoHeight();
  }
  web.evaluateJavascript("window.dadflixState&&window.dadflixState("+id+",'"+event+"',"+position+","+duration+","+w+","+h+")",null);
 }
 private final Runnable tick=new Runnable(){
  public void run(){
   if(player==null||!prepared||!playing)return;
   try{
    if(!waiting)send("time");
    long now=SystemClock.elapsedRealtime();
    if(probe&&Build.VERSION.SDK_INT>=26&&now-lastMeasure>=2400){
     lastMeasure=now;
     PersistableBundle m=player.getMetrics();
     if(m!=null)android.util.Log.i("DADFLIX","Direkt "+id+" "+now+" "+player.getCurrentPosition()+" "+m.get(MediaPlayer.MetricsConstants.FRAMES)+" "+m.get(MediaPlayer.MetricsConstants.FRAMES_DROPPED)+" "+m.get(MediaPlayer.MetricsConstants.CODEC_VIDEO));
    }
    timer.postDelayed(this,360);
   }catch(Exception e){failure();}
  }
 };
 private void run(){
  if(!prepared||!surface||waiting||player==null)return;
  if(want&&!playing){
   player.start();playing=true;done=false;screen.setKeepScreenOn(true);
   send("playing");timer.removeCallbacks(tick);timer.postDelayed(tick,250);
  }else if(!want&&playing){
   player.pause();playing=false;screen.setKeepScreenOn(false);
   timer.removeCallbacks(tick);send("pause");
  }
 }
 // Resume at or before the saved point. A remote skip targets the nearest
 // keyframe. Chapters, audio switches and explicit annotations remain precise.
 private final Runnable startAfterSeek=()->{
  if(player==null||!prepared||!waiting)return;
  try{waiting=false;send("seeked");run();}catch(Exception e){failure();}
 };
 private void seek(int ms,int mode){
  timer.removeCallbacks(startAfterSeek);
  offset=Math.max(ms,0);seekMode=mode;if(!prepared)return;
  offset=Math.min(offset,Math.max(0,player.getDuration()-1));waiting=true;done=false;
  if(Build.VERSION.SDK_INT>=26)player.seekTo(offset,mode);
  else player.seekTo(offset);
 }
 private void volume(double n){
  level=probe?0:(float)Math.min(1,Math.max(0,n));
  if(player!=null)player.setVolume(level,level);
 }
 private void open(File file,JSONObject data) throws Exception {
  stop();id=data.getInt("id");want=data.getBoolean("go");offset=data.getInt("ms");
  seekMode=data.optBoolean("resuming")?MediaPlayer.SEEK_PREVIOUS_SYNC:MediaPlayer.SEEK_CLOSEST;
  MediaPlayer p=player=new MediaPlayer();
  p.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MOVIE).build());
  stream=new LocalFilm(file);p.setDataSource(stream);
  volume(data.getDouble("volume"));
  p.setOnPreparedListener(mp->{
   if(mp!=player)return;
   try{
    prepared=true;resize();send("ready");
    // Prepare the first frame while the clock is paused, including at time zero.
    if(offset>0||Build.VERSION.SDK_INT>=26)seek(offset,seekMode);else run();
   }catch(Exception e){failure();}
  });
  p.setOnVideoSizeChangedListener((mp,w,h)->{if(mp==player&&prepared)resize();});
  p.setOnSeekCompleteListener(mp->{
   if(mp!=player)return;
   timer.removeCallbacks(startAfterSeek);
   if(!playing&&want&&Build.VERSION.SDK_INT>=26)timer.postDelayed(startAfterSeek,340);
   else startAfterSeek.run();
  });
  p.setOnCompletionListener(mp->{
   if(mp!=player||done)return;
   playing=want=false;done=true;screen.setKeepScreenOn(false);timer.removeCallbacks(tick);send("ended");
  });
  p.setOnErrorListener((mp,what,extra)->{
   if(mp==player){android.util.Log.w("DADFLIX","Decoder "+what+" "+extra);failure();}
   return true;
  });
  screen.setVisibility(View.VISIBLE);
  if(surface)p.setDisplay(screen.getHolder());
  p.prepareAsync();
  timer.postDelayed(()->{if(player==p&&(!prepared||waiting&&!playing))failure();},12000);
 }
 boolean command(String raw){
  if(raw==null||raw.length()>1024)return false;
  try{
   JSONObject data=new JSONObject(raw);String action=data.getString("action");
   if("open".equals(action)){
    File file=archive.playable(data.getString("src"));
    if(file==null)return false;
    open(file,data);return true;
   }
   if(player==null||data.getInt("id")!=id)return false;
   switch(action){
    case "stop":stop();break;
    case "play":want=true;if(done)seek(0,MediaPlayer.SEEK_CLOSEST_SYNC);run();break;
    case "pause":want=false;run();break;
    case "seek":seek(data.getInt("ms"),data.optBoolean("coarse")?MediaPlayer.SEEK_CLOSEST_SYNC:MediaPlayer.SEEK_CLOSEST);break;
    case "level":volume(data.getDouble("volume"));break;
    default:return false;
   }
   return true;
  }catch(Exception e){failure();return false;}
 }
}
