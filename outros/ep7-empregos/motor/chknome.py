"""chknome.py: nomes usados e não definidos nas funções das cenas (a importação com * esconde do linter)"""
import importlib,sys,types,dis,builtins
def anda(co):
    yield co
    for k in co.co_consts:
        if isinstance(k,types.CodeType):yield from anda(k)
for m in sys.argv[1:]:
    M=importlib.import_module(m)
    for n,v in list(vars(M).items()):
        if isinstance(v,types.FunctionType) and v.__module__==m:
            for co in anda(v.__code__):
                for i in dis.get_instructions(co):
                    if i.opname=='LOAD_GLOBAL' and i.argval not in v.__globals__ and not hasattr(builtins,i.argval):print(m,n,i.argval)
