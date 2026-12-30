# Miller 2024, section 5 (Eq. 9), his worked example: paired comparison, sigma^2 = 0, omega^2 = 1/9.
from statistics import NormalDist
z = NormalDist().inv_cdf
alpha, power, delta, omega2 = 0.05, 0.80, 0.03, 1 / 9
n = (z(1 - alpha / 2) + z(power))**2 * omega2 / delta**2
print(round(n, 1), round(z(0.975), 2), round(z(0.8), 2))
