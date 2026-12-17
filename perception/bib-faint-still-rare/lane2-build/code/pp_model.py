"""Vendored dense-PyTorch PointPillars-MultiHead (nuScenes, OpenPCDet
cbgs_pp_multihead conversion) for Arm 8 TRANSFER, Stage 2.

Written for this arm from the published semantics of the conversion
(read as text from the torch-pointcloud package, which was never
executed here - it failed an execution-risk check on download).
Module/attribute names mirror the safetensors checkpoint so the state
dict loads directly. Pure PyTorch + NumPy; no torch-geometric, no
spconv.

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse - assistance labelled openly, per his standing rule.
"""
import math
import numpy as np
import torch
import torch.nn as nn

# ---- base configuration (config.json of the conversion, read in full)
VOXEL_SIZE = (0.2, 0.2, 8.0)
POINT_CLOUD_RANGE = (-51.2, -51.2, -5.0, 51.2, 51.2, 3.0)
GRID_X = 512
GRID_Y = 512
MAX_POINTS_PER_VOXEL = 20
MAX_VOXELS = 30000
CLASSES = ["car", "truck", "construction_vehicle", "bus", "trailer",
           "barrier", "motorcycle", "bicycle", "pedestrian",
           "traffic_cone"]
ANCHOR_SIZES = [[4.63, 1.97, 1.74], [6.93, 2.51, 2.84], [6.37, 2.85, 3.19],
                [10.5, 2.94, 3.47], [12.29, 2.90, 3.87], [0.50, 2.53, 0.98],
                [2.11, 0.77, 1.47], [1.70, 0.60, 1.28], [0.73, 0.67, 1.77],
                [0.41, 0.41, 1.07]]
ANCHOR_BOTTOM_HEIGHTS = [-0.95, -0.6, -0.225, -0.085, 0.115, -1.33,
                         -1.085, -1.18, -0.935, -1.285]
# CR-T10 (Run 6): anchor-set override for the re-anchoring A/B. When the
# PP_ANCHOR_JSON env var names a JSON file {"sizes": [[l,w,h] x10],
# "bottoms": [x10]}, those replace the published sets at import. Unset
# (the default for Runs 0-5 and the headline configuration unless Run 6
# wins) the published sets stand, bit-identical (anchor sha256
# 0482fb954c9ad310de2607fec841b6f98771713bcc022764fb8788c57d6591f5).
import json as _json
import os as _os
if _os.environ.get("PP_ANCHOR_JSON"):
    with open(_os.environ["PP_ANCHOR_JSON"]) as _f:
        _ovr = _json.load(_f)
    ANCHOR_SIZES = _ovr["sizes"]
    ANCHOR_BOTTOM_HEIGHTS = _ovr["bottoms"]
HEAD_CLASS_GROUPS = [[0], [1, 2], [3, 4], [5], [6, 7], [8, 9]]
ANCHOR_ROTATIONS = (0.0, 1.57)
FEATURE_MAP_STRIDE = 4
REG_LIST = [("reg", 2), ("height", 1), ("size", 3), ("angle", 2),
            ("velo", 2)]
CODE_SIZE = 10  # 9 + 1 for sincos heading


