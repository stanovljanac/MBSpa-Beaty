"""python preview.py <room> [samples] [width]: quick Cycles still of one room."""
import sys
from lib import *
import rooms
name = sys.argv[1]
samples = int(sys.argv[2]) if len(sys.argv) > 2 else 48
w = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
reset(7)
rooms.ROOMS[name]()
camera()
setup(samples, w, int(w * 0.72))
shot(os.path.join(os.environ["SPA_OUT"], f"prev_{name}.png"))
print("tris", sum(len(o.data.loop_triangles) or len(o.data.polygons) * 2 for o in bpy.data.objects if o.type == "MESH"))
