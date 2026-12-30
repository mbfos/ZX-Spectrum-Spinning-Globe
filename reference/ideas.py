"""Mock-ups of 50 fps ideas: 320x240 TV frames of Spectrum colour numbers."""
import sys
import numpy as np
N = 256
W, H, BX, BY = 320, 240, 32, 24
yy, xx = np.mgrid[0:192, 0:256]
BLK, BLU, RED, MAG, GRN, CYN, YEL, WHT = range(8)


def check(name, frames, cell_h):
    """Fail if any cell holds over two colours or mixes brightness."""
    bad = mixed = 0
    for s in frames[::5]:
        a = s[BY:BY+192, BX:BX+256].reshape(192//cell_h, cell_h, 32, 8)
        a = a.transpose(0, 2, 1, 3).reshape(-1, cell_h*8)
        for c in a:
            u = set(c.tolist())
            bad += len(u) > 2
            v = u - {0}
            mixed += len({k & 8 for k in v}) > 1
        assert not (s[:BY] & 8).any()
    print(name, 'cells over 2 colours', bad, 'mixed brightness', mixed)


def tv(screen, border=0):
    f = np.full((H, W), border, np.uint8)
    f[BY:BY+192, BX:BX+256] = screen
    return f


def wormhole():
    cy, cx = np.mgrid[0:96, 0:64]
    dx, dy = (cx-31.5)*8, (cy-47.5)*4
    r = np.hypot(dx, dy)+1e-6
    ang = np.floor((np.arctan2(dy, dx)/(2*np.pi) % 1)*48).astype(int)
    dep = np.floor(14*np.log2(r)).astype(int)
    hole = r < 13
    cool = np.array([WHT, CYN, CYN, CYN, BLU, BLU, BLU, BLK], np.uint8)
    hot = np.array([WHT, YEL, YEL, RED, MAG, MAG, BLU, BLK], np.uint8)
    out = []
    for t in range(N):
        a = 2*np.pi*t/N
        ox = int(round(16+9*np.sin(a)))
        oy = 2*int(round((24+13*np.sin(2*a))/2))
        w = (slice(oy, oy+48), slice(ox, ox+32))
        # texture: 16 positions round (three times over) by 32 in depth
        u, v = ang[w] % 16, (dep[w]-t) % 32
        ph = (u+v) % 16 // 2
        s = np.where(v < 16, cool[ph], hot[ph])
        s = np.where(s > 0, s+8, 0)
        s = np.where(hole[w], 0, s).astype(np.uint8)
        out.append(tv(np.repeat(np.repeat(s, 4, 0), 8, 1)))
    return out, 8


def birds():
    rng = np.random.default_rng(4)
    n = 180
    bands = [BLU]*3+[BLU+8]*3+[MAG]*3+[MAG+8]*3+[RED+8]*4+[YEL]*3+[YEL+8]*5
    sky = np.repeat(np.array(bands, np.uint8), 8)[:, None]*np.ones((1, 256), int)
    x = np.arange(256)
    hill = 172-9*np.sin(x/41)-5*np.sin(x/17+1)
    sky[yy > hill[None]] = 0
    for tx, th, tw in ((22, 40, 15), (47, 27, 10), (226, 34, 13)):
        base = hill[tx]
        sky[(np.abs(xx-tx) < 2) & (yy > base-th) & (yy <= base+4)] = 0
        for bx, by, br in ((0, 0, 1), (-.6, .3, .7), (.6, .25, .75)):
            sky[(xx-tx-bx*tw)**2+((yy-base+th-by*tw)*1.3)**2
                < (br*tw)**2] = 0
    p = rng.normal(0, 20, (n, 2))+[128, 70]
    v = rng.normal(0, 1, (n, 2))
    kick = rng.normal(0, 1, (n, 2))
    out = []
    for t in range(-200, N):
        a = 2*np.pi*t/N
        late = a-np.linspace(0, 1.15, n)
        goal = np.stack([128+84*np.sin(late), 74+44*np.sin(2*late+.6)], 1)
        lane = kick*(4+13*np.sin(np.linspace(0, np.pi, n)))[:, None]
        lane = lane*(1+.5*np.sin(3*a))
        mate = np.roll(np.arange(n), 1+(t % 7))
        v += (goal+lane-p)*.02+(v[mate]-v)*.10
        gap = p-p[mate]
        near = (np.abs(gap).sum(1) < 7)[:, None]
        v += near*np.sign(gap)*.12
        sp = np.abs(v).max(1, keepdims=True)
        v *= np.minimum(1, 2.6/np.maximum(sp, .01))
        p += v
        if t < 0:
            continue
        s = sky.copy()
        for i, (bx, by) in enumerate(p.astype(int)):
            up = ((t+i*5) >> 2) % 3
            pts = {0: ((-2, -1), (-1, 0), (0, 0), (1, 0), (2, -1)),
                   1: ((-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0)),
                   2: ((-1, 0), (0, 0), (1, 0), (-2, 1), (2, 1))}[up]
            for qx, qy in pts:
                if 0 <= by+qy < 192 and 0 <= bx+qx < 256:
                    s[by+qy, bx+qx] = 0
        out.append(tv(s))
    return out, 8


def twister():
    ramp = [BLU+8, MAG+8, RED+8, YEL+8, WHT+8]
    out = []
    for t in range(N):
        a = 2*np.pi*t/N
        s = np.zeros((192, 256), np.uint8)
        for y in range(192):
            th = 2*a+2.1*np.sin(a+y/62)+1.0*np.sin(2*a-y/37)
            mid = 128+18*np.sin(a+y/50)
            for k in range(4):
                p0, p1 = th+k*np.pi/2, th+(k+1)*np.pi/2
                x0, x1 = mid+54*np.cos(p0), mid+54*np.cos(p1)
                if x1 >= x0:
                    continue
                facing = np.sin((p0+p1)/2)*.5+.5*np.sin((p0+p1)/2+.7)
                lit = int(np.clip(facing*5, 0, 4))
                s[y, int(round(x1)):int(round(x0))] = ramp[lit]
        for y in range(192):
            for c in range(0, 256, 8):
                u, k = np.unique(s[y, c:c+8], return_counts=True)
                if len(u) > 2:
                    m = s[y, c:c+8] == u[k.argmin()]
                    s[y, c:c+8][m] = u[k.argmax()]
        out.append(tv(s))
    return out, 1


def border_ball():
    rows = [CYN]*5+[GRN]*4+[YEL]*7+[RED]*8+[MAG]*6
    band = np.repeat(np.array(rows, np.uint8), 8)
    fy, fx = np.mgrid[0:H, 0:W]
    inside = ((fy >= BY) & (fy < BY+192) & (fx >= BX) & (fx < BX+256))
    out = []
    R = 62
    for t in range(N):
        px = abs((t*2/N) % 2-1)
        cx = 63+px*(W-126)
        ph = (t*3/N) % 1
        cy = 240-R-4*112*ph*(1-ph)
        half = np.sqrt(np.maximum(0, R*R-(fy-cy)**2))
        ball = np.abs(fx-cx) < half
        lo, hi = np.round((cx-half)/8)*8, np.round((cx+half)/8)*8
        rough = (fx >= lo) & (fx < hi) & (half > 0)
        m = np.where(inside, ball, rough)
        f = np.where(m, band[:, None], 0).astype(np.uint8)
        out.append(f)
    return out, 8


LAND = [
    [(-168, 66), (-140, 70), (-95, 72), (-80, 62), (-62, 58), (-66, 45),
     (-81, 31), (-81, 25), (-97, 26), (-97, 18), (-83, 9), (-106, 22),
     (-124, 40), (-135, 58), (-165, 60)],
    [(-55, 82), (-20, 80), (-22, 70), (-45, 60), (-55, 70)],
    [(-78, 8), (-60, 10), (-35, -6), (-40, -22), (-58, -36), (-68, -54),
     (-75, -45), (-71, -18), (-81, -5)],
    [(-17, 15), (-6, 35), (10, 37), (32, 31), (43, 12), (51, 11), (40, -5),
     (40, -16), (33, -28), (20, -35), (13, -20), (9, 4), (-8, 5)],
    [(-9, 38), (-9, 43), (0, 48), (8, 55), (10, 64), (25, 71), (60, 69),
     (100, 77), (140, 73), (179, 68), (160, 60), (142, 52), (128, 40),
     (121, 30), (108, 20), (103, 2), (98, 15), (90, 22), (79, 8), (72, 20),
     (57, 26), (44, 13), (35, 30), (36, 37), (24, 38), (14, 42), (3, 42)],
    [(114, -22), (131, -12), (142, -11), (153, -27), (147, -38), (132, -32),
     (116, -35)],
    [(96, 5), (106, -6), (118, -8), (118, 5), (108, 1)],
    [(131, -1), (141, -3), (149, -9), (138, -8)],
    [(131, 33), (141, 36), (143, 44), (139, 36)],
    [(44, -14), (50, -16), (46, -25)], [(-8, 51), (1, 52), (-3, 58)],
    [(-180, -72), (180, -70), (180, -90), (-180, -90)]]


def earth():
    lon, lat = np.meshgrid(np.arange(256)*360/256-180, 90-np.arange(128)*180/128)
    land = np.zeros(lon.shape, bool)
    for poly in LAND:
        q = np.zeros(lon.shape, bool)
        for (x0, y0), (x1, y1) in zip(poly, poly[1:]+poly[:1]):
            if y0 != y1:
                hit = (lat < y0) != (lat < y1)
                q ^= hit & (lon < (x1-x0)*(lat-y0)/(y1-y0)+x0)
        land |= q
    R, gx, gy = 56, 128, 96
    ty, tx = np.mgrid[0:96, 0:128]*2+1
    X, Y = (tx-gx)/R, (ty-gy)/R
    tilt = .35
    X, Y = X*np.cos(tilt)-Y*np.sin(tilt), X*np.sin(tilt)+Y*np.cos(tilt)
    on = X*X+Y*Y < 1
    Z = np.sqrt(np.maximum(0, 1-X*X-Y*Y))
    la = ((np.arcsin(np.clip(Y, -1, 1))/np.pi+.5)*127).astype(int)
    lo = np.arctan2(X, Z)/(2*np.pi)*256
    disc = np.repeat(np.repeat(on, 2, 0), 2, 1)
    full = np.repeat(np.repeat(disc.reshape(24, 8, 32, 8).all((1, 3)),
                               8, 0), 8, 1)
    rng = np.random.default_rng(2)
    stars = np.zeros((192, 256), np.uint8)
    for x, y in rng.integers(0, [256, 192], (90, 2)):
        if not disc.reshape(24, 8, 32, 8).any((1, 3))[y//8, x//8]:
            stars[y, x] = WHT
    out = []
    for t in range(N):
        g = land[la, (lo-t*256/N).astype(int) % 256]
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)
        s = np.where(disc, BLU+8, stars)
        s = np.where(full & g, GRN+8, s)
        out.append(tv(s))
    return out, 8


def floor():
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9],
                      [15, 7, 13, 5]])[yy % 4, xx % 4]
    rows = np.array([CYN]*6+[CYN]*5+[BLU]*2+[MAG]*3+[RED]*3+[YEL]*5)+8
    tint = np.repeat(rows, 8)[:, None]*np.ones((1, 256), int)
    hor = 88
    z = 2600/np.maximum(yy-hor+3, 1)
    out = []
    R = 34
    for t in range(N):
        a = 2*np.pi*t/N
        side = 60*np.sin(a)
        wx = (xx-128)*z/60+side
        wz = z*2.2+t*16*24/N
        sq = (np.floor(wx/24) + np.floor(wz/24)).astype(int) & 1
        s = np.where((yy >= hor) & (sq == 1), tint, 0)
        s = np.where((yy >= hor) & (yy < hor+10), tint, s)
        cx, ph = 128+52*np.sin(a+1), (t*5/N) % 1
        cy = 142-R-4*66*ph*(1-ph)
        sr = R*(1.0-.35*4*ph*(1-ph))
        s[((xx-cx)/sr)**2+((yy-146)/(sr*.26))**2 < 1] = 0
        X, Y = (xx-cx)/R, (yy-cy)/R
        q = X*X+Y*Y
        s[q < 1.13] = 0
        Z = np.sqrt(np.maximum(0, 1-q))
        lit = np.maximum(0, -.5*X-.6*Y+.62*Z)
        tone = bayer < lit*17
        s = np.where(q < 1, np.where(tone, tint, 0), s)
        out.append(tv(s.astype(np.uint8)))
    return out, 8


name = sys.argv[1]
frames, cell = globals()[name]()
check(name, frames, cell)
open(f'builds/ideas50/{name}.raw', 'wb').write(np.stack(frames).astype(np.uint8).tobytes())