# ================================================================
# Voxelisation (NumPy, spconv-generator encounter-order semantics)
# ================================================================
def hard_voxelize(points):
    """points: (N, 5) float32 [x, y, z, intensity, timestamp].
    Returns (voxels (V,20,5) float32, voxel_indices (V,4) int64
    [batch=0, z, y, x], num_points (V,) int64).
    First 20 points per pillar kept (file order); first 30,000 distinct
    pillars kept (encounter order); out-of-range points dropped.
    Vectorised, but the selection semantics are exactly the
    encounter-order ones above."""
    xmin, ymin, zmin, xmax, ymax, zmax = POINT_CLOUD_RANGE
    vx, vy, vz = VOXEL_SIZE
    keep = ((points[:, 0] >= xmin) & (points[:, 0] < xmax)
            & (points[:, 1] >= ymin) & (points[:, 1] < ymax)
            & (points[:, 2] >= zmin) & (points[:, 2] < zmax))
    pts = points[keep]
    if len(pts) == 0:
        return (np.zeros((0, MAX_POINTS_PER_VOXEL, 5), dtype=np.float32),
                np.zeros((0, 4), dtype=np.int64),
                np.zeros((0,), dtype=np.int64))
    ix = np.floor((pts[:, 0] - xmin) / vx).astype(np.int64)
    iy = np.floor((pts[:, 1] - ymin) / vy).astype(np.int64)
    iz = np.floor((pts[:, 2] - zmin) / vz).astype(np.int64)
    lin = (iz * GRID_Y + iy) * GRID_X + ix
    uniq, inverse, counts = np.unique(lin, return_inverse=True,
                                      return_counts=True)
    # encounter order = order of first occurrence in the file
    first_occ = np.full(len(uniq), len(pts), dtype=np.int64)
    np.minimum.at(first_occ, inverse, np.arange(len(pts)))
    vox_order = np.argsort(first_occ, kind="stable")[:MAX_VOXELS]
    rank = np.empty(len(uniq), dtype=np.int64)
    rank[vox_order] = np.arange(len(vox_order))
    sel = rank[inverse] < len(vox_order)
    pts_s = pts[sel]
    r = rank[inverse][sel]
    order = np.argsort(r, kind="stable")
    pts_o = pts_s[order]
    r_o = r[order]
    starts = np.searchsorted(r_o, np.arange(len(vox_order)))
    v = len(vox_order)
    voxels = np.zeros((v, MAX_POINTS_PER_VOXEL, 5), dtype=np.float32)
    indices = np.zeros((v, 4), dtype=np.int64)
    num_points = np.zeros((v,), dtype=np.int64)
    kept_lin = uniq[vox_order]
    indices[:, 1] = kept_lin // (GRID_Y * GRID_X)
    indices[:, 2] = (kept_lin // GRID_X) % GRID_Y
    indices[:, 3] = kept_lin % GRID_X
    for j in range(v):
        st = starts[j]
        en = starts[j + 1] if j + 1 < v else len(pts_o)
        take = pts_o[st:min(en, st + MAX_POINTS_PER_VOXEL)]
        voxels[j, :len(take)] = take
        num_points[j] = len(take)
    return voxels, indices, num_points


# ================================================================
# Network blocks (names mirror the checkpoint)
# ================================================================
class Conv2dBlock(nn.Module):
    """Conv (bias=False) -> BatchNorm2d -> ReLU; attribute names
    conv/norm/act mirror the checkpoint keys."""

    def __init__(self, cin, cout, kernel, stride=1, padding=0,
                 transposed=False, eps=1e-3, momentum=0.01):
        super().__init__()
        cls = nn.ConvTranspose2d if transposed else nn.Conv2d
        self.conv = cls(cin, cout, kernel, stride=stride, padding=padding,
                        bias=False)
        self.norm = nn.BatchNorm2d(cout, eps=eps, momentum=momentum)
        self.act = nn.ReLU(inplace=True)

    def forward(self, x):
        return self.act(self.norm(self.conv(x)))


class _NormWrap(nn.Module):
    """Mirrors the PyG norm wrapper: the BatchNorm1d lives at .module."""

    def __init__(self, channels, eps=1e-3, momentum=0.01):
        super().__init__()
        self.module = nn.BatchNorm1d(channels, eps=eps, momentum=momentum)

    def forward(self, x):
        return self.module(x)


class _PyGMLP(nn.Module):
    """Single-layer PyG MLP as used by the conversion's PFN layer:
    lins.0 Linear(bias=False) -> norms.0 BatchNorm1d -> ReLU
    (plain_last=False: norm+act apply on the last layer too)."""

    def __init__(self, cin, cout, eps=1e-3, momentum=0.01):
        super().__init__()
        self.lins = nn.ModuleList([nn.Linear(cin, cout, bias=False)])
        self.norms = nn.ModuleList([_NormWrap(cout, eps, momentum)])
        self.act = nn.ReLU(inplace=True)

    def forward(self, x):
        x = self.lins[0](x)
        x = self.norms[0](x)
        return self.act(x)


class PillarFeatureLayer(nn.Module):
    def __init__(self, cin, cout, last=True):
        super().__init__()
        self.last = last
        self.mlp = _PyGMLP(cin, cout if last else cout // 2)

    def forward(self, x):
        p, n, _ = x.shape
        x = self.mlp(x.reshape(p * n, -1)).reshape(p, n, -1)
        x_max = x.max(dim=1, keepdim=True).values
        if self.last:
            return x_max
        return torch.cat([x, x_max.expand_as(x)], dim=2)


class PillarFeatureNet(nn.Module):
    def __init__(self, in_channels=5, feat_channels=(64,)):
        super().__init__()
        num_features = in_channels + 6  # + cluster offset 3 + centre 3
        filters = [num_features, *feat_channels]
        self.pfn_layers = nn.ModuleList()
        for i in range(len(filters) - 1):
            self.pfn_layers.append(PillarFeatureLayer(
                filters[i], filters[i + 1],
                last=(i >= len(filters) - 2)))
        self.voxel_x, self.voxel_y, self.voxel_z = VOXEL_SIZE
        self.x_offset = self.voxel_x / 2 + POINT_CLOUD_RANGE[0]
        self.y_offset = self.voxel_y / 2 + POINT_CLOUD_RANGE[1]
        self.z_offset = self.voxel_z / 2 + POINT_CLOUD_RANGE[2]

    def forward(self, voxels, num_points, voxel_indices):
        points_mean = (voxels[:, :, :3].sum(dim=1, keepdim=True)
                       / num_points.type_as(voxels).view(-1, 1, 1))
        f_cluster = voxels[:, :, :3] - points_mean
        f_center = torch.zeros_like(voxels[:, :, :3])
        f_center[:, :, 0] = voxels[:, :, 0] - (
            voxel_indices[:, 3].to(voxels.dtype).unsqueeze(1)
            * self.voxel_x + self.x_offset)
        f_center[:, :, 1] = voxels[:, :, 1] - (
            voxel_indices[:, 2].to(voxels.dtype).unsqueeze(1)
            * self.voxel_y + self.y_offset)
        f_center[:, :, 2] = voxels[:, :, 2] - (
            voxel_indices[:, 1].to(voxels.dtype).unsqueeze(1)
            * self.voxel_z + self.z_offset)
        features = torch.cat([voxels, f_cluster, f_center], dim=-1)
        n_pts = features.shape[1]
        mask = (torch.arange(n_pts, device=voxels.device).view(1, -1)
                < num_points.view(-1, 1))
        features = features * mask.unsqueeze(-1).type_as(voxels)
        for pfn in self.pfn_layers:
            features = pfn(features)
        return features.squeeze(1)


def scatter_to_bev(pillar_features, voxel_indices, grid_x=GRID_X,
                   grid_y=GRID_Y):
    c = pillar_features.size(-1)
    flat = (voxel_indices[:, 0].long() * (grid_y * grid_x)
            + voxel_indices[:, 2].long() * grid_x
            + voxel_indices[:, 3].long())
    canvas = pillar_features.new_zeros(grid_y * grid_x, c)
    canvas[flat] = pillar_features
    return canvas.view(1, grid_y, grid_x, c).permute(0, 3, 1, 2).contiguous()


class BEVBackbone(nn.Module):
    def __init__(self, input_channels=64, layer_nums=(3, 5, 5),
                 layer_strides=(2, 2, 2), num_filters=(64, 128, 256),
                 upsample_strides=(0.5, 1, 2),
                 num_upsample_filters=(128, 128, 128)):
        super().__init__()
        c_in_list = [input_channels, *num_filters[:-1]]
        self.blocks = nn.ModuleList()
        self.deblocks = nn.ModuleList()
        for idx in range(len(layer_nums)):
            level = [nn.ZeroPad2d(1),
                     Conv2dBlock(c_in_list[idx], num_filters[idx], 3,
                                 stride=layer_strides[idx], padding=0)]
            for _ in range(layer_nums[idx]):
                level.append(Conv2dBlock(num_filters[idx],
                                         num_filters[idx], 3, padding=1))
            self.blocks.append(nn.Sequential(*level))
            stride = upsample_strides[idx]
            if stride >= 1:
                deblock = Conv2dBlock(num_filters[idx],
                                      num_upsample_filters[idx],
                                      int(stride), stride=int(stride),
                                      transposed=True)
            else:
                down = int(round(1 / stride))
                deblock = Conv2dBlock(num_filters[idx],
                                      num_upsample_filters[idx], down,
                                      stride=down)
            self.deblocks.append(deblock)
        self.num_bev_features = sum(num_upsample_filters)

    def forward(self, x):
        ups = []
        for block, deblock in zip(self.blocks, self.deblocks):
            x = block(x)
            ups.append(deblock(x))
        return torch.cat(ups, dim=1)


def _prediction_branch(cin, cout, num_middle=1, middle_filter=64):
    """Middle Conv2dBlocks keep the framework-default BN eps (1e-5) -
    the conversion does not pass norm_kwargs to the group heads."""
    layers = []
    c = cin
    for _ in range(num_middle):
        layers.append(Conv2dBlock(c, middle_filter, 3, padding=1,
                                  eps=1e-5, momentum=0.1))
        c = middle_filter
    layers.append(nn.Conv2d(c, cout, 3, stride=1, padding=1, bias=True))
    return nn.Sequential(*layers)


class AnchorGroupHead(nn.Module):
    def __init__(self, cin, num_classes, num_anchors_per_location,
                 label_indices):
        super().__init__()
        self.num_classes = num_classes
        self.num_anchors_per_location = num_anchors_per_location
        self.code_size = CODE_SIZE
        self.register_buffer(
            "head_label_indices",
            torch.tensor(label_indices, dtype=torch.long))
        self.conv_box = nn.ModuleDict()
        self.conv_box_names = []
        for name, ch in REG_LIST:
            key = f"conv_{name}"
            self.conv_box[key] = _prediction_branch(
                cin, num_anchors_per_location * ch)
            self.conv_box_names.append(key)
        self.conv_cls = _prediction_branch(
            cin, num_anchors_per_location * num_classes)

    def forward(self, x):
        cls_preds = self.conv_cls(x)
        box_preds = torch.cat([self.conv_box[n](x)
                               for n in self.conv_box_names], dim=1)
        b, _, h, w = box_preds.shape
        box_preds = (box_preds
                     .view(-1, self.num_anchors_per_location,
                           self.code_size, h, w)
                     .permute(0, 1, 3, 4, 2).contiguous()
                     .view(b, -1, self.code_size))
        cls_preds = (cls_preds
                     .view(-1, self.num_anchors_per_location,
                           self.num_classes, h, w)
                     .permute(0, 1, 3, 4, 2).contiguous()
                     .view(b, -1, self.num_classes))
        return cls_preds, box_preds


def generate_anchors():
    """All-class anchor table (327,680 x 10), class-major, replicating
    the conversion's generate_anchors (inclusive grid, align_center
    False) + per-class permute(3,4,0,1,2,5) flattening, zero-padded
    from 7 to CODE_SIZE."""
    nx = GRID_X // FEATURE_MAP_STRIDE
    ny = GRID_Y // FEATURE_MAP_STRIDE
    x_min, y_min, _, x_max, y_max, _ = POINT_CLOUD_RANGE
    x_stride = (x_max - x_min) / (nx - 1)
    y_stride = (y_max - y_min) / (ny - 1)
    x_shifts = torch.arange(x_min, x_max + 1e-5, step=x_stride)
    y_shifts = torch.arange(y_min, y_max + 1e-5, step=y_stride)
    per_class = []
    for size, bottom in zip(ANCHOR_SIZES, ANCHOR_BOTTOM_HEIGHTS):
        sizes = torch.tensor([list(size)], dtype=torch.float32)
        rotations = torch.tensor(list(ANCHOR_ROTATIONS),
                                 dtype=torch.float32)
        z_shifts = torch.tensor([bottom], dtype=torch.float32)
        xs, ys, zs = torch.meshgrid([x_shifts, y_shifts, z_shifts],
                                    indexing="ij")
        anchors = torch.stack((xs, ys, zs), dim=-1)
        anchors = anchors[:, :, :, None, :].repeat(1, 1, 1, 1, 1)
        sz = sizes.view(1, 1, 1, -1, 3).repeat(*anchors.shape[:3], 1, 1)
        anchors = torch.cat((anchors, sz), dim=-1)
        anchors = anchors[:, :, :, :, None, :].repeat(1, 1, 1, 1, 2, 1)
        rot = rotations.view(1, 1, 1, 1, -1, 1).repeat(
            *anchors.shape[:3], 1, 1, 1)
        anchors = torch.cat((anchors, rot), dim=-1)
        anchors = anchors.permute(2, 1, 0, 3, 4, 5).contiguous()
        anchors[..., 2] += anchors[..., 5] / 2  # bottom -> centre
        pad = anchors.new_zeros([*anchors.shape[:-1],
                                 CODE_SIZE - anchors.shape[-1]])
        anchors = torch.cat([anchors, pad], dim=-1)
        per_class.append(anchors.permute(3, 4, 0, 1, 2, 5)
                         .reshape(-1, CODE_SIZE))
    return torch.cat(per_class, dim=0)


def decode_box_residuals(encodings, anchors):
    xa, ya, za, dxa, dya, dza, ra, *cas = torch.split(anchors, 1, dim=-1)
    xt, yt, zt, dxt, dyt, dzt, cost, sint, *cts = torch.split(
        encodings, 1, dim=-1)
    diagonal = torch.sqrt(dxa ** 2 + dya ** 2)
    xg = xt * diagonal + xa
    yg = yt * diagonal + ya
    zg = zt * dza + za
    dxg = torch.exp(dxt) * dxa
    dyg = torch.exp(dyt) * dya
    dzg = torch.exp(dzt) * dza
    rg = torch.atan2(sint + torch.sin(ra), cost + torch.cos(ra))
    cgs = [t + a for t, a in zip(cts, cas)]
    return torch.cat([xg, yg, zg, dxg, dyg, dzg, rg, *cgs], dim=-1)


class MultiGroupAnchorHead(nn.Module):
    def __init__(self, input_channels=384, shared_filter=64):
        super().__init__()
        self.shared_conv = Conv2dBlock(input_channels, shared_filter, 3,
                                       padding=1)
        # anchors PER LOCATION per class = 1 size x 2 rotations = 2
        # (the library's num_anchors_per_class = nsize * nrot; the
        # forward's view/permute spreads them over the 128x128 map)
        per_loc_per_class = len(ANCHOR_SIZES[0:1]) * len(ANCHOR_ROTATIONS)
        self.rpn_heads = nn.ModuleList()
        for group in HEAD_CLASS_GROUPS:
            num_anchors = per_loc_per_class * len(group)
            self.rpn_heads.append(AnchorGroupHead(
                shared_filter, len(group), num_anchors,
                [i + 1 for i in group]))
        self.register_buffer("anchors", generate_anchors(),
                             persistent=False)

    def forward(self, x):
        shared = self.shared_conv(x)
        cls_list, box_list, label_mapping = [], [], []
        for head in self.rpn_heads:
            cls_p, box_p = head(shared)
            cls_list.append(cls_p)
            box_list.append(box_p)
            label_mapping.append(head.head_label_indices)
        box_cat = torch.cat(box_list, dim=1)
        batch_box = decode_box_residuals(
            box_cat, self.anchors.unsqueeze(0))
        return {"cls": cls_list, "box": box_list, "batch_box": batch_box,
                "multihead_label_mapping": label_mapping}

    @torch.no_grad()
    def decode(self, out):
        boxes_all = out["batch_box"]
        scores, labels = [], []
        for cls_preds, mapping in zip(out["cls"],
                                      out["multihead_label_mapping"]):
            s, c = cls_preds[0].sigmoid().max(dim=-1)
            scores.append(s)
            labels.append(mapping[c] - 1)
        return (boxes_all[0, :, :7],
                torch.cat(scores), torch.cat(labels))


class PointPillarsMultiHead(nn.Module):
    def __init__(self):
        super().__init__()
        self.vfe = PillarFeatureNet()
        self.backbone = BEVBackbone()
        self.head = MultiGroupAnchorHead(self.backbone.num_bev_features)

    def forward(self, voxels, num_points, voxel_indices):
        pf = self.vfe(voxels, num_points, voxel_indices)
        bev = scatter_to_bev(pf, voxel_indices)
        feats = self.backbone(bev)
        return self.head(feats)


def load_model(weights_path):
    from safetensors.torch import load_file
    model = PointPillarsMultiHead()
    sd = load_file(weights_path)
    missing, unexpected = model.load_state_dict(sd, strict=False)
    model.eval()
    return model, {"missing": list(missing),
                   "unexpected": list(unexpected),
                   "n_tensors": len(sd)}


# ================================================================
# Post-processing: per-class rotated-BEV NMS (OpenPCDet multi-class
# NMS settings from cbgs_pp_multihead.yaml: score 0.1, IoU 0.2,
# pre-max 1000, post-max 83 per class)
# ================================================================
def _bev_corners(box):
    # Carried verbatim from Arm 1 (files/edge-case-gap/edge-case-gap.py),
    # per the project's verbatim-carry practice.
    x, y, dx, dy, yaw = box[0], box[1], box[3], box[4], box[6]
    local = np.array([[dx / 2, dy / 2], [dx / 2, -dy / 2],
                      [-dx / 2, -dy / 2], [-dx / 2, dy / 2]])
    c, s = np.cos(yaw), np.sin(yaw)
    rot = np.array([[c, -s], [s, c]])
    return local @ rot.T + np.array([x, y])


def _poly_area(poly):
    if len(poly) < 3:
        return 0.0
    p = np.asarray(poly)
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) -
                     np.dot(p[:, 1], np.roll(p[:, 0], 1)))


