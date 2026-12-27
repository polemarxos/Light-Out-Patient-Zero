m=$1; shift; rm -f $m/list; for k in "$@"; do echo "file '$k.mp4'" >> $m/list; done
ffmpeg -v error -y -f concat -safe 0 -i $m/list -i /tmp/$m.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $m.mp4; ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 $m.mp4; ls -la $m.mp4
