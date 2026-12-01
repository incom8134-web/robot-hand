"""Remove the InMoov engraving from topsurface6 by lifting the existing upper-surface
vertices to the morphologically closed dome. No patch, no seam, no added branding."""
import numpy as np, trimesh, os
from scipy import ndimage as ndi
SRC="/mnt/user-data/uploads/Left Hand robot InMoov - 18939/files"
OUT="/root/work/v2/out"
BAND=dict(x0=-15.0,x1=5.0,y0=-45.0,y1=23.0)   # measured InMoov engraving footprint
FEATHER=7.0
src=trimesh.load(os.path.join(SRC,"topsurface6.stl"),force="mesh")
bodies=sorted(src.split(only_watertight=False),key=lambda b:-b.volume)
palm=bodies[0].copy()
V=palm.vertices.copy(); N=palm.vertex_normals
# dome from the measured upper surface, grooves closed out
P=V[N[:,2]>0.30]
S=0.8
x0,x1=P[:,0].min()-3,P[:,0].max()+3; y0,y1=P[:,1].min()-3,P[:,1].max()+3
nx=int((x1-x0)/S)+1; ny=int((y1-y0)/S)+1
H=np.full((ny,nx),-1e9)
np.maximum.at(H,(np.clip(((P[:,1]-y0)/S).astype(int),0,ny-1),
                 np.clip(((P[:,0]-x0)/S).astype(int),0,nx-1)),P[:,2])
known=H>-1e8
H=H[tuple(ndi.distance_transform_edt(~known,return_distances=False,return_indices=True))]
K=int(round(5.0/S))|1
D=ndi.grey_closing(H,size=(K,K)); D=ndi.gaussian_filter(D,sigma=1.3); D=np.maximum(D,H)
def dome(x,y):
    return ndi.map_coordinates(D,[np.clip((y-y0)/S,0,ny-1.001),np.clip((x-x0)/S,0,nx-1.001)],order=1,mode="nearest")
# feathered weight over the band
def w(a,lo,hi):
    return np.clip(np.minimum((a-(lo-FEATHER))/FEATHER,((hi+FEATHER)-a)/FEATHER),0,1)
up=N[:,2]>0.20
wt=w(V[:,0],BAND["x0"],BAND["x1"])*w(V[:,1],BAND["y0"],BAND["y1"])
wt=np.where(up,wt,0.0)
target=dome(V[:,0],V[:,1])
lift=np.maximum(target-V[:,2],0.0)*wt
moved=int((lift>0.05).sum())
V[:,2]+=lift
palm.vertices=V
palm.merge_vertices()
palm.update_faces(palm.nondegenerate_faces(height=1e-5))
palm.remove_unreferenced_vertices()
trimesh.repair.fix_normals(palm)
print(f"vertices lifted: {moved}  max lift {lift.max():.2f} mm  watertight {palm.is_watertight}  vol {palm.volume/1000:.1f} cm3")
final=trimesh.util.concatenate([palm]+bodies[1:])
final.export(f"{OUT}/palm_top_clean.stl")
print("extents",np.round(final.extents,2),"(stock was [94.8 108.3 13.73])")
