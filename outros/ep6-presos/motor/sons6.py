"""sons6.py : sons anotados pelas cenas (letreiros, placas, selos, folhinhas) + sons presos aos gestos -> /dev/shm/ep6/sons.json"""
import json,glob
N={'letreiro':('estampa',-3),'placa':('placa',-1),'selo_':('selo',1),'folhinha':('carta',0),'laco':('risca',-3)};L=[];E=[];ult={}
for f in glob.glob('/dev/shm/ep6/ev/*.json'):L+=json.load(open(f))
MUDO=[(44.4,48.0),(80.0,82.95),(104.4,109.5)]# silêncios de propósito
for t,n in sorted((t,n) for t,n,_ in L if n in N):
    if t-ult.get('x',-9)<.14 or t-ult.get(n,-9)<.35 or any(a<t<b for a,b in MUDO):continue
    ult[n]=ult['x']=t;E.append([round(t+.02,3),*N[n],{}])
B=[(.06,'camera',2),(2.0,'susto_grave',-3),(3.93,'carimbo_mesa',3),(5.44,'desliza',0),(8.04,'gaveta',-2)]+[(8.14+i*.15,'metalzinho',-9+i) for i in range(4)]+[(9.27,'baquinho',0)]
B+=[(10.74+i*.34,'passos_c',-1) for i in range(6)]+[(13.72+i*.17,'interruptor',1) for i in range(5)]+[(14.75,'abafado',-4),(15.52,'asas_',0),(18.87,'mugido',0),(20.45,'papel',1),(22.32,'abafado',0)]+[(22.95+i*.14,'tique',0) for i in range(6)]
B+=[(24.62,'grade_',4),(26.35,'enche_povo',0),(26.95,'coracao',1),(28.88,'sinoso',-2),(30.93,'desliza',0),(31.62,'lampada',1),(32.3,'coracao',2),(33.42,'ficha_cai',2),(34.95,'pena_',0),(35.42,'desliza',1)]
B+=[(35.72,'valendo',0),(38.0,'pop2',1),(41.2,'motor_',2),(43.15,'desliza',0),(47.20,'pop2',-1),(47.62,'pop2',-3),(48.03,'grito_',-7),(48.62,'grito_',-6),(49.45,'sirene_',0),(50.30,'loro_a',2),(51.47,'camera',2),(52.62,'corta_quadro',0),(54.92,'corta_quadro',0),(58.1,'corta_quadro',1),(59.04,'porta_carro',3),(59.6,'grade_',-6),(61.02,'camera',0)]
B+=[(62.62,'risca_giz',0),(62.88,'risca_giz',1),(63.42,'risca_giz',2),(63.6,'loro_b',-2),(65.02,'motor_',0),(66.77,'loro_a',4),(67.3,'sirene_',-1),(68.37,'desliza',0),(70.67,'interruptor',2),(72.9,'bico_fecha',3),(75.3,'passos_',2),(76.37,'pop',1),(76.99,'pop',1),(77.61,'pop',1)]+[(78.86+i*.22,'pop2',0) for i in range(3)]
B+=[(83.0,'ficha_cai',-3),(86.34,'ficha_cai',1),(86.8,'maquina',0),(88.1,'maquina',0),(90.02,'carimbo_mesa',3),(90.8,'riscadia',2),(92.02,'folha',0),(94.32,'folha',-1),(97.27,'asas_',1),(99.05,'carta',0),(99.57,'riscadia',2),(100.64,'certo',2),(102.07,'riscadia',2),(102.74,'erro',1),(109.93,'grade_',5)]
E+=[[t,n,v,{}] for t,n,v in B];E.sort(key=lambda e:e[0]);json.dump(E,open('/dev/shm/ep6/sons.json','w'));print(len(E),'sons')
