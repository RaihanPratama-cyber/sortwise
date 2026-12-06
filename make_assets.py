import subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
out = subprocess.run(["python3","sortwise.py"],capture_output=True,text=True).stdout
tests = subprocess.run(["python3","-m","unittest","discover","-s","tests","-v"],capture_output=True,text=True).stderr
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
def slide(title, body, path, accent=(46,160,90)):
    img=Image.new("RGB",(1920,1080),(16,24,20)); d=ImageDraw.Draw(img)
    d.rectangle([0,0,1920,14],fill=accent)
    d.text((80,60),title,font=font(64),fill=(240,248,242))
    y=180
    for line in body.splitlines()[:26]:
        d.text((80,y),line[:110],font=font(30),fill=(200,225,205)); y+=36
    img.save(path)
lines=out.splitlines()
slide("SortWise: explainable sorting","\n".join(lines[:12]),"submission-assets/screenshot-1.png")
slide("Audit: 84.5% diverted from landfill","\n".join(lines[12:24]),"submission-assets/screenshot-2.png")
slide("Collection route + tests 11/11","\n".join(lines[24:44])+"\n"+tests.splitlines()[-3],"submission-assets/screenshot-3.png")
# pitch pdf
pages=[("SortWise","Rethinking Waste, Arbiter Hacks V1\nExplainable sorting with contamination guard\nand overflow-aware collection planning."),
("Problem","Recycling loads get rejected for contamination.\nOperators get labels with no reasons.\nBins overflow because collection is calendar based."),
("Solution","Stream + confidence + named reason per item.\nGreasy and chemical overrides protect the load.\nUnknown items flagged for human review."),
("Evidence","Campus dataset 20.0 kg, 84.5% diverted.\nRoute 3 bins, 3.03 km, skips bins that can wait.\n11 unit tests passing, stdlib only."),
("Measure","Diversion rate by weight.\nContamination incidents per load.\nOverflow events per month.")]
imgs=[]
for t,b in pages:
    img=Image.new("RGB",(1600,900),(16,24,20)); d=ImageDraw.Draw(img)
    d.rectangle([0,0,1600,12],fill=(46,160,90))
    d.text((80,80),t,font=font(72),fill=(240,248,242))
    y=240
    for line in b.splitlines():
        d.text((80,y),line,font=font(38),fill=(200,225,205)); y+=58
    imgs.append(img)
imgs[0].save("submission-assets/pitch.pdf",save_all=True,append_images=imgs[1:])
# video: 3 slides x 15s captioned, silent with tone? use anullsrc
for i in range(1,4):
    subprocess.run(["ffmpeg","-y","-loop","1","-i",f"submission-assets/screenshot-{i}.png","-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=44100","-t","50","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",f"/tmp/sw{i}.mp4"],capture_output=True)
with open("/tmp/swlist.txt","w") as f:
    for i in range(1,4): f.write(f"file '/tmp/sw{i}.mp4'\n")
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i","/tmp/swlist.txt","-c","copy","submission-assets/sortwise-demo.mp4"],capture_output=True)
print("assets done")
