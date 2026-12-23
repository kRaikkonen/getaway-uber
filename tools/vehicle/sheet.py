# python tools/vehicle/sheet.py out.jpg cols width img...   (contact sheet of screenshots)
import sys; from PIL import Image
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[Image.open(p).convert('RGB') for p in sys.argv[4:]]
ims=[i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) for i in ims]; h=ims[0].height; rows=(len(ims)+cols-1)//cols
s=Image.new('RGB',(cols*w,rows*h)); [s.paste(i,((k%cols)*w,(k//cols)*h)) for k,i in enumerate(ims)]; s.save(out,quality=90)
