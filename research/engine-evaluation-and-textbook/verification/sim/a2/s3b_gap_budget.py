"""S3b: zero-harm visible-only patches (phi=0, k=4) consume the max-gap budget and then block good candidates.
Re-uses s3_sequential.run with a different patch false-alarm rate."""
import numpy as np
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):  # s3_sequential 导入时会打印它自己的结果，这里不重复
    import s3_sequential as s3

s3.PHI_PATCH = 0.0
R = s3.R
print('patches here: k=4 visible TP, phi=0 (never fire on check -> tie -> cost check passes)')
s3.report('E: 4 zero-harm patches then 3 good', np.tile(np.array([1, 1, 1, 1, 0, 0, 0]), (R, 1)))
s3.report('D: 3 good only (reference)', np.zeros((R, 3), int))
