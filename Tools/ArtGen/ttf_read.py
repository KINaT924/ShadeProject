import struct
class TTF:
    def __init__(s, path):
        d = s.d = open(path, "rb").read()
        n = struct.unpack(">H", d[4:6])[0]; s.T = {}
        for i in range(n):
            tag, cs, off, ln = struct.unpack(">4sIII", d[12+16*i:28+16*i]); s.T[tag.decode()] = (off, ln)
        o = s.T['head'][0]; s.upem = struct.unpack(">H", d[o+18:o+20])[0]; lf = struct.unpack(">h", d[o+50:o+52])[0]
        ng = struct.unpack(">H", d[s.T['maxp'][0]+4:s.T['maxp'][0]+6])[0]
        lo = s.T['loca'][0]
        s.loca = [struct.unpack(">H", d[lo+2*i:lo+2*i+2])[0]*2 for i in range(ng+1)] if lf == 0 else [struct.unpack(">I", d[lo+4*i:lo+4*i+4])[0] for i in range(ng+1)]
        o = s.T['hhea'][0]; s.asc, s.desc = struct.unpack(">hh", d[o+4:o+8]); nhm = struct.unpack(">H", d[o+34:o+36])[0]
        ho = s.T['hmtx'][0]; s.adv = [struct.unpack(">H", d[ho+4*min(i, nhm-1):ho+4*min(i, nhm-1)+2])[0] for i in range(ng)]
        s.cmap = {}
        co = s.T['cmap'][0]; nt = struct.unpack(">H", d[co+2:co+4])[0]
        for i in range(nt):
            pid, eid, off = struct.unpack(">HHI", d[co+4+8*i:co+12+8*i]); so = co + off
            if struct.unpack(">H", d[so:so+2])[0] != 4: continue
            seg = struct.unpack(">H", d[so+6:so+8])[0] // 2
            ends = struct.unpack(f">{seg}H", d[so+14:so+14+2*seg]); st = so+16+2*seg
            starts = struct.unpack(f">{seg}H", d[st:st+2*seg]); dl = struct.unpack(f">{seg}h", d[st+2*seg:st+4*seg]); ro = st+4*seg
            for k in range(seg):
                for c in range(starts[k], ends[k]+1):
                    if c == 0xFFFF: continue
                    r = struct.unpack(">H", d[ro+2*k:ro+2*k+2])[0]
                    if r == 0: g = (c + dl[k]) & 0xFFFF
                    else:
                        a = ro+2*k+r+2*(c-starts[k]); g = struct.unpack(">H", d[a:a+2])[0]; g = (g + dl[k]) & 0xFFFF if g else 0
                    s.cmap.setdefault(c, g)
    def contours(s, g):
        d = s.d; o = s.T['glyf'][0] + s.loca[g]
        if s.loca[g] == s.loca[g+1]: return []
        nc = struct.unpack(">h", d[o:o+2])[0]; assert nc >= 0, "composite"
        ends = struct.unpack(f">{nc}H", d[o+10:o+10+2*nc]); npt = ends[-1]+1
        il = struct.unpack(">H", d[o+10+2*nc:o+12+2*nc])[0]; p = o+12+2*nc+il
        fl = []
        while len(fl) < npt:
            f = d[p]; p += 1; fl.append(f)
            if f & 8: r = d[p]; p += 1; fl += [f]*r
        def coords(short, same):
            v, out = 0, []
            nonlocal p
            for f in fl:
                if f & short: dv = d[p]; p += 1; v += dv if f & same else -dv
                elif not f & same: v += struct.unpack(">h", d[p:p+2])[0]; p += 2
                out.append(v)
            return out
        xs = coords(2, 16); ys = coords(4, 32)
        res, a = [], 0
        for e in ends: res.append([(xs[i], ys[i], fl[i] & 1) for i in range(a, e+1)]); a = e+1
        return res
