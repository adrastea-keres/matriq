import numpy as np
from scipy import stats

x = np.array([1, 2, 3, 4, 5])
y = np.array([5, 4, 3, 2, 1])

result = stats.spearmanr(x, y)

print(result.statistic)  # -1.0
print(result.pvalue)