"""
Prepara dataset HARV v1 sin fuga espacial y sin cajas artificiales `fallback`.
- Train: ForestGEO 2019 (detection_method == 'deepforest'), bloque Oeste [731600, 732000]
- Val:   ForestGEO 2019 (detection_method == 'deepforest'), bloque Este [732055, 732300]
         (buffer de 55 m entre train y val; stride=512 sin solape para evaluación limpia)
- Test:  Parcelas hand_polygon 2019 disjuntas de ForestGEO, con máscara gris neutra
         fuera de la zona anotada (union + 1.5 m) para evitar falsos positivos por
         árboles vecinos fuera de parcela.

Uso:
    .venv_yolo/bin/python src/prepare_harv_v1.py
"""
from pathlib import Path
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.windows import Window, from_bounds
from rasterio.features import geometry_mask
from shapely.geometry import box
from PIL import Image
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT = Path(__file__).resolve().parents[1]
GPKG = ROOT / "data/raw/neon/neon_crowns_dta.gpkg"
ORTHO_DIR = ROOT / "data/neon/ortho/HARV/2019"
OUT = ROOT / "data/harv_yolo_v1"

PATCH = 512
RES = 0.1
PATCH_M = PATCH * RES  # 51.2 m
TRAIN_STRIDE = 256
VAL_STRIDE = 512
MIN_TREES = 10
MIN_IOA = 0.40  # fracción mínima de la caja original dentro del parche
MIN_BOX_PX = 6

TILES = {
    731000: ORTHO_DIR / "2019_HARV_6_731000_4713000_image.tif",
    732000: ORTHO_DIR / "2019_HARV_6_732000_4713000_image.tif",
}


def clip_boxes_to_patch(df, left, bottom, right, top):
    """Recorta cajas al parche y filtra fragmentos muy pequeños en los bordes."""
    patch_poly = box(left, bottom, right, top)
    cand = df.cx[left:right, bottom:top]
    lines = []
    for geom in cand.geometry:
        gminx, gminy, gmaxx, gmaxy = geom.bounds
        orig_area = max((gmaxx - gminx) * (gmaxy - gminy), 1e-6)
        inter = box(gminx, gminy, gmaxx, gmaxy).intersection(patch_poly)
        if inter.is_empty or (inter.area / orig_area) < MIN_IOA:
            continue
        x1 = max(0.0, min(1.0, (inter.bounds[0] - left) / (right - left)))
        x2 = max(0.0, min(1.0, (inter.bounds[2] - left) / (right - left)))
        y1 = max(0.0, min(1.0, (top - inter.bounds[3]) / (top - bottom)))
        y2 = max(0.0, min(1.0, (top - inter.bounds[1]) / (top - bottom)))
        if (x2 - x1) * PATCH < MIN_BOX_PX or (y2 - y1) * PATCH < MIN_BOX_PX:
            continue
        xc, yc = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        w, h = x2 - x1, y2 - y1
        lines.append(f"0 {xc:.6f} {yc:.6f} {w:.6f} {h:.6f}")
    return lines


def extract_grid_split(split, df, tile_easting, x_min, x_max, y_min, y_max, stride):
    tif = TILES[tile_easting]
    n_imgs = n_boxes = 0
    with rasterio.open(tif) as src:
        col_start = int(round((x_min - src.transform.c) / src.transform.a))
        col_end = int(round((x_max - src.transform.c) / src.transform.a)) - PATCH
        row_start = int(round((src.transform.f - y_max) / abs(src.transform.e)))
        row_end = int(round((src.transform.f - y_min) / abs(src.transform.e))) - PATCH

        for row_off in range(row_start, row_end + 1, stride):
            for col_off in range(col_start, col_end + 1, stride):
                left = src.transform.c + col_off * src.transform.a
                top = src.transform.f + row_off * src.transform.e
                right = left + PATCH * src.transform.a
                bottom = top + PATCH * src.transform.e

                lines = clip_boxes_to_patch(df, left, bottom, right, top)
                if len(lines) < MIN_TREES:
                    continue

                arr = src.read(window=Window(col_off, row_off, PATCH, PATCH))
                if arr.shape[1] != PATCH or arr.shape[2] != PATCH:
                    continue
                img = np.transpose(arr[:3], (1, 2, 0))
                name = f"fg2019_{tile_easting}_{col_off}_{row_off}"
                Image.fromarray(img).save(OUT / "images" / split / f"{name}.jpg", quality=92)
                (OUT / "labels" / split / f"{name}.txt").write_text("\n".join(lines) + "\n")
                n_imgs += 1
                n_boxes += len(lines)
    print(f"{split}: {n_imgs} imágenes, {n_boxes} cajas (media {n_boxes / max(n_imgs, 1):.1f}/img)")


