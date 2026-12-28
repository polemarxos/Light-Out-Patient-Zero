import sys,glob;from PIL import Image
f=sorted(glob.glob(f'/home/claude/film/{sys.argv[1]}/*.jpg'));w,h=(480,270) if sys.argv[1]=='h' else (300,533);c=3 if w==480 else 6
o=Image.new('RGB',(w*c,h*((len(f)+c-1)//c)))
for i,x in enumerate(f):o.paste(Image.open(x).resize((w,h)),(i%c*w,i//c*h))
o.save('/tmp/a.png');print([x.split('/')[-1] for x in f])
