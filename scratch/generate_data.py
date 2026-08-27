import pandas as pd
import numpy as np

np.random.seed(42)

# We want 5 batches (A-E), 15-20 obs per batch.
# Measurements centered around 100g.
# Some similar variances, at least one clearly different.

# Batch A: Normal variance
batch_a = np.random.normal(loc=100.0, scale=2.0, size=20)
# Batch B: High variance
batch_b = np.random.normal(loc=100.5, scale=5.0, size=18)
# Batch C: Normal variance (similar to A)
batch_c = np.random.normal(loc=99.8, scale=1.9, size=15)
# Batch D: Low variance
batch_d = np.random.normal(loc=100.1, scale=0.8, size=17)
# Batch E: Normal variance
batch_e = np.random.normal(loc=99.5, scale=2.1, size=19)

data = []
for batch_name, measurements in zip(['A', 'B', 'C', 'D', 'E'], [batch_a, batch_b, batch_c, batch_d, batch_e]):
    for val in measurements:
        data.append({'Batch': batch_name, 'Measurement': round(val, 2)})

df = pd.DataFrame(data)
df.to_csv('/Users/gowthamyuvaraj/Desktop/lavanyaa/manufacturing_f_test/data/sample_manufacturing_data.csv', index=False)
print("Data generated.")
