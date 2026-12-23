import sys,os;o=sys.argv[1];os.environ['CORTE']='corte_capa';sys.argv=['montar_video.py','/dev/shm/pil/vz/vF.json','x']
import cv2,montar_video as M
M.CLI=M.prep();M.graf();cv2.imwrite(o,cv2.resize(M.quadro(0),(1280,720),interpolation=cv2.INTER_AREA),[1,94])
