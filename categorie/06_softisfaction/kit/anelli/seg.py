import sys,subprocess,os;from film import *
cv2.setNumThreads(1);setup();a,b,name=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
p=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H_} -r 60 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 17 -maxrate 16M -bufsize 30M -pix_fmt yuv420p -g 120 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 1 t_{name}.mp4".split(),stdin=subprocess.PIPE)
for i in range(a,b): p.stdin.write(frame(i).tobytes())
p.stdin.close();assert p.wait()==0;os.rename(f't_{name}.mp4',f'{name}.mp4')
