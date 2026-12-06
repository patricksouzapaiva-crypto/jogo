"""Amplia imagens 2x com Real-ESRGAN x4plus (CPU, em blocos) e mistura com Lanczos para manter a textura do papel."""
import sys, cv2, numpy as np, torch, time
import torch.nn as nn, torch.nn.functional as F
torch.set_num_threads(4)
class RDB(nn.Module):
    def __init__(s, nf=64, gc=32):
        super().__init__()
        s.conv1 = nn.Conv2d(nf, gc, 3, 1, 1); s.conv2 = nn.Conv2d(nf + gc, gc, 3, 1, 1)
        s.conv3 = nn.Conv2d(nf + 2 * gc, gc, 3, 1, 1); s.conv4 = nn.Conv2d(nf + 3 * gc, gc, 3, 1, 1)
        s.conv5 = nn.Conv2d(nf + 4 * gc, nf, 3, 1, 1); s.l = nn.LeakyReLU(0.2, True)
    def forward(s, x):
        x1 = s.l(s.conv1(x)); x2 = s.l(s.conv2(torch.cat((x, x1), 1)))
        x3 = s.l(s.conv3(torch.cat((x, x1, x2), 1))); x4 = s.l(s.conv4(torch.cat((x, x1, x2, x3), 1)))
        return s.conv5(torch.cat((x, x1, x2, x3, x4), 1)) * 0.2 + x
class RRDB(nn.Module):
    def __init__(s, nf=64):
        super().__init__(); s.rdb1 = RDB(nf); s.rdb2 = RDB(nf); s.rdb3 = RDB(nf)
    def forward(s, x): return s.rdb3(s.rdb2(s.rdb1(x))) * 0.2 + x
class RRDBNet(nn.Module):
    def __init__(s, nf=64, nb=23):
        super().__init__()
        s.conv_first = nn.Conv2d(3, nf, 3, 1, 1); s.body = nn.Sequential(*[RRDB(nf) for _ in range(nb)])
        s.conv_body = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_up1 = nn.Conv2d(nf, nf, 3, 1, 1)
        s.conv_up2 = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_hr = nn.Conv2d(nf, nf, 3, 1, 1)
        s.conv_last = nn.Conv2d(nf, 3, 3, 1, 1); s.l = nn.LeakyReLU(0.2, True)
    def forward(s, x):
        f = s.conv_first(x); f = f + s.conv_body(s.body(f))
        f = s.l(s.conv_up1(F.interpolate(f, scale_factor=2, mode="nearest")))
        f = s.l(s.conv_up2(F.interpolate(f, scale_factor=2, mode="nearest")))
        return s.conv_last(s.l(s.conv_hr(f)))
m = RRDBNet(); sd = torch.load("/root/.cache/esrgan/RealESRGAN_x4plus.pth", map_location="cpu")
m.load_state_dict(sd.get("params_ema", sd.get("params", sd))); m.eval()
def up4(img, tile=256, pad=16):
    h, w = img.shape[:2]; out = np.zeros((h * 4, w * 4, 3), np.float32)
    x = torch.from_numpy(img[:, :, ::-1].astype(np.float32) / 255).permute(2, 0, 1)[None]
    for y0 in range(0, h, tile):
        for x0 in range(0, w, tile):
            ya, yb = max(0, y0 - pad), min(h, y0 + tile + pad); xa, xb = max(0, x0 - pad), min(w, x0 + tile + pad)
            with torch.no_grad(): r = m(x[:, :, ya:yb, xa:xb])[0].permute(1, 2, 0).numpy()
            oy, ox = (y0 - ya) * 4, (x0 - xa) * 4; th, tw = min(tile, h - y0) * 4, min(tile, w - x0) * 4
            out[y0 * 4:y0 * 4 + th, x0 * 4:x0 * 4 + tw] = r[oy:oy + th, ox:ox + tw]
    return np.clip(out[:, :, ::-1] * 255, 0, 255).astype(np.uint8)
for a in sys.argv[1:]:
    src, dst = a.split(":"); t = time.time()
    img = cv2.imread(src); h, w = img.shape[:2]
    big = cv2.resize(up4(img), (w * 2, h * 2), interpolation=cv2.INTER_AREA)
    lz = cv2.resize(img, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4)
    # 70% ESRGAN (nitidez do traço) + 30% Lanczos (grão original do washi)
    cv2.imwrite(dst, cv2.addWeighted(big, 0.7, lz, 0.3, 0), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    print(dst, f"{time.time()-t:.0f}s", flush=True)
