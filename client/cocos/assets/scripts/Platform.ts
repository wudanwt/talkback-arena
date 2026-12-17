declare const wx:any;
export type Recorded={blob?:Blob;path?:string;mime:string};
export interface PlatformAdapter {
 name:string; copyReport(text:string):Promise<void>; play(url:string,onPlaying:()=>void):Promise<void>; stopPlayback():void; record():Promise<void>; stop():Promise<Recorded>; cancel():void;
 post<T>(url:string,data:unknown):Promise<T>; upload<T>(url:string,recorded:Recorded):Promise<T>;
}
function decode<T>(status:number,data:any):T{if(status<200||status>=300)throw Error('HTTP '+status);return typeof data==='string'?JSON.parse(data):data;}
class BrowserAdapter implements PlatformAdapter {
 async copyReport(text:string){if(!navigator.clipboard?.writeText)throw Error('此环境不支持复制，请手动选择战报文字');await navigator.clipboard.writeText(text);}
 private audio:HTMLAudioElement|null=null;private finishAudio:(()=>void)|null=null;private recordEpoch=0;private pendingStop:((e:Error)=>void)|null=null;
 play(url:string,onPlaying:()=>void):Promise<void>{this.stopPlayback();return new Promise((resolve,reject)=>{const a=new Audio();this.audio=a;let done=false;const timer=setTimeout(()=>finish(Error('语音播放超时')),45000);const finish=(err?:Error)=>{if(done)return;done=true;clearTimeout(timer);a.onplaying=a.onended=a.onerror=null;a.pause();a.removeAttribute('src');a.load();if(this.audio===a){this.audio=null;this.finishAudio=null;}err?reject(err):resolve();};this.finishAudio=()=>finish();let notified=false;a.onplaying=()=>{if(!done&&!notified){notified=true;onPlaying();}};a.onended=()=>finish();a.onerror=()=>finish(Error('语音加载失败'));a.src=url;a.play().catch(()=>finish(Error('无法自动播放，请点击重听')));});}
 stopPlayback(){this.finishAudio?.();}

 name='H5';private stream:MediaStream|null=null;private recorder:MediaRecorder|null=null;private chunks:Blob[]=[];
 async record(){if(!navigator.mediaDevices?.getUserMedia||typeof MediaRecorder==='undefined')throw Error('当前环境不支持录音，请用文字');const epoch=++this.recordEpoch;const stream=await navigator.mediaDevices.getUserMedia({audio:true});if(epoch!==this.recordEpoch){stream.getTracks().forEach(t=>t.stop());throw Error('录音取消');}this.stream=stream;try{this.recorder=new MediaRecorder(this.stream);this.chunks=[];this.recorder.ondataavailable=e=>{if(e.data.size)this.chunks.push(e.data);};this.recorder.start();}catch(e){this.cancel();throw e;}}
 stop(){return new Promise<Recorded>((ok,fail)=>{const r=this.recorder;if(!r||r.state==='inactive'){fail(Error('未录音'));return;}this.pendingStop=fail;r.onstop=()=>{this.pendingStop=null;const mime=r.mimeType||'audio/webm';const blob=new Blob(this.chunks,{type:mime});this.cancel();ok({blob,mime});};r.onerror=()=>{this.pendingStop=null;this.cancel();fail(Error('录音中断'));};try{r.stop();}catch(e){this.pendingStop=null;this.cancel();fail(e);}});}
 cancel(){this.recordEpoch++;const pending=this.pendingStop;this.pendingStop=null;pending?.(Error('录音取消'));if(this.recorder){this.recorder.onstop=null;this.recorder.onerror=null;}if(this.recorder&&this.recorder.state!=='inactive'){this.recorder.onstop=null;this.recorder.stop();}this.stream?.getTracks().forEach(t=>t.stop());this.recorder=null;this.stream=null;this.chunks=[];}
 async post<T>(url:string,data:unknown){const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});return decode<T>(r.status,await r.text());}
 async upload<T>(url:string,a:Recorded){if(!a.blob)throw Error('无音频');const d=new FormData();d.append('file',a.blob,a.mime.includes('mp4')?'voice.m4a':a.mime.includes('ogg')?'voice.ogg':'voice.webm');const r=await fetch(url,{method:'POST',body:d});return decode<T>(r.status,await r.text());}
}
class WechatAdapter implements PlatformAdapter {
 copyReport(text:string){return new Promise<void>((resolve,reject)=>wx.setClipboardData({data:text,success:()=>resolve(),fail:reject}));}
 private finishAudio:(()=>void)|null=null;
 play(url:string,onPlaying:()=>void):Promise<void>{this.stopPlayback();return new Promise((resolve,reject)=>{const a=wx.createInnerAudioContext();let done=false;const timer=setTimeout(()=>finish(Error('语音播放超时')),45000);const finish=(err?:Error)=>{if(done)return;done=true;clearTimeout(timer);this.finishAudio=null;a.destroy();err?reject(err):resolve();};this.finishAudio=()=>finish();let notified=false;a.onPlay(()=>{if(!done&&!notified){notified=true;onPlaying();}});a.onEnded(()=>finish());a.onError(()=>finish(Error('语音播放失败')));a.src=url;a.play();});}
 stopPlayback(){this.finishAudio?.();}

