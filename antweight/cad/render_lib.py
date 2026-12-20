import sys, math
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from model_v2 import *
from cadquery.occ_impl.exporters.svg import getPaths
from cadquery.occ_impl.shapes import Shape, Compound, TOLERANCE
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector

def norm(v): l=math.sqrt(sum(c*c for c in v)); return tuple(c/l for c in v)
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a,b): return sum(x*y for x,y in zip(a,b))

VIEWS = {
 "front": ((1,0,0),(0,1,0)),
 "side":  ((0,-1,0),(1,0,0)),
 "plan":  ((0,0,1),(0,1,0)),
}
def iso_dir(N):
    N=norm(N); Vx=norm(cross((0,0,1),N)); return (N,Vx)

def hlr(shape, N, Vx):
    algo=HLRBRep_Algo(); algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*N),gp_Dir(*Vx))))
    algo.Update(); algo.Hide()
    h=HLRBRep_HLRToShape(algo)
    vis=[c for c in (h.VCompound(),h.Rg1LineVCompound(),h.OutLineVCompound()) if not c.IsNull()]
    hid=[c for c in (h.HCompound(),h.OutLineHCompound()) if not c.IsNull()]
    for e in vis+hid: BRepLib.BuildCurves3d_s(e,TOLERANCE)
    vis=[Shape(x) for x in vis]; hid=[Shape(x) for x in hid]
    hp,vp=getPaths(vis,hid)
    bb=Compound.makeCompound(vis+hid).BoundingBox()
    return vp,hp,bb

class View:
    def __init__(s, shape, N, Vx, cx, cy, scale, hidden=True):
        s.N=norm(N); s.Vx=norm(Vx); s.Vy=cross(s.N,s.Vx)
        s.vp,s.hp,s.bb=hlr(shape,s.N,s.Vx)
        s.scale=scale
        # centra il bbox su (cx,cy)
        mx=(s.bb.xmin+s.bb.xmax)/2; my=(s.bb.ymin+s.bb.ymax)/2
        s.ox=cx-mx*scale; s.oy=cy+my*scale
        s.hidden=hidden
    def p(s,P):
        u=dot(P,s.Vx); v=dot(P,s.Vy)
        return (s.ox+u*s.scale, s.oy-v*s.scale)
    def svg(s):
        sw=0.55/s.scale
        g=f'<g transform="translate({s.ox:.2f},{s.oy:.2f}) scale({s.scale},{-s.scale})" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        if s.hidden:
            g+=f'<g stroke="#666" stroke-width="{sw*0.8:.4f}" stroke-dasharray="{3/s.scale:.3f},{2/s.scale:.3f}">'+''.join(f'<path d="{p}"/>' for p in s.hp)+'</g>'
        g+=f'<g stroke="#000" stroke-width="{sw*1.6:.4f}">'+''.join(f'<path d="{p}"/>' for p in s.vp)+'</g></g>'
        return g

FONT='font-family="DejaVu Sans, Arial, sans-serif"'
def label(view, P, n, dx, dy):
    x,y=view.p(P); lx,ly=x+dx,y+dy
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.8" fill="#000"/>'
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="#000" stroke-width="0.6"/>'
            f'<text x="{lx+(3 if dx>=0 else -3):.1f}" y="{ly+4:.1f}" font-size="13" {FONT} text-anchor="{"start" if dx>=0 else "end"}">{n}</text>')

def dim(view, P1, P2, off, text, horizontal=True):
    (x1,y1),(x2,y2)=view.p(P1),view.p(P2)
    s=''
    if horizontal:
        yy=min(y1,y2)+off if off>0 else min(y1,y2)+off
        yy=(max(y1,y2)+off) if off>0 else (min(y1,y2)+off)
        s+=f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="#444" stroke-width="0.4"/>'
        s+=f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{x2:.1f}" y2="{yy:.1f}" stroke="#444" stroke-width="0.4"/>'
        s+=f'<line x1="{x1:.1f}" y1="{yy:.1f}" x2="{x2:.1f}" y2="{yy:.1f}" stroke="#444" stroke-width="0.5" marker-start="url(#a)" marker-end="url(#a)"/>'
        s+=f'<text x="{(x1+x2)/2:.1f}" y="{yy-3:.1f}" font-size="11" {FONT} text-anchor="middle">{text}</text>'
    else:
        xx=(max(x1,x2)+off) if off>0 else (min(x1,x2)+off)
        s+=f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{xx:.1f}" y2="{y1:.1f}" stroke="#444" stroke-width="0.4"/>'
        s+=f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{xx:.1f}" y2="{y2:.1f}" stroke="#444" stroke-width="0.4"/>'
        s+=f'<line x1="{xx:.1f}" y1="{y1:.1f}" x2="{xx:.1f}" y2="{y2:.1f}" stroke="#444" stroke-width="0.5" marker-start="url(#a)" marker-end="url(#a)"/>'
        s+=f'<text x="{xx+4:.1f}" y="{(y1+y2)/2+4:.1f}" font-size="11" {FONT}>{text}</text>'
    return s

W,H=1400,990
def sheet(title, subtitle, body, legend, tav, quad=True):
    defs='<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,2 L10,5 L0,8 z" fill="#444"/></marker></defs>'
    frame=(f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="#000" stroke-width="1.5"/>'+
           (f'<line x1="700" y1="20" x2="700" y2="{H-20}" stroke="#bbb" stroke-width="0.5" stroke-dasharray="6,4"/>'
           f'<line x1="20" y1="495" x2="{W-20}" y2="495" stroke="#bbb" stroke-width="0.5" stroke-dasharray="6,4"/>' if quad else ''))
    # cartiglio in basso a destra? -> in basso a sinistra sotto pianta per non coprire l'iso
    tb_x,tb_y,tb_w=W-430, H-20-(26+16*len(legend)+52), 410
    tb_h=H-20-tb_y
    tb=(f'<rect x="{tb_x}" y="{tb_y}" width="{tb_w}" height="{tb_h}" fill="#fff" stroke="#000" stroke-width="1"/>'
        f'<text x="{tb_x+10}" y="{tb_y+22}" font-size="15" font-weight="bold" {FONT}>{title}</text>'
        f'<text x="{tb_x+10}" y="{tb_y+40}" font-size="11" {FONT}>{subtitle}</text>'
        f'<line x1="{tb_x}" y1="{tb_y+50}" x2="{tb_x+tb_w}" y2="{tb_y+50}" stroke="#000" stroke-width="0.6"/>')
    for i,(n,t) in enumerate(legend):
        tb+=f'<text x="{tb_x+12}" y="{tb_y+68+16*i}" font-size="11.5" {FONT}><tspan font-weight="bold">{n}</tspan>  {t}</text>'
    tb+=f'<text x="{tb_x+tb_w-10}" y="{tb_y+22}" font-size="12" text-anchor="end" {FONT}>{tav}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>{defs}{frame}{body}{tb}</svg>'

def qlabel(x,y,t): return f'<text x="{x}" y="{y}" font-size="13" font-style="italic" {FONT}>{t}</text>'

