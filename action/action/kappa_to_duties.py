BASE_DUTY = 0.35
TRIM = -0.025
K_TURN = 0.15
MIN_DUTY = 0
MAX_DUTY = 1

def calculator_duties(kappa):
    delta = K_TURN * kappa
    left = max(MIN_DUTY, min(MAX_DUTY, BASE_DUTY - delta + TRIM))
    right = max(MIN_DUTY, min(MAX_DUTY, BASE_DUTY + delta - TRIM))

    return right, left
