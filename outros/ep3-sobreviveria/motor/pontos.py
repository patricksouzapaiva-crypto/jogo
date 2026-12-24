"""Pontos medidos nas ilustrações (fração da largura e da altura), depois de conferir cada uma em tamanho grande."""
_c=lambda *p:[(x/1024,y/576) for x,y in p]
CARRO=dict(raio=(450/1024,217/576),esq=_c((450,217),(330,226),(300,242),(232,297),(92,318),(78,350),(86,398),(205,428),(215,465),(268,489)),dir=_c((450,217),(580,220),(655,291),(740,301),(905,324),(940,350),(938,392),(848,428),(838,462),(788,489)),rosto=(.535,.47),chao=.85)
TRI,TRI1,TRI2=(765/1024,137/576),(.36,.52),(.615,.55)
URS=10.2
ESCA=(.27,.27)
