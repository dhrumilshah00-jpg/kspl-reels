import subprocess
# D6 Vivobook: HeyGen speech allowance used up (Dec) -> music-led reel; reused Reyansh CTA line from d5 (vo_d5.wav 28.35s->end) as cta.wav
K='/mnt/user-data/uploads/Downloads/KSPL_Reels_Kit'
T=31.2
cuts=[1.6,2.8,6.3,9.8,13.3,16.6,20.0,22.6]
cards=[1.6,4.3,7.8,11.3,14.8,18.1,21.2,24.8]
ev=[('sfx/boom.mp3',0.0,0.9)]+[('sfx/whoosh.mp3',c-0.12,0.5) for c in cuts]+[('sfx/subhit.mp3',c,0.65) for c in cards]+[('sfx/pop.mp3',t,0.7) for t in (22.6,23.15,23.75)]+[('sfx/riser.mp3',19.0,0.3),('audio/kspl_sting.m4a',27.2,1.0)]
ins=['-i','visual.mp4','-i','cta.wav','-i',K+'/template/music.wav']
fl=['[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.1,adelay=24900|24900[vo]',
    '[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:27.6,volume=0.42,afade=t=in:st=0:d=0.2,volume=enable=\'gte(t,24.8)\':volume=0.45,afade=t=out:st=26.6:d=1.0[mu]']
L=['[vo]','[mu]']
for k,(f,t,v) in enumerate(ev,start=3):
    ins+=['-i',K+'/'+f];ms=int(max(t,0)*1000)
    fl.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]');L.append(f'[s{k}]')
fl.append(''.join(L)+f'amix=inputs={len(L)}:normalize=0:duration=longest,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[a]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-t',str(T),'-c:v','libx264','-preset','medium','-b:v','3300k','-maxrate','3800k','-bufsize','8000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','KSPL_ASUS_Vivobook_Course.mp4'],check=True)
