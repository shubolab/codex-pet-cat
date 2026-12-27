"""Animate the original rigs in memory. Never change or save the .blend files."""

import argparse
import sys
from math import acos, atan2, cos, degrees, hypot, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

parser = argparse.ArgumentParser()
parser.add_argument("destination", type=Path)
parser.add_argument("--only", nargs="+", help="row numbers, or row:column")
parser.add_argument("--samples", type=int, help="samples per pixel (8, or 5 for Yaoling)")
parser.add_argument("--size", type=int, help="square render size (640, or 480 for Yaoling)")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
scene = bpy.context.scene
(rig,) = [o for o in scene.objects if o.type == "ARMATURE"]
if "YIYI" in rig.name:
    cat = "yiyi"
elif rig.name == "YAOLING • Rig":
    cat = "yaoling"
elif rig.name == "Xiaomi_Rig":
    cat = "xiaomi"
else:
    raise ValueError(f"Unknown armature {rig.name}")

# Yiyi and Yaoling share the same portrait skeleton, but differ in pose and framing.
portrait = cat in ("yiyi", "yaoling")
if args.samples is None:
    args.samples = 5 if cat == "yaoling" else 8
if args.size is None:
    args.size = 480 if cat == "yaoling" else 640
out = args.destination.resolve() / cat
out.mkdir(exist_ok=True, parents=True)
scene.frame_set(1)
rig.animation_data_clear()
scene.objects["Paper" if portrait else "Shadow floor"].hide_render = True
scene.render.engine = "CYCLES"
scene.render.film_transparent = True
scene.render.use_persistent_data = True
scene.render.resolution_x = scene.render.resolution_y = args.size
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.color_depth = "8"
scene.render.use_border = False
scene.render.use_stamp = False
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.cycles.use_adaptive_sampling = False
scene.cycles.seed = 127
scene.view_settings.exposure += {"yiyi": 0.24, "xiaomi": 0.36, "yaoling": 0.19}[cat]
cam = scene.camera
cam.data.type = "ORTHO"
if cat == "yaoling":
    cam.data.dof.use_dof = False
cam.data.shift_x = cam.data.shift_y = 0
bones = rig.pose.bones
rest = {p.name: p.bone.matrix_local.to_quaternion() for p in bones}


def free_paws(obj, stride):
    """Remove torso influence on the lower legs of the portrait rigs.

    A paw has to travel with its own limb even on the inside of the toes.
    Assign the whole guard hair the same weights as its root. The existing
    lower-leg joints have nonzero weights, normalized by the armature.
    """
    import numpy as np

    verts = obj.data.vertices
    coords = np.empty(len(verts) * 3, dtype="f")
    verts.foreach_get("co", coords)
    x, y, z = coords.reshape(-1, 3)[::stride].T
    below = (z < 0.096) & (np.abs(y) > 0.043)
    idx = np.flatnonzero(np.repeat(below, stride)).tolist()
    for name in ("Hips", "Spine", "Chest"):
        if name in obj.vertex_groups:
            obj.vertex_groups[name].remove(idx)
    # Replace the small remaining paw weights explicitly so no vertices
    # can be stranded between the torso and a moving foot.
    for sign, side in ((1, "L"), (-1, "R")):
        for near, prefix, pivot, width in (
            (y < 0, "Fore", 0.0186, 0.014),
            (y > 0, "Hind", 0.0194, 0.018),
        ):
            paw = obj.vertex_groups[prefix + "Paw." + side]
            wrist = obj.vertex_groups[prefix + ("Wrist." if prefix == "Fore" else "Hock.") + side]
            mask = below & (x * sign > 0) & near & (z < pivot + width / 2)
            t = np.clip(0.5 + (z - pivot) / width, 0, 1)
            weights = np.rint(128 * t * t * (3 - 2 * t)).astype(int)
            ids = np.flatnonzero(mask)
            ids = ids[np.argsort(weights[ids])]
            for block in np.split(ids, np.flatnonzero(np.diff(weights[ids])) + 1):
                if not len(block):
                    continue
                frac = float(weights[block[0]]) / 128
                vertices = (block[:, None] * stride + np.arange(stride)).ravel().tolist()
                paw.add(vertices, 1 - frac, "REPLACE")
                wrist.add(vertices, frac, "REPLACE")


if portrait:
    free_paws(scene.objects[f"{cat.upper()} • Body"], 1)
    free_paws(scene.objects["Fur • Coat"], 3)


def camera(azimuth):
    angle = radians(azimuth)
    target = Vector((0.0, -0.015, 0.205))
    cam.location = target + 2.4 * Vector((sin(angle), -cos(angle), 0.14))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def rotation(x=0.0, y=0.0, z=0.0):
    return (
        Quaternion((0, 0, 1), radians(z))
        @ Quaternion((1, 0, 0), radians(x))
        @ Quaternion((0, 1, 0), radians(y))
    )


