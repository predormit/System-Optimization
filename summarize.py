import csv, statistics, math
from collections import defaultdict

groups = defaultdict(list)
with open('raw.csv') as src:
    for r in csv.DictReader(src):
        if r['match'] != '1':
            raise ValueError('Top-10 mismatch')
        groups[r['variant'], int(r['round'])].append(
            tuple(int(r[k]) for k in ('query','distance_ns','selection_ns','total_ns')))
means = {}
with open('rounds.csv', 'w',newline='') as dst:
    w = csv.writer(dst)
    w.writerow(('variant','round','mean_dist_us','mean_select_us','mean_query_us','p50_us','p95_us'))
    for key in sorted(groups):
        rows = groups[key]
        if [x[0] for x in rows] != list(range(1797)):
            raise ValueError('query order or count')
        times = sorted(x[3]/1000 for x in rows)
        means[key] = [statistics.mean(x[i] for x in rows)/1000 for i in (1,2,3)]
        w.writerow([*key,*means[key],statistics.median(times),times[math.ceil(.95*len(times))-1]])
if set(groups) != {(v,i) for v in 'ABCDE' for i in range(1,11)}:
    raise ValueError('missing or unexpected group')
with open('summary.csv','w',newline='') as dst:
    w = csv.writer(dst)
    w.writerow(('variant','distance_us','selection_us','query_us','speedup','min_round_us','max_round_us','correct_total'))
    for v in 'ABCDE':
        rounds = [means[v,i] for i in range(1,11)]
        items = [statistics.median(t) for t in zip(*rounds)]
        if v=='A':
            base = items[2]
        totals = [r[2] for r in rounds]
        w.writerow([v,*[round(x,4) for x in (*items, base/items[2],min(totals),max(totals))],len(rounds)*1797])