def _signed_area(p):
    p = np.asarray(p, dtype=np.float64)
    return 0.5 * (np.dot(p[:, 0], np.roll(p[:, 1], -1)) -
                  np.dot(p[:, 1], np.roll(p[:, 0], -1)))


def _clip_polygon(subject, clip):
    """Sutherland-Hodgman: clip convex subject by convex clip polygon."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

    def intersect(p1, p2, a, b):
        d1 = (b[0] - a[0]) * (p1[1] - a[1]) - (b[1] - a[1]) * (p1[0] - a[0])
        d2 = (b[0] - a[0]) * (p2[1] - a[1]) - (b[1] - a[1]) * (p2[0] - a[0])
        t = d1 / (d1 - d2) if (d1 - d2) != 0 else 0.0
        return p1 + t * (p2 - p1)

    out = [np.array(p, dtype=np.float64) for p in subject]
    clip_arr = np.asarray(clip, dtype=np.float64)
    if _poly_area(clip_arr) == 0 or not out:
        return out
    if _signed_area(clip_arr) < 0:
        clip_arr = clip_arr[::-1]
    clip = [np.array(p, dtype=np.float64) for p in clip_arr]
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        if not out:
            break
        new = []
        prev = out[-1]
        for cur in out:
            if inside(cur, a, b):
                if not inside(prev, a, b):
                    new.append(intersect(prev, cur, a, b))
                new.append(cur)
            elif inside(prev, a, b):
                new.append(intersect(prev, cur, a, b))
            prev = cur
        out = new
    return out


def bev_iou(a, b):
    ca, cb = _bev_corners(a), _bev_corners(b)
    inter = _poly_area(_clip_polygon(ca, cb))
    if inter <= 0:
        return 0.0
    union = a[3] * a[4] + b[3] * b[4] - inter
    return inter / max(union, 1e-8)


def postprocess(boxes, scores, labels, score_thresh=0.10,
                nms_iou=0.2, pre_max=1000, post_max=83):
    """boxes (A,7) tensor, scores (A,), labels (A,) -> (M,9) numpy
    [box7, label, score], per-class NMS, score-descending."""
    keep_rows = []
    boxes_np = boxes.numpy()
    scores_np = scores.numpy()
    labels_np = labels.numpy()
    for cls in range(len(CLASSES)):
        idx = np.nonzero((labels_np == cls)
                         & (scores_np >= score_thresh))[0]
        if len(idx) == 0:
            continue
        order = idx[np.argsort(-scores_np[idx], kind="stable")][:pre_max]
        kept = []
        reach = 0.5 * np.hypot(boxes_np[:, 3], boxes_np[:, 4])
        for i in order:
            ok = True
            for j in kept:
                if (abs(boxes_np[i, 0] - boxes_np[j, 0])
                        + abs(boxes_np[i, 1] - boxes_np[j, 1])
                        < reach[i] + reach[j]
                        and bev_iou(boxes_np[i], boxes_np[j]) > nms_iou):
                    ok = False
                    break
            if ok:
                kept.append(i)
                if len(kept) >= post_max:
                    break
        for i in kept:
            keep_rows.append(np.concatenate(
                [boxes_np[i], [float(cls), float(scores_np[i])]]))
    if not keep_rows:
        return np.zeros((0, 9), dtype=np.float32)
    out = np.stack(keep_rows).astype(np.float32)
    return out[np.argsort(-out[:, 8], kind="stable")]