def apply(angles, height):
    """Set absolute joint rotations expressed in rest-space axes, in degrees."""
    for pb in bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis.identity()
        if pb.name in angles:
            basis = rest[pb.name]
            parent = angles.get(pb.parent.name, Quaternion()) if pb.parent else Quaternion()
            pb.rotation_quaternion = basis.inverted() @ parent.inverted() @ angles[pb.name] @ basis
        else:
            pb.rotation_quaternion = Quaternion()
    bones["Root"].location = rest["Root"].inverted() @ Vector((0, 0, height))
    bpy.context.view_layer.update()


# The two rigs use distinct bone names and rest positions, in metres.
front = (
    ("ForeUpper", "ForeLower", "ForeWrist", "ForePaw")
    if portrait
    else ("UpperArm", "Forearm", "Wrist", "FrontPaw")
)
rear = (
    ("HindThigh", "HindShin", "HindHock", "HindPaw")
    if portrait
    else ("Thigh", "Shin", "Hock", "HindPaw")
)


def leg(q, parts, side, reach, lift, drop, flex=0.0):
    """Solve from shoulder/hip to carpus/hock in the sagittal plane.

    A positive reach moves the paw forward. Compensate for the trunk's
    displacement so a supporting paw stays on the ground.
    """
    upper, lower, wrist, paw = [p + "." + side for p in parts]
    start, joint, end = [bones[p].bone.head_local for p in (upper, lower, wrist)]
    v1, v2 = joint - start, end - joint
    a, b = hypot(v1.y, v1.z), hypot(v2.y, v2.z)
    y, z = end.y - start.y - reach, end.z - start.z + lift + drop
    length = min(a + b, max(abs(a - b) + 1e-6, hypot(y, z)))
    axis = atan2(y, -z)
    sign = 1 if parts == front else -1

    def bend(u, v):
        return acos(max(-1, min(1, (length**2 + u**2 - v**2) / (2 * length * u))))

    q[upper] = rotation(degrees(axis + sign * bend(a, b) - atan2(v1.y, -v1.z)))
    q[lower] = rotation(degrees(axis - sign * bend(b, a) - atan2(v2.y, -v2.z)))
    q[wrist] = rotation(flex)
    q[paw] = rotation(flex * 0.80)


