"""sons5.py : sons anotados pelas cenas (letreiros, placas, selos, folhinhas) + sons presos aos gestos -> /dev/shm/ep5/sons.json"""
import json,glob
N={'letreiro':('estampa',-3),'placa':('placa',-1),'selo_':('selo',0),'folhinha':('carta',0),'laco':('risca',-3)};L=[];E=[];ult={}
for f in glob.glob('/dev/shm/ep5/ev/*.json'):L+=json.load(open(f))
MUDO=[(80.7,81.8),(20.9,22.0),(92.3,93.4)]
for t,n in sorted((t,n) for t,n,_ in L if n in N):
    if t-ult.get('x',-9)<.14 or t-ult.get(n,-9)<.35 or any(a<t<b for a,b in MUDO):continue
    ult[n]=ult['x']=t;E.append([round(t+.02,3),*N[n],{}])
B=[(.05,'susto_grave',-2),(1.33,'erupcao',2),(2.95,'baquinho',-4),(3.80,'queimou',1),(4.21,'boing',0),(4.90,'erupcao',0),
(6.42,'carta',0),(7.76,'carta',0),(10.75,'rasga_',2)]+[(11.68+i*.10,'porta_cai',-3+(i==5)*2) for i in range(6)]+[(14.88,'desliza',2),(15.13,'porta_abre',0),(17.38,'ziper_',1),(18.88,'porta_abre',0),(21.05,'corre_regua',0),(22.02,'impacto',0),(22.88,'porta_abre',0),(25.70,'corrente_',0),(26.10,'cadeado_',1),(29.27,'pop',-2),(30.72,'lampada',1),(30.75,'coracao',2),(31.5,'coracao',2),
(32.32,'valendo',0),(34.46,'desliza',0),(35.18,'pop2',2),(36.33,'carta_',-2),(43.0,'mar_calmo',0),(44.18,'nuvem_',0),(45.18,'fogo',1),(46.3,'fogo',-1),(47.3,'navio_apito',-4),(51.06,'bolhas_',1),(51.80,'erupcao',4),(52.42,'erupcao2',2),(53.02,'impacto',-2),(53.7,'erupcao2',-3),
(58.72,'bandeira_',2)]+[(61.24+i*.17,'tique',1) for i in range(5)]+[(62.30,'erupcao',4),(62.75,'passos_',4),(68.87,'carimbo_leve',-1),(69.67,'carimbo_leve',-1),(70.9,'broto_',1),(73.87,'corrente_',0),(74.28,'cadeado_',1),(75.2,'escova_',1),(76.1,'escova_',0),(77.0,'escova_',0),(78.2,'gota_',-2),(79.42,'certo',2),(80.02,'boing',-5)]+[(80.72+i*.135,'carta',-4) for i in range(6)]+[(81.6,'baquinho',0),
(85.7,'desliza',-2),(87.15,'baquinho',-1),(87.83,'baquinho',1),(88.3,'coracao',1),(89.04,'impacto',-1),(89.06,'lampada',0),(92.12,'desliza',2),(92.62,'mole',2),(93.47,'raiox',2),(94.92,'pop2',2),(95.45,'pop2',0),(95.86,'pop',-1),(96.62,'plastico',2),(97.7,'plastico',1),(98.95,'motor_',0)]+[(100.8+i*.14,'tique',-2) for i in range(10)]+[(102.22,'baquinho',2),(104.2,'pop',0),
(105.1,'remada',1),(106.4,'remada',1)]+[(107.82+i*.13,'terra',0) for i in range(5)]+[(108.12+i*.13,'pop2',0) for i in range(5)]+[(111.88,'pop2',2),(112.62,'boing',-4),(114.0,'mar_',0),(115.45,'mar_bravo',-6),(118.1,'mar_bravo',-6),(120.6,'nuvem_',1)]
E+=[[a,b,c,{}] for a,b,c in B];E.sort(key=lambda e:e[0]);json.dump(E,open('/dev/shm/ep5/sons.json','w'));print(len(L),'anotados',len(E),'sons')
