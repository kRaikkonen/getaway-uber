# The two photographed skies as small pictures: upper hemisphere, 4096 x 1024 (equirect, top row = zenith), c -> (c/(c+1))^(1/2.2).
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import numpy as np, cv2
for name, src, w, clampv in [('day', 'public/sky/sky_kloofendal_48d_sky.hdr', 4096, 30.0), ('cloud', 'public/sky/overcast_sky.hdr', 4096, 12.0)]:
    im = cv2.imread(src, cv2.IMREAD_UNCHANGED).astype(np.float32)
    h, W = im.shape[:2]; im = im[: h // 2]
    im = cv2.resize(im, (w, w // 4), interpolation=cv2.INTER_AREA)
    y = im @ np.array([0.0722, 0.7152, 0.2126], np.float32)
    print(name, im.shape, 'median', np.median(y), 'p90', np.percentile(y, 90), 'max', y.max())
    sun = np.unravel_index(y.argmax(), y.shape); print(' sun at u', sun[1] / w, 'elev', 90 - 90 * sun[0] / (w / 4))
    k = np.minimum(1, clampv / np.maximum(y, 1e-4))[..., None]; im = im * k
    out = (im / (im + 1)) ** (1 / 2.2)
    out = np.clip(out * 255 + np.random.default_rng(1).uniform(-.5, .5, out.shape), 0, 255).astype(np.uint8)
    cv2.imwrite(f'public/render/sky_{name}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 90])