def extract_hand_test(hp_df):
    n_imgs = n_boxes = 0
    for pid, grp in hp_df.groupby("plotID"):
        te = int(grp["tile_easting"].iloc[0])
        tif = TILES.get(te)
        if tif is None or not tif.exists():
            continue
        pb = grp.total_bounds
        cx, cy = (pb[0] + pb[2]) / 2.0, (pb[1] + pb[3]) / 2.0
        left, bottom, right, top = cx - PATCH_M / 2.0, cy - PATCH_M / 2.0, cx + PATCH_M / 2.0, cy + PATCH_M / 2.0

        with rasterio.open(tif) as src:
            # Alinear ventana al grid exacto de píxeles
            col_off = max(0, min(src.width - PATCH, int(round((left - src.transform.c) / src.transform.a))))
            row_off = max(0, min(src.height - PATCH, int(round((src.transform.f - top) / abs(src.transform.e)))))
            left = src.transform.c + col_off * src.transform.a
            top = src.transform.f + row_off * src.transform.e
            right = left + PATCH * src.transform.a
            bottom = top + PATCH * src.transform.e

            win = Window(col_off, row_off, PATCH, PATCH)
            arr = src.read(window=win)
            w_transform = src.window_transform(win)

        img = np.transpose(arr[:3], (1, 2, 0)).copy()
        # Enmascarar en gris neutro (114) fuera de la zona anotada (+1.5 m)
        annotated_zone = grp.geometry.union_all().buffer(1.5)
        outside = geometry_mask([annotated_zone], out_shape=(PATCH, PATCH), transform=w_transform, invert=False)
        img[outside] = 114

        lines = clip_boxes_to_patch(grp, left, bottom, right, top)
        if not lines:
            continue
        name = f"hp2019_plot_{pid}"
        Image.fromarray(img).save(OUT / "images/test" / f"{name}.jpg", quality=92)
        (OUT / "labels/test" / f"{name}.txt").write_text("\n".join(lines) + "\n")
        n_imgs += 1
        n_boxes += len(lines)
    print(f"test (hand_polygon 2019 enmascarado): {n_imgs} imágenes, {n_boxes} cajas")


def save_visual_check():
    fig, axes = plt.subplots(3, 3, figsize=(14, 14))
    for row_idx, split in enumerate(["train", "val", "test"]):
        imgs = sorted((OUT / "images" / split).glob("*.jpg"))[:3]
        for col_idx in range(3):
            ax = axes[row_idx, col_idx]
            if col_idx >= len(imgs):
                ax.axis("off")
                continue
            p = imgs[col_idx]
            im = Image.open(p)
            W, H = im.size
            ax.imshow(im)
            lines = (OUT / "labels" / split / f"{p.stem}.txt").read_text().strip().splitlines()
            for line in lines:
                _, xc, yc, w, h = map(float, line.split())
                ax.add_patch(
                    patches.Rectangle(
                        ((xc - w / 2) * W, (yc - h / 2) * H),
                        w * W,
                        h * H,
                        fill=False,
                        color="lime",
                        lw=1.3,
                    )
                )
            ax.set_title(f"{split}: {p.name} ({len(lines)} cajas)", fontsize=9)
            ax.axis("off")
    plt.tight_layout()
    out_fig = ROOT / "docs/figuras/check_harv_v1_splits.png"
    plt.savefig(out_fig, dpi=130)
    print("Check visual guardado en:", out_fig)


def main():
    for s in ["train", "val", "test"]:
        (OUT / "images" / s).mkdir(parents=True, exist_ok=True)
        (OUT / "labels" / s).mkdir(parents=True, exist_ok=True)

    gdf = gpd.read_file(GPKG)
    harv = gdf[gdf["siteID"] == "HARV"].to_crs(epsg=32618)

    fg_df = harv[(harv["data_source"] == "ForestGEO") & (harv["detection_method"] == "deepforest")].copy()

    # Train: bloque Oeste en tile 731000
    extract_grid_split(
        "train", fg_df, 731000,
        x_min=731600.0, x_max=732000.0,
        y_min=4713225.0, y_max=4713725.0,
        stride=TRAIN_STRIDE,
    )
    # Val: bloque Este en tile 732000 (buffer de 55 m respecto a train)
    extract_grid_split(
        "val", fg_df, 732000,
        x_min=732055.0, x_max=732300.0,
        y_min=4713225.0, y_max=4713725.0,
        stride=VAL_STRIDE,
    )

    # Test: parcelas hand_polygon 2019 completamente disjuntas de ForestGEO
    fg_box = harv[harv["data_source"] == "ForestGEO"].geometry.union_all().envelope
    overlapping_plots = set(harv[(harv["crown_source"] == "hand_polygon") & (harv.geometry.intersects(fg_box))]["plotID"].unique())
    hp19_disjoint = harv[
        (harv["crown_source"] == "hand_polygon")
        & (harv["anno_year"] == 2019)
        & (~harv["plotID"].isin(overlapping_plots))
        & (harv["tile_easting"].isin([731000, 732000]))
        & (harv["tile_northing"] == 4713000)
    ].copy()
    print("Parcelas exclusivas para test (sin fuga con ForestGEO):", sorted(hp19_disjoint["plotID"].unique()))
    extract_hand_test(hp19_disjoint)

    (OUT / "data.yaml").write_text(
        f"path: {OUT.resolve()}\n"
        "train: images/train\n"
        "val: images/val\n"
        "test: images/test\n"
        "names:\n"
        "  0: tree\n"
    )
    print("data.yaml listo:", OUT / "data.yaml")
    save_visual_check()


if __name__ == "__main__":
    main()