 name='微信小游戏';private mgr=wx.getRecorderManager();private started=false;private cancelled=false;private pending?:{ok:(a:Recorded)=>void;fail:(e:Error)=>void};private startWait?:{ok:()=>void;fail:(e:Error)=>void};
 constructor(){this.mgr.onStart(()=>{if(this.cancelled){this.mgr.stop();return;}this.started=true;this.startWait?.ok();this.startWait=undefined;});this.mgr.onStop((r:any)=>{this.started=false;const p=this.pending;this.pending=undefined;p?.ok({path:r.tempFilePath,mime:'audio/mpeg'});});this.mgr.onError((e:any)=>{const err=Error(e.errMsg||'录音错误');this.started=false;this.startWait?.fail(err);this.pending?.fail(err);this.startWait=undefined;this.pending=undefined;});}
 record(){return new Promise<void>((ok,fail)=>{this.cancelled=false;this.startWait={ok,fail};this.mgr.start({duration:45000,sampleRate:16000,numberOfChannels:1,format:'mp3'});});}
 stop(){return new Promise<Recorded>((ok,fail)=>{if(!this.started){fail(Error('录音已结束或未启动'));return;}this.pending={ok,fail};this.mgr.stop();});}
 cancel(){this.cancelled=true;this.startWait?.fail(Error('录音取消'));this.pending?.fail(Error('录音取消'));this.startWait=undefined;this.pending=undefined;if(this.started)this.mgr.stop();this.started=false;}
 post<T>(url:string,data:unknown){return new Promise<T>((ok,fail)=>wx.request({url,method:'POST',data,timeout:45000,header:{'content-type':'application/json'},success:(r:any)=>{try{ok(decode<T>(r.statusCode,r.data));}catch(e){fail(e);}},fail}));}
 upload<T>(url:string,a:Recorded){return new Promise<T>((ok,fail)=>wx.uploadFile({url,filePath:a.path,name:'file',timeout:30000,success:(r:any)=>{try{ok(decode<T>(r.statusCode,r.data));}catch(e){fail(e);}},fail}));}
}
class TextAdapter implements PlatformAdapter {
 name='文字兼容模式';async copyReport(_text:string){throw Error('此平台请手动复制战报');}async play(_url:string,_onPlaying:()=>void){throw Error('此平台暂不支持语音播放');}stopPlayback(){}async record(){throw Error('此平台录音适配待实现');}async stop():Promise<Recorded>{throw Error('无录音');}cancel(){}async post<T>(url:string,data:unknown){return new Promise<T>((ok,fail)=>{const r=new XMLHttpRequest();r.open('POST',url);r.setRequestHeader('Content-Type','application/json');r.timeout=45000;r.onload=()=>{try{ok(decode<T>(r.status,r.responseText));}catch(e){fail(e);}};r.onerror=()=>fail(Error('网络失败'));r.ontimeout=()=>fail(Error('请求超时'));r.send(JSON.stringify(data));});}async upload<T>():Promise<T>{throw Error('录音上传暂不支持');}
}
export function platform():PlatformAdapter {
 if(typeof wx!=='undefined'&&typeof wx.getRecorderManager==='function')return new WechatAdapter();
 if(typeof navigator!=='undefined'&&typeof Audio!=='undefined')return new BrowserAdapter();
 return new TextAdapter();
}
