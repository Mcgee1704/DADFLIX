package org.dadflix.tv;

import android.content.res.AssetManager;
import android.webkit.WebResourceResponse;
import java.io.*;
import java.util.*;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import org.json.*;

/** One signed family export, read-only. Movie bodies are verified on the PC before signing. */
final class UsbArchive {
 private final AssetManager assets;
 private final Map<String,File> allowed=new HashMap<>();
 private final Map<String,Long> sizes=new HashMap<>();
 private byte[] catalog;

 private static byte[] read(InputStream input,int limit) throws IOException {
  try(InputStream f=input;ByteArrayOutputStream out=new ByteArrayOutputStream()){
   byte[] buf=new byte[8192];
   for(int n;(n=f.read(buf))!=-1;){
    if(out.size()+n>limit)throw new IOException();
    out.write(buf,0,n);
   }
   return out.toByteArray();
  }
 }
 private static File checked(File root,String name)throws IOException{
  File file=new File(root,name);
  if(!file.getCanonicalFile().equals(file)||!file.isFile())throw new IOException();
  return file;
 }
 UsbArchive(AssetManager assets) throws Exception {
  this.assets=assets;
  PublicKey key=KeyFactory.getInstance("RSA").generatePublic(
    new X509EncodedKeySpec(read(assets.open("family.der"),2048)));
  File[] drives=new File("/storage").listFiles();
  if(drives!=null)for(File drive:drives){
   File root=new File(drive,"DADFLIX");
   if(!root.isDirectory()||!root.getCanonicalFile().equals(root))continue;
   try{
    byte[] data=read(new FileInputStream(checked(root,"catalog.json")),4*1024*1024);
    Signature verifier=Signature.getInstance("SHA256withRSA");
    verifier.initVerify(key);verifier.update(data);
    if(!verifier.verify(read(new FileInputStream(checked(root,"catalog.sig")),2048)))continue;
    JSONObject index=new JSONObject(new String(data,"UTF-8"));
    if(index.getInt("version")!=1)continue;
    JSONArray titles=index.getJSONArray("titles");
    for(int i=0;i<titles.length();i++){
     JSONObject row=titles.getJSONObject(i);
     String id=row.getString("id");
     if(!id.matches("[a-z0-9][a-z0-9_-]{0,47}")||sizes.containsKey(id+".mp4"))throw new IOException();
     File movie=checked(root,id+".mp4");
     if(movie.length()!=row.getLong("size"))throw new IOException();
     sizes.put(id+".mp4",movie.length());allowed.put(id+".mp4",movie);
     allowed.put(id+".jpg",checked(root,id+".jpg"));
    }
    catalog=data;return;
   }catch(Exception invalid){sizes.clear();allowed.clear();}
  }
  throw new IOException("No signed archive");
 }
 File playable(String name)throws IOException{
  File f=allowed.get(name);
  if(!sizes.containsKey(name)||f==null||!f.getCanonicalFile().equals(f)||f.length()!=sizes.get(name))return null;
  return f;
 }
 WebResourceResponse route(String name)throws Exception{
  String mime;InputStream data;
  if("catalog.json".equals(name)){
   data=new ByteArrayInputStream(catalog);mime="application/json";
  }else if(allowed.containsKey(name)&&name.endsWith(".jpg")){
   File f=allowed.get(name);
   data=new FileInputStream(checked(f.getParentFile(),name));mime="image/jpeg";
  }else{
   switch(name){
    case "saison.js":case "app.js":mime="text/javascript";break;
    case "index.html":mime="text/html";break;
    case "style.css":mime="text/css";break;
    case "wordmark.svg":mime="image/svg+xml";break;
    default:throw new IOException();
   }
   data=assets.open("web/"+name);
  }
  return new WebResourceResponse(mime,mime.equals("image/jpeg")?null:"UTF-8",data);
 }
}
