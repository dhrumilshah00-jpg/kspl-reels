import subprocess
# D8 TUF 'Pehla gaming laptop? Sabse badi GALTI?': HeyGen speech 402 (free allowance, resets 31 Dec) -> reused real Reyansh TUF lines from d5_tuf/vo_d5.wav, re-ordered (src->place):
# 24.20-26.10@0.15, 26.08-28.40@2.25, 8.00-12.55@4.8, 12.70-17.70@9.5, 17.85-24.10@16.2, 28.50-33.60@22.7
K='/mnt/user-data/uploads/Downloads/KSPL_Reels_Kit'
V=K+'/asus_campaign/d5_tuf/vo_d5.wav'
T=31.6
P=[(24.20,26.10,0.15),(26.08,28.40,2.25),(8.00,12.55,4.8),(12.70,17.70,9.5),(17.85,24.10,16.2),(28.50,33.60,22.7)]
cuts=[2.25,4.6,9.4,13.2,14.5,16.2,20.3,22.7]
cards=[1.15,6.3,11.0,18.8,25.1]
ev=[('sfx/boom.mp3',0.0,0.9)]+[('sfx/whoosh.mp3',c-0.12,0.5) for c in cuts]+[('sfx/subhit.mp3',c,0.65) for c in cards]+[('sfx/pop.mp3',t,0.7) for t in (2.3,3.12,3.72)]+[('sfx/riser.mp3',15.0,0.3),('sfx/glitch.mp3',14.5,0.4),('audio/kspl_sting.m4a',27.8,1.0)]
ins=['-i','visual.mp4']+sum([['-i',V] for _ in P],[])+['-i',K+'/template/music.wav']
fl=[];L=[]
for i,(a,b,at) in enumerate(P,start=1):
    ms=int(at*1000);fl.append(f'[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.05}:d=0.05,aresample=48000,aformat=channel_layouts=stereo,volume=1.1,adelay={ms}|{ms}[v{i}]');L.append(f'[v{i}]')
m=len(P)+1
fl.append(f"[{m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:28.6,volume=0.14,volume=enable='between(t,14.5,16.2)':volume=2.6,afade=t=in:st=0:d=0.2,afade=t=out:st=27.6:d=1.0[mu]");L.append('[mu]')
for k,(f,t,v) in enumerate(ev,start=m+1):
    ins+=['-i',K+'/'+f];ms=int(max(t,0)*1000)
    fl.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]');L.append(f'[s{k}]')
fl.append(''.join(L)+f'amix=inputs={len(L)}:normalize=0:duration=longest,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[a]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-t',str(T),'-c:v','libx264','-preset','medium','-b:v','3300k','-maxrate','3800k','-bufsize','8000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','KSPL_ASUS_TUF_Biggest_Mistake.mp4'],check=True)
