from rembg import remove,new_session
from PIL import Image
s=new_session('isnet-general-use')
for n in ['b5','b42']:
    im=Image.open('/dev/shm/capa2/'+n+'.jpg').convert('RGB');im.thumbnail((2400,2400));o=remove(im,session=s,post_process_mask=False);o.save('/dev/shm/capa2/'+n+'.png');print(n,o.size)
