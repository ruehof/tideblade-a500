import sys; from PIL import Image
n=sys.argv[1:]; I=[Image.open(f'tools/winuae/shots/{x}.png').convert('RGB') for x in n]; w,h=I[0].size; c=2; r=-(-len(I)//c); m=Image.new('RGB',(w*c,h*r)); [m.paste(i,(k%c*w,k//c*h)) for k,i in enumerate(I)]; m.save('build/m.png'); print(m.size)
