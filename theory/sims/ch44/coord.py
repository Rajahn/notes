clear,amb=0.7,0.3
acc_clear,acc_amb=0.98,0.70
d=0.3  # 转人工代价
avg_err=0.5*3+0.5*1
def cost(r,g):
    c=clear*(1-acc_clear)*avg_err
    if r==0: c+=amb*(1-acc_amb)*avg_err
    else:
        if g==0: c+=amb*0.5*3   # '?' parsed as 0: true b=1 -> B (cost3), true b=0 -> fine
        else: c+=amb*d
    return c
for r in (0,1):
    for g in (0,1): print(r,g,round(cost(r,g),4))
# human rate under (1,1)
print('human rate',amb)
