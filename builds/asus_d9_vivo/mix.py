import subprocess
# D9 Vivobook '14" ya 16"? GALAT laptop mat lo!': HeyGen speech 402 (free allowance, resets 31 Dec) -> reused real Reyansh lines (file, src a-b, place)
K='/mnt/user-data/uploads/Downloads/KSPL_Reels_Kit/'
R=K+'asus_campaign/d4_recap/vo_recap.wav'; D5=K+'asus_campaign/d5_tuf/vo_d5.wav'; C=K+'asus_campaign/d6_vivo/cta.wav'
T=32.6
P=[(R,0.0,1.05,0.10),(R,1.28,1.86,1.25),(D5,2.55,4.32,2.0),(R,16.75,18.58,4.1),(R,18.84,22.22,6.1),(D5,24.25,24.97,19.7),(R,29.44,30.88,22.0),(C,0.0,5.2,23.6)]
cuts=[1.2,3.9,6.0,9.6,12.5,13.8,16.6,19.6,21.95,23.5]
cards=[2.0,7.0,10.9,15.0,17.9,20.45,26.1]
ev=[('sfx/boom.mp3',0.0,0.9)]+[('sfx/whoosh.mp3',c-0.12,0.5) for c in cuts]+[('sfx/subhit.mp3',c,0.65) for c in cards]+[('sfx/pop.mp3',t,0.7) for t in (4.17,4.93,5.49)]+[('sfx/riser.mp3',18.4,0.3),('sfx/glitch.mp3',19.6,0.4),('audio/kspl_sting.m4a',28.8,1.0)]
ins=['-i','visual.mp4']+sum([['-i',f] for f,_,_,_ in P],[])+['-i',K+'template/music.wav']
fl=[];L=[]
for i,(f,a,b,at) in enumerate(P,start=1):
    ms=int(at*1000);fl.append(f'[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.05}:d=0.05,aresample=48000,aformat=channel_layouts=stereo,volume=1.1,adelay={ms}|{ms}[v{i}]');L.append(f'[v{i}]')
m=len(P)+1
fl.append(f"[{m}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:29.6,volume=0.14,volume=enable='between(t,9.6,19.6)':volume=3.0,afade=t=in:st=0:d=0.2,afade=t=out:st=28.6:d=1.0[mu]");L.append('[mu]')
for k,(f,t,v) in enumerate(ev,start=m+1):
    ins+=['-i',K+f];ms=int(max(t,0)*1000)
    fl.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]');L.append(f'[s{k}]')
fl.append(''.join(L)+f'amix=inputs={len(L)}:normalize=0:duration=longest,atrim=0:{T},loudnorm=I=-14:TP=-1.5,aresample=48000[a]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-t',str(T),'-c:v','libx264','-preset','medium','-b:v','3300k','-maxrate','3800k','-bufsize','8000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','KSPL_ASUS_Vivobook_14_vs_16.mp4'],check=True)
