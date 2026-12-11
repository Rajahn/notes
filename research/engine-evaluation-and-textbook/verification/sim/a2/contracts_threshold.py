"""Smallest number of new check FPs (with zero rescues) at which the --fixed verdict becomes CONTRACTS,
using the repository's paired() with the task defaults resamples=1000, seed=0. Parent = P0 on check."""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):  # verify_code 导入时会打印它自己的结果，这里不重复
    from verify_code import program_rows, paired, OBJ
for a in (0, 1):
    for b in range(0, 9):
        p, c = program_rows(18, 26, 4, 176, a, b)
        r = paired(p, c, OBJ, resamples=1000, seed=0, case_ids=False)
        print('rescued=%d newFP=%d verdict=%s cost_delta=%s' % (a, b, r['verdict'], r['cost_delta']))
