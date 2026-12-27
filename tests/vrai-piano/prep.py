import subprocess,glob,re,os
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(s):
    x=re.match(r'([A-G])(#|s|b)?(\d)',s); return N[x[1]]+(x[2] in('#','s'))-(x[2]=='b')+12*(int(x[3])+1)
os.makedirs('pcm',exist_ok=True)
for nom,g in (('A','node_modules/@audio-samples/piano-velocity8/audio/*.ogg'),('C','node_modules/@audio-samples/piano-mp3-velocity5/audio/*.mp3'),('B','node_modules/tonejs-instrument-piano-mp3/*.mp3')):
    d={m(os.path.basename(f)):f for f in glob.glob(g)}; print(nom,len(d),min(d),max(d))
    for k in range(36,86):
        s=min(d,key=lambda x:abs(x-k)); r=2**((k-s)/12)
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',d[s],'-af',f'aresample=48000,asetrate={48000*r},aresample=48000,silenceremove=start_periods=1:start_threshold=-50dB','-t','3.2','-ac','1','-f','f32le',f'pcm/{nom}{k}.f32'],check=True)