def pose(row, i):
    angle = {"yiyi": 13, "xiaomi": 7, "yaoling": 14}[cat]
    yaw, pitch, tilt = angle, -7, 0
    ears = flick = sweep = swish = 0.0
    drop = rise = 0.0
    q = {}
    paws = {}
    if row == 0:
        # Paired ear twitch, a small head dip, tail following with a delay.
        if cat == "yaoling":
            pitch += (0, -4, -5, -1, 3, 1)[i]
            tilt = (0, 4, 7, 5, 0, -1)[i]
            yaw += (0, -3, -6, -4, 2, 1)[i]
            sweep = (0, 4, 11, 15, 9, 3)[i]
            flick = (0, 1, 11, 4, 1, 0)[i]
        else:
            pitch += (0, -2, 0, 4, 2, 0)[i]
            yaw += (0, 3, 4, 1, -2, -1)[i] * (1 if portrait else -1)
            sweep = (0, 7, 12, 9, 5, 2)[i]
            flick = (0, 2, 14, 6, 0, 0)[i]
        swish = (0, 3, 8, 5, -3, -2)[i]
    elif row in (1, 2):
        # Diagonal trot. Change camera for the other side, never flip markings.
        angle = -46 if row == 1 else 39
        phase = tau * i / 8
        yaw = angle * 0.12
        pitch = 4 + 4 * cos(phase * 2)
        ears = 7
        sweep, swish = 12 * sin(phase), 10 * cos(phase)
        drop = 0.013 - 0.006 * cos(2 * phase)
        for side, offset in [("L", 0), ("R", 4)]:
            for parts in (front, rear):
                step = (i + offset + (4 if parts == rear else 0)) % 8
                reach = (0.066, 0.034, 0, -0.034, -0.066, -0.042, 0.006, 0.055)[step]
                lift = (0.010, 0, 0, 0, 0.010, 0.038, 0.057, 0.038)[step]
                flex = (0, 0, 0, 0, 9, 31, 26, 10)[step]
                paws[parts, side] = (reach, lift, flex)
    elif row == 3:
        # Reach up, then alternately open and curl the paw.
        side = "L" if portrait else "R"
        if cat == "yaoling":
            tilt = (2, -10, -6, -11)[i]
            flick = (0, 4, 10, 3)[i]
        else:
            tilt = (0, -9, -4, -8)[i] * (1 if portrait else -1)
        pitch -= (0, 6, 3, 5)[i]
        sweep = (0, -5, 4, 2)[i]
        paws[front, side] = (
            (0.055, 0.039, 14),
            (0.115, 0.125, -22),
            (0.099, 0.092, 32),
            (0.110, 0.119, -14),
        )[i]
    elif row == 4:
        # Compress, leave the ground, tuck, extend, absorb the landing.
        drop = (0.036, 0, 0, 0, 0.014)[i]
        rise = (0, 0.022, 0.050, 0.021, 0)[i]
        pitch += (11, -8, 4, 13, 6)[i]
        ears = (11, 6, 2, 6, 9)[i]
        sweep = (6, -8, -14, -6, 3)[i]
        for side in ("L", "R"):
            paws[front, side] = (
                (0, 0, 0),
                (0.052, 0.047, 8),
                (0.037, 0.062, 32),
                (0.035, 0.018, 6),
                (0, 0, 0),
            )[i]
            paws[rear, side] = (
                (0, 0, 0),
                (-0.033, 0.008, 15),
                (0.005, 0.055, 18),
                (0.024, 0.026, 6),
                (0, 0, 0),
            )[i]
    elif row == 5:
        # Flatten both ears and sink into a disappointed bow.
        h = (0, 0.35, 0.82, 1, 1, 0.90, 0.62, 0.22)[i]
        pitch += h * 35
        ears, drop, sweep = h * 37, h * 0.023, h * 8
        yaw += (0, -5, -10, 0, 10, 0, -7, 0)[i]
    elif row == 6:
        h = (0, 0.52, 1, 1.16, 0.85, 0.28)[i]
        pitch -= h * 15
        tilt = h * {"yiyi": 19, "xiaomi": -19, "yaoling": 17}[cat]
        yaw -= h * {"yiyi": 10, "xiaomi": -10, "yaoling": 11}[cat]
        paws[front, "R" if portrait else "L"] = (0.032 * h, 0.044 * h, 23 * h)
        flick, sweep = 8 * h, -6 * h
    elif row == 7:
        # Knead in place while concentrating on the area below the nose.
        phase = tau * i / 6
        pitch = 12 - 4 * cos(phase * 2)
        yaw += 6 * cos(phase)
        drop = 0.010
        for side, sign in [("L", 1), ("R", -1)]:
            h = 0.5 + 0.5 * sign * cos(phase)
            paws[front, side] = (0.042 - 0.016 * h, 0.053 * h, 18 * h)
        swish = 8 * sin(phase)
    elif row == 8:
        yaw += (-18, -9, 4, 19, 14, -5)[i]
        pitch += (8, 12, 15, 10, 18, 9)[i]
        tilt = (-7, -5, 0, 9, 5, 0)[i]
        ears = (1, 4, 7, 3, 6, 1)[i]
        sweep = (0, 4, 8, 4, 0, -4)[i]
    else:
        theta = tau * ((row - 9) * 8 + i) / 16
        yaw += 32 * sin(theta)
        pitch -= 25 * cos(theta)

    # Xiaomi's horizontal tail curl appears on the near side of this camera.
    # Aim a little farther back and leave overscan *before* fitting the strip.
    wide = cat == "xiaomi" and row == 2
    cam.data.ortho_scale = 0.655 if cat == "yaoling" else 0.64
    cam.data.shift_x = 0.055 if wide else 0
    if wide:
        cam.data.ortho_scale = 0.78
        angle, yaw = 27, -8
    camera(angle)
    q["Neck"] = rotation(pitch * 0.32, 0, yaw * 0.32)
    q["Head"] = rotation(pitch, tilt, yaw)
    for side, sign in [("L", 1), ("R", -1)]:
        q["Ear." + side] = q["Head"] @ rotation(
            ears * 0.55, ears * sign + (flick if sign == 1 else 0)
        )
        for parts in (front, rear):
            if drop or (parts, side) in paws:
                reach, lift, flex = paws.get((parts, side), (0, 0, 0))
                leg(q, parts, side, reach, lift, drop, flex)
    for k in range(8):
        f = (k + 1) / 8
        base = -14 if portrait else 0
        if row == 2:
            # Keep the near-side tail in the clear on the leftward pass.
            base = 0 if portrait else -29
        q[f"Tail.{k + 1:02}"] = rotation(0, base + sweep * f, swish * f)
    apply(q, rise - drop)


counts = (6, 8, 8, 4, 5, 8, 6, 6, 6, 8, 8)
# Preview the most demanding reaches and landings first.
for row in (3, 4, 0, 1, 2, 5, 6, 7, 8, 9, 10):
    count = counts[row]
    for i in range(count):
        if args.only and str(row) not in args.only and f"{row}:{i}" not in args.only:
            continue
        pose(row, i)
        scene.render.filepath = str(out / f"{row:02}-{i:02}.png")
        bpy.ops.render.render(write_still=True)
