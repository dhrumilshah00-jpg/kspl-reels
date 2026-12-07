import subprocess
K='/mnt/user-data/uploads/Downloads/KSPL_Reels_Kit'
T=34.4
cuts=[1.5,2.7,4.45,7.8,12.5,16.0,17.7,21.7,23.9,26.0]
cards=[1.5,6.1,9.3,14.0,20.2,25.0,28.25]
ev=[('sfx/boom.mp3',0.0,0.8)]+[('sfx/whoosh.mp3',c-0.12,0.45) for c in cuts]+[('sfx/subhit.mp3',c,0.6) for c in cards]+[('sfx/pop.mp3',t,0.6) for t in (26.0,26.55,27.15)]+[('sfx/riser.mp3',29.4,0.3),('audio/kspl_sting.m4a',30.6,1.0)]
ins=['-i','visual.mp4','-i','vo.wav','-i',K+'/template/music.wav']
fl=['[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0[vo]',
    '[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:30.8,volume=0.14,afade=t=in:st=0:d=0.3,afade=t=out:st=29.8:d=1.0[mu]']
L=['[vo]','[mu]']
for k,(f,t,v) in enumerate(ev,start=3):
    ins+=['-i',K+'/'+f];ms=int(max(t,0)*1000)
    fl.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]');L.append(f'[s{k}]')
fl.append(''.join(L)+f'amix=inputs={len(L)}:normalize=0:duration=longest,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[a]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-t',str(T),'-c:v','libx264','-preset','medium','-b:v','3300k','-maxrate','3800k','-bufsize','8000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','KSPL_ASUS_TUF_3050_vs_4050.mp4'],check=True)
