from PIL import Image, ImageDraw
# (r,c,val,colorname,rot) ; corner from rot: 0=TL upright hero, 1=BR rotated opponent
A=[(1,2,'11','red',0),(1,4,'11','red',0),(2,3,'7','pink',0),(2,5,'3','yellow',0),(3,5,'11','red',0),(4,5,'7','pink',0),
   (1,1,'5','green',1),(1,3,'9','blue',1),(2,1,'9','blue',1),(3,1,'1','white',1),(3,3,'9','blue',1),(4,1,'5','green',1),(5,2,'1','white',1),(5,4,'5','green',1),(5,5,'9','blue',1)]
B=[(1,2,'4','yellow',0),(1,4,'8','pink',0),(2,1,'12','red',0),(2,3,'12','red',0),(4,1,'12','red',0),(5,2,'8','pink',0),
   (1,5,'6','green',1),(2,5,'10','blue',1),(3,4,'10','blue',1),(4,3,'10','blue',1),(4,4,'6','green',1),(4,5,'2','white',1),(5,1,'10','blue',1),(5,3,'2','white',1),(5,4,'6','green',1)]
for face,inst in (('a',A),('b',B)):
    orig=Image.open(f'images/{face}-side-orig.webp').convert('RGB')
    repl=Image.open(f'design/dungeon/process/numerals/repl-{face}.png').convert('RGB')
    print(face,'repl size',repl.size)
    cols=3; rows=(len(inst)+cols-1)//cols; cw,ch=340,150
    sheet=Image.new('RGB',(cols*cw,rows*ch),(25,25,25)); d=ImageDraw.Draw(sheet)
    for i,(r,c,val,col,rot) in enumerate(inst):
        tx,ty=30+(c-1)*74,112+(r-1)*74
        cx,cy=(tx+16,ty+15) if rot==0 else (tx+59,ty+61)
        box=(cx-22,cy-19,cx+22,cy+19)
        X,Y=(i%cols)*cw+5,(i//cols)*ch+5
        for k,img in enumerate((orig,repl)):
            crop=img.crop(box).resize((160,138),Image.NEAREST)
            sheet.paste(crop,(X+k*170,Y))
            d.rectangle([X+k*170,Y,X+k*170+160,Y+138],outline=(255,255,0) if k==0 else (0,255,255),width=2)
        d.text((X+4,Y+140),f'r{r}c{c} {col} {val}'+(' ROT-opponent' if rot else ' upright'),fill=(255,255,255))
    sheet.save(f'design/dungeon/process/numerals/compare-{face}.png')
    print(face,'saved')
