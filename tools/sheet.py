import sys; from PIL import Image
o,cols,*f=sys.argv[1:]; cols=int(cols); im=[Image.open(x).convert('RGB') for x in f]; w=1920//cols; im=[x.resize((w,round(x.height*w/x.width))) for x in im]; h=max(x.height for x in im)
s=Image.new('RGB',(w*cols,h*((len(im)+cols-1)//cols))); [s.paste(x,((i%cols)*w,(i//cols)*h)) for i,x in enumerate(im)]; s.save(o)
