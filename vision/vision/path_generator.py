import math

# 경로 설정: 'straight', 'left', 'right', 'zigzag'
SCENARIO = 'left'

SPEED = 0.3          # 가상 로봇 속도 [m/s] (경로가 앞에서 흘러오는 속도)
TURN_AFTER = 3.0     # 코너까지 직진하는 시간 [s]
TURN_KAPPA = 1.0     # 코너 곡률 [1/m] (반지름 1 m)
TURN_ANGLE = 90.0    # 코너에서 도는 각도 [deg]


def kappa_at(s):
    """주행 거리 s [m] 지점의 곡률 [1/m] (+ 좌회전, - 우회전)"""
    if SCENARIO == 'straight':
        return 0.0
    if SCENARIO in ('left', 'right'):
        start = SPEED * TURN_AFTER                           # 코너 시작 위치
        length = math.radians(TURN_ANGLE) / TURN_KAPPA       # 코너 호 길이
        sign = 1.0 if SCENARIO == 'left' else -1.0
        return sign * TURN_KAPPA if start <= s < start + length else 0.0
    if SCENARIO == 'zigzag':
        return 0.8 * math.sin(2.0 * math.pi * s / 2.0)       # 완만한 S자 (최대 곡률 0.8, 한 주기 2 m)
    raise ValueError(f"SCENARIO 이름이 틀렸어요: {SCENARIO}")


def get_path(elapsed, horizon=1.0, spacing=0.05, first=0.1, step=0.005):
    """
    시작 후 elapsed초가 지났을 때, 로봇 좌표계(x 정면, y 좌측)에서 본 앞쪽 경로 [(x, y), ...]
    (로봇이 SPEED로 경로를 따라 달린다고 가정). 점은 first~horizon 구간에 spacing 간격으로 19개.
    """
    s0 = SPEED * elapsed
    x = y = theta = 0.0
    points = []
    first_i = round(first / step)
    every = round(spacing / step)
    for i in range(1, round(horizon / step) + 1):
        k = kappa_at(s0 + (i - 0.5) * step)
        x += step * math.cos(theta + 0.5 * k * step)
        y += step * math.sin(theta + 0.5 * k * step)
        theta += k * step
        if i >= first_i and (i - first_i) % every == 0:
            points.append((x, y))
    return points
