# glTF -> CGFX via pycgfx, then force the spin bone to a plain linear Y rotation 0..2pi.
import sys, math
sys.path.insert(0, '/tmp/src/pycgfx')
import gltflib, main as P
from cgfx.canm import StepLinear64Key, CANMBoneTransform
_rs = CANMBoneTransform.refresh_struct
def _rs2(self):
    _rs(self); self.flags |= 0x400000   # slot 6 (RotationW) inexistent, as in official files
CANMBoneTransform.refresh_struct = _rs2
src, dst = sys.argv[1], sys.argv[2]
g = gltflib.GLTF.load(src, load_file_resources=True)
c = P.convert_gltf(g)
anim = c.data.skeletal_animations['COMMON']
bone = anim.member_animations_data['spin']
seg = bone.rot_y.segments[0]
end = seg.end_frame; n = len(seg.keys)
seg.keys = [StepLinear64Key(end * i / (n - 1), 2 * math.pi * i / (n - 1)) for i in range(n)]
bone.rot_x = 0.0; bone.rot_z = 0.0
print('frames', anim.frame_size, 'end', end, 'keys', n, 'looping', anim.looping)
data = P.write(c)
open(dst, 'wb').write(data)
print('wrote', dst, len(data), 'bytes')
