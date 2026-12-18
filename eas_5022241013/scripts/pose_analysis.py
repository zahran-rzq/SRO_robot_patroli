#!/usr/bin/env python3
import csv
import math
import os
import sys
import numpy as np
import rosbag
import yaml
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from tf.transformations import euler_from_quaternion

bag_path, map_yaml, outdir = sys.argv[1:4]
os.makedirs(outdir, exist_ok=True)
plt.rcParams.update({'font.size': 12, 'axes.grid': True, 'grid.alpha': 0.3, 'savefig.dpi': 200})
SPAWN = (-3.0, 1.0, 0.0)
N_SAMPLES = 8


def yaw_manual(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y ** 2 + q.z ** 2))


def yaw_tf(q):
    return euler_from_quaternion([q.x, q.y, q.z, q.w])[2]


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


odom, amcl = [], []
with rosbag.Bag(bag_path) as bag:
    for topic, m, _ in bag.read_messages(['/odom', '/amcl_pose']):
        p = m.pose.pose
        row = (m.header.stamp.to_sec(), p.position.x, p.position.y, p.orientation, )
        (odom if topic == '/odom' else amcl).append(row)

t0 = odom[0][0]
ot = np.array([r[0] for r in odom]) - t0
ox = np.array([r[1] for r in odom])
oy = np.array([r[2] for r in odom])
oyaw = np.array([yaw_manual(r[3]) for r in odom])
at = np.array([r[0] for r in amcl]) - t0
ax_ = np.array([r[1] for r in amcl])
ay = np.array([r[2] for r in amcl])
ayaw = np.array([yaw_manual(r[3]) for r in amcl])

print('odom awal: x=%.3f y=%.3f yaw=%.3f' % (ox[0], oy[0], oyaw[0]))
if math.hypot(ox[0] - SPAWN[0], oy[0] - SPAWN[1]) < 0.5:
    # odom already starts at the spawn pose, i.e. aligned with world/map
    mx, my, myaw = ox, oy, oyaw
else:
    c, s = math.cos(SPAWN[2]), math.sin(SPAWN[2])
    mx = SPAWN[0] + c * ox - s * oy
    my = SPAWN[1] + s * ox + c * oy
    myaw = wrap(oyaw + SPAWN[2])

idx = np.linspace(0, len(odom) - 1, N_SAMPLES).astype(int)
yaw_rows = []
cmp_rows = []
for i in idx:
    q = odom[i][3]
    ym, yt = yaw_manual(q), yaw_tf(q)
    yaw_rows.append([ot[i], q.z, q.w, ym, yt, ym - yt])
    j = int(np.argmin(np.abs(at - ot[i])))
    dyaw = wrap(ayaw[j] - myaw[i])
    cmp_rows.append([ot[i], ax_[j], ay[j], ayaw[j], mx[i], my[i], myaw[i],
                     ax_[j] - mx[i], ay[j] - my[i], math.hypot(ax_[j] - mx[i], ay[j] - my[i]), dyaw])


def save(name, header, rows):
    with open(os.path.join(outdir, name), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows([['%.6f' % v for v in r] for r in rows])
    print(name)
    print('\t'.join(header))
    for r in rows:
        print('\t'.join('%.4f' % v for v in r))


save('yaw_table.csv', ['t', 'qz', 'qw', 'yaw_manual', 'yaw_tf', 'diff'], yaw_rows)
save('odom_vs_amcl.csv', ['t', 'amcl_x', 'amcl_y', 'amcl_yaw', 'odom_x', 'odom_y', 'odom_yaw',
                          'dx', 'dy', 'pos_err', 'yaw_err'], cmp_rows)

ix = np.interp(at, ot, mx)
iy = np.interp(at, ot, my)
iyaw = np.interp(at, ot, np.unwrap(myaw))
perr = np.hypot(ax_ - ix, ay - iy)
yerr = np.degrees(wrap(ayaw - iyaw))
print('pos err: mean %.3f m, max %.3f m, akhir %.3f m' % (perr.mean(), perr.max(), perr[-1]))
print('yaw err: mean abs %.2f deg, max abs %.2f deg' % (np.abs(yerr).mean(), np.abs(yerr).max()))

with open(map_yaml) as f:
    my_ = yaml.safe_load(f)
img = np.array(Image.open(os.path.join(os.path.dirname(map_yaml), my_['image'])))
res = my_['resolution']
ox0, oy0 = my_['origin'][:2]
extent = [ox0, ox0 + img.shape[1] * res, oy0, oy0 + img.shape[0] * res]

pts_file = os.path.join(os.path.dirname(os.path.dirname(map_yaml)), 'config', 'patrol_points.yaml')
with open(pts_file) as f:
    pts = yaml.safe_load(f)

fig, ax = plt.subplots(figsize=(11, 8))
ax.imshow(img, cmap='gray', extent=extent, origin='upper')
ax.plot(mx, my, '--', color='#E69F00', lw=2, label='odom (dashed, orange)')
ax.plot(ax_, ay, '-', color='#0072B2', lw=1.5, label='amcl (solid, blue)')
k = max(1, len(mx) // 40)
ax.quiver(mx[::k], my[::k], np.cos(myaw[::k]), np.sin(myaw[::k]), color='#E69F00', scale=40, width=0.003, zorder=4)
k = max(1, len(ax_) // 40)
ax.quiver(ax_[::k], ay[::k], np.cos(ayaw[::k]), np.sin(ayaw[::k]), color='#0072B2', scale=40, width=0.003, zorder=4)
for n, p in enumerate(pts['points'], 1):
    ax.plot(p['x'], p['y'], 'D', ms=11, mfc='#CC79A7', mec='k', zorder=5, label='titik patroli' if n == 1 else None)
    ax.annotate(str(n), (p['x'], p['y']), xytext=(8, 8), textcoords='offset points', fontsize=13, fontweight='bold',
                bbox=dict(fc='white', ec='none', alpha=0.8, pad=1), zorder=6)
ax.plot(*SPAWN[:2], 's', ms=12, mfc='#009E73', mec='k', zorder=5, label='home')
ax.set_xlim(-8, 8)
ax.set_ylim(-4.5, 6)
ax.set_xlabel('x (m)')
ax.set_ylabel('y (m)')
ax.set_title('Trajektori odom vs amcl (frame map)')
ax.legend(loc='lower right')
fig.tight_layout()
fig.savefig(os.path.join(outdir, 'trajectory.png'))

fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
a1.plot(at, perr, '-', color='#0072B2', lw=1.8)
a1.set_ylabel('error posisi (m)')
a1.set_title('Selisih amcl terhadap odom')
a2.plot(at, yerr, '--', color='#E69F00', lw=1.8)
a2.set_ylabel('error yaw (derajat)')
a2.set_xlabel('waktu sejak awal bag (s)')
fig.tight_layout()
fig.savefig(os.path.join(outdir, 'pose_error.png'))
