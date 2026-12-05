import numpy as np

class PurePursuitController:
    def __init__(self, Ld):
        self.Ld = Ld    # Look Ahead Distance

    def find_target(self, path_xy):
        dists = np.hypot(path_xy[:, 0], path_xy[:, 1])
        mask = dists >= self.Ld
        candidates = path_xy[mask]
        target_idx = np.argmin(dists[mask])
        target = candidates[target_idx]

        return target

    def compute_curvature(self, target):
        x, y = float(target[0]), float(target[1])
        Ld_square = x * x + y * y       # 실제로 찾아낸 Look Ahead Point 좌표로 기준 Ld^2 계산
        if Ld_square == 0:
            return 0

        kappa = (2 * y) / Ld_square     # 곡률 계산

        return kappa

    def get_curvature(self, path_xy):
        target = self.find_target(path_xy)
        return self.compute_curvature(target)