"""confere6.py : cada trecho real cabe na cena? cada cena tem imagem preparada? buracos na linha do tempo?"""
import subprocess,os,re,sys
import aux6,k6,k5,k4,ki,k3,k2,k1,kf,g6
D={}
for nome,n,ss,vel,h in aux6.VID:
    if n not in D:D[n]=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'/dev/shm/ep6/v/{n}.mp4'],capture_output=True,text=True).stdout or 0)
    u=ss+h.d*vel;u>D[n]-.04 and print('CURTO',nome,n,'usa até',round(u,2),'de',D[n])
C=[c for m in(k6,k5,k4,ki,k3,k2,k1,kf) for c in m.CENAS]
for a,b in zip(C,C[1:]):abs(a[1]-b[0])>.045 and print('BURACO',a[1],b[0],a[2].__name__)
ns=[c[2].__name__ for c in C];[print('NOME REPETIDO',n) for n in set(ns) if ns.count(n)>1]
s=''.join(open(f'{k}.py').read() for k in('k5','k4','ki','k3','k2','k1','kf'))
u=set(re.findall(r"des\('\w+','(\w+)'",s))|set(re.findall(r"img4\(T,'(\w+)'",s))|set(re.findall(r"fto\('\w+','(\w+)'",s))
print('faltam preparar:',*sorted(n for n in u if not os.path.exists(f'/dev/shm/ep6/c/{n}.npy')))
print(len(C),'cenas; ilustrações pedidas e não usadas:',*sorted(f[:-4] for f in os.listdir('/dev/shm/ep6/p2') if f.endswith('.txt') and f!='lote.txt' and f[:-4] not in s))
