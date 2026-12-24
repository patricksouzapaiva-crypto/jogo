# Gerador de imagem local (grátis, sem fila)
FLUX.2 klein 4B (licença Apache 2.0) rodando no processador com AMX: ~1,5 min por imagem 1024x576; ~2,5 min com imagem de referência. Aceita texto e até algumas fotos/desenhos como guia, e também edita uma imagem pronta ("change only...").

1. `bash instala.sh texto` e `python3 klein.py texto pedido.txt ...` (codifica os pedidos; ~3 s cada)
2. `bash instala.sh imagem` e `python3 klein.py imagem pedido.pt saida.png semente larg alt [ref.png ...]`, ou `klein.py lote lista` (uma imagem por linha, mesmos campos)

`amplia.py` aumenta 4x com traço nítido (pesos: RealESRGAN_x4plus_anime_6B.pth em `/dev/shm/g/m/anime6b.pth`).

As duas metades do modelo (~8 GB cada) não cabem juntas na memória, então junte vários pedidos antes de trocar. Tudo fica em `/dev/shm/g` e some quando o servidor reinicia.
Lições: pedir em prosa; descrever a luz, o traço e a ordem dos planos; foto de referência recortada só na parte que importa; citar "no human mouth" chama boca humana, melhor descrever o que deve estar no lugar.
