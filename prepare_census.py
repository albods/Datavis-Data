import csv
from pathlib import Path
from collections import defaultdict

folder = Path(__file__).resolve().parent
boroughs = {f'E090000{i:02d}' for i in range(2, 34)}
groups = {
    'Asian': range(1, 6),
    'Black': range(6, 9),
    'Mixed': range(9, 13),
    'White': range(13, 18),
    'Other': range(18, 20),
}
category_to_group = {code: group for group, codes in groups.items() for code in codes}
totals = defaultdict(int)
seen = set()
with (folder / 'Census.csv').open(encoding='utf-8-sig', newline='') as source:
    for row in csv.DictReader(source):
        borough = row['Lower tier local authorities Code']
        if borough not in boroughs:
            continue
        code = int(row['Ethnic group (20 categories) Code'])
        if code == -8:  # Does not apply
            continue
        if (borough, code) in seen:
            raise ValueError(f'Duplicate Census row: {borough}, {code}')
        seen.add((borough, code))
        totals[category_to_group[code]] += int(row['Observation'])
assert seen == {(borough, code) for borough in boroughs for code in category_to_group}
with (folder / 'census_population.csv').open('w', newline='', encoding='utf-8') as output:
    writer = csv.writer(output)
    writer.writerow(['Ethnicity', 'Population'])
    for group in ['White', 'Black', 'Asian', 'Mixed', 'Other']:
        writer.writerow([group, totals[group]])
print(f'Population total: {sum(totals.values()):,}')
