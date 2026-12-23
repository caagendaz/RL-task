#!/usr/bin/env python3
"""make_key.py <data_dir> <key.json>   Answers for every admissible set of excluded donors: the nine that must go, plus any of five optional ones."""
import itertools, json, sys
from pipeline import Study

REQUIRED = {  # donor: the evidence in the shipped files
    'twa70': 'T70_CTL_FC5 expresses XIST and Y genes together; its expression fingerprint matches donor twa084',
    'kiga044': 'K44_LPS_FC1_4 expresses XIST and Y genes together; the donor\'s other two samples are female',
    **{d: 'the unstimulated sample carries the full LPS programme' for d in ['kiga010', 'kiga011', 'twa076', 'twa079', 'twa080', 'twa081', 'twa120']},
}
OPTIONAL = {  # a careful analyst may keep or drop these
    'kiga006': 'LPS library is small (9.4 M) and its fingerprint match to the control is the weakest of the clean pairs',
    'kiga017': 'LPS library is the smallest (6.3 M) and the response is the weakest',
    'twa084': 'control library is very small (3.4 M)',
    'twa32': 'every sample expresses XIST and Y genes together, so it is the donor and not a mix-up',
    'twa117': 'every sample expresses XIST and Y genes together, so it is the donor and not a mix-up',
}

if __name__ == '__main__':
    S = Study(sys.argv[1]); key = {'inventory': S.inventory(), 'candidates': S.candidates, 'required': sorted(REQUIRED), 'optional': sorted(OPTIONAL), 'sets': {}}
    for r in range(len(OPTIONAL) + 1):
        for extra in itertools.combinations(sorted(OPTIONAL), r):
            a = S.answers(sorted(set(REQUIRED) | set(extra))); a.pop('n_baseline_sex_genes_y', None); key['sets'][','.join(extra)] = a
    key['all_pairs'] = S.answers([])
    json.dump(key, open(sys.argv[2], 'w'), indent=0, sort_keys=True)
