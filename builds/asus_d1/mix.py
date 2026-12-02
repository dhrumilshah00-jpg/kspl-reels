import subprocess
K='/mnt/user-data/uploads/Downloads/KSPL_Reels_Kit'
cuts=[1.45,2.9,4.5,8.1,15.25,18.1,20.2]
cards=[6.0,10.1,16.2,22.9,25.0]
ev=[('sfx/boom.mp3',0.0,0.8)]+[('sfx/whoosh.mp3',c-0.12,0.45) for c in cuts]+[('sfx/subhit.mp3',c,0.6) for c in cards]+[('sfx/pop.mp3',t,0.6) for t in (12.71,13.44,14.29)]+[('sfx/riser.mp3',21.4,0.35),('audio/kspl_sting.m4a',27.8,1.0)]
ins=['-i','visual.mp4','-i','vo.wav','-stream_loop','-1','-i',K+'/template/music.wav']
fl=['[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0[vo]',
    '[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:27.8,volume=0.14,afade=t=out:st=26.8:d=1.0[mu]']
L=['[vo]','[mu]']
for k,(f,t,v) in enumerate(ev,start=3):
    ins+=['-i',K+'/'+f];ms=int(max(t,0)*1000)
    fl.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]');L.append(f'[s{k}]')
fl.append(''.join(L)+f'amix=inputs={len(L)}:normalize=0:duration=longest,atrim=0:31.6,loudnorm=I=-14:TP=-1.5,aresample=48000[a]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-t','31.6','-c:v','libx264','-preset','medium','-b:v','3500k','-maxrate','4000k','-bufsize','8000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','KSPL_ASUS_TUF_T500_Desktop.mp4'],check=True)
