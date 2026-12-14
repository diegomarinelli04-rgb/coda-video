import os
import subprocess, sys
def mix(workdir, video, voice, sfx, music, segs, dur, outro_at, out, vol=0.12):
    """segs: list of (src_start, src_end, place_at, lowpass, fade_out_len)"""
    parts = []
    for i, (a, b, at, lp, fo) in enumerate(segs):
        L = b - a
        f = f"[3:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS"
        if lp: f += ",lowpass=f=900,volume=1.1,afade=t=in:d=0.4"
        else: f += ",afade=t=in:d=0.02"
        f += f",afade=t=out:st={L-fo:.3f}:d={fo:.3f}"
        if at > 0: f += f",adelay={int(at*1000)}|{int(at*1000)}"
        parts.append(f + f"[m{i}]")
    n = len(segs)
    g = ";".join(parts) + ";" + "".join(f"[m{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,volume={vol},aresample=48000[mus];"
    g += (f"[4:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(outro_at*1000)}|{int(outro_at*1000)}[oc];"
          f"[1:a]aresample=48000,aformat=channel_layouts=stereo[vv];[vv][oc]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={dur},asplit=2[v1][v2];"
          "[mus][v1]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[duck];"
          "[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.9[s];"
          f"[v2][duck][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:{dur},loudnorm=I=-14:TP=-3:LRA=11,alimiter=limit=0.66:level=false:attack=1:release=40[a]")
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video,'-i',voice,'-i',sfx,'-i',music,'-i',os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outro_seguimi.mp3'),
                    '-filter_complex', g, '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000', out], check=True, cwd=workdir)
