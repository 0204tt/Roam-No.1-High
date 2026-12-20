import numpy as np,sys
from PIL import Image
for tag in sys.argv[1:]:
 for name in ['plaza','avenue']:
    a=np.array(Image.open(f'gamebuild/v4/{tag}_{name}.jpg')).astype(float)
    if name=='plaza': a=a[287:336,680:1016]
    else:a=a[150:350,831:1215]
    red=a[(a[:,:,0]>96)&(a[:,:,0]-a[:,:,1]>22)&(a[:,:,2]>40)&(a[:,:,1]-a[:,:,2]<29)]
    print(tag,name,len(red),np.percentile(red,[25,50,75],axis=0).round().tolist())
