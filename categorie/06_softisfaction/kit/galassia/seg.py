import sys,subprocess,os;from film import *
cv2.setNumThreads(1);setup();a,b,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];b=min(b,NF)
p=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 60 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset medium -crf 17 -maxrate 34M -bufsize 34M -pix_fmt yuv420p -g 120 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 1 t_{name}.mp4".split(),stdin=subprocess.PIPE)
run(set(range(a,b)),lambda i,f:p.stdin.write(f.tobytes()))
p.stdin.close();assert p.wait()==0;os.rename(f't_{name}.mp4',f'{name}.mp4')
