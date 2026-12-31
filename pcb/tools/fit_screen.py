"""Planar screening only. Run with Python 3 and NumPy. No source photographs required."""
import csv
import json
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[1]
folder = root / 'mechanical'
profile = json.loads((folder / 'profile.json').read_text())


def table(name):
    with (folder / name).open() as stream:
        return list(csv.DictReader(stream))


def predict(src, dst, query):
    # Normalized Direct Linear Transform, one projective map per image.
    def normalize(a):
        offset = a.mean(axis=0)
        scale = np.sqrt(((a - offset)**2).sum(axis=1).mean()/2)
        t = np.array([[1,0,-offset[0]], [0,1,-offset[1]], [0,0,scale]]) / scale
        return (a - offset)/scale, t
    src, before = normalize(src)
    dst, after = normalize(dst)
    rows = []
    for (x,y),(u,v) in zip(src,dst):
        rows.extend(([x,y,1,0,0,0,-u*x,-u*y,-u],
                     [0,0,0,x,y,1,-v*x,-v*y,-v]))
    _, _, vt = np.linalg.svd(rows, full_matrices=False)
    mat = np.linalg.inv(after) @ vt[-1].reshape(3,3) @ before
    homogeneous = np.column_stack((query,np.ones(len(query)))) @ mat.T
    return homogeneous[:,:2]/homogeneous[:,2:]


def main():
    keys = table('keys.csv')
    obs = table('observations.csv')
    n = len(keys)
    if n != 50 or [o['feature'] for o in obs[:n]] != [k['ref'] for k in keys]:
        raise ValueError('Inspect switch indexing')
    target = np.array([[float(k['x_mm']),float(k['y_mm'])] for k in keys])
    print('Screen only. All distances in nominal board mm.')
    data = []
    for view in ('a','b'):
        px = np.array([[float(o[view+'_x_px']),float(o[view+'_y_px'])] for o in obs])
        # Do not use a key to predict its own position.
        results = []
        for i in range(n):
            mask = np.arange(n) != i
            results.append(predict(px[:n][mask],target[mask],px[i:i+1])[0])
        error = np.linalg.norm(np.array(results)-target,axis=1)
        posts = predict(px[:n],target,px[n:])
        data.append((results,error,posts))
        i = int(error.argmax())
        print(f"{view.upper()}  median {np.median(error):.2f}  max {error[i]:.2f}  {keys[i]['legend']}")
        for (x,y,d), xy, o in zip(profile['holes'], posts, obs[n:]):
            dist = np.linalg.norm(xy - [x,y])
            print(f"  {o['feature']:<14} offset {dist:.2f}  radius left {d/2-dist:.2f}")
    with (root/'checks/fit-screen.csv').open('w') as stream:
        out = csv.writer(stream,lineterminator='\n')
        out.writerow(['feature','legend','A_x_mm','A_y_mm','A_error_mm',
                      'B_x_mm','B_y_mm','B_error_mm'])
        for i,o in enumerate(obs):
            row = [o['feature'],keys[i]['legend'] if i<n else '']
            for results, error, posts in data:
                x,y = results[i] if i<n else posts[i-n]
                row.extend([f'{x:.2f}',f'{y:.2f}',f'{error[i]:.2f}' if i<n else ''])
            out.writerow(row)


if __name__ == '__main__':
    main()
