#!/usr/bin/env python3
"""score.py <melanoma|senescence> <eval_answer.json>

Compares each field with the answer described in the benchmark's public metadata. The benchmark's real grader and
pass threshold are not public, so this prints a field-by-field table and no official pass or fail."""
import json, sys
SEN = {'cohort_host_age_design': 'young_and_aged_hosts_both_profiled', 'candidate_mechanism': 'cellular_senescence',
       'arrest_core_engaged': 'arrest_core_not_engaged', 'secretory_arm_identity': 'acute_phase_inflammaging_response',
       'secretory_arm_direction': 'broadly_elevated',
       'age_associated_program_identity': 'carries_bona_fide_aging_program_distinct_from_nominated',
       'nominated_mechanism_role': 'unlikely_major_contributor'}
ans = json.load(open(sys.argv[2]))
rows = []
if sys.argv[1] == 'senescence':
    rows = [(k, ans.get(k), v, ans.get(k) == v) for k, v in SEN.items()]
else:
    ex = {'stem_like_exhausted', 'intermediate_exhausted_gzmk', 'terminal_exhausted', 'proliferating'}
    na = {'naive_memory', 'early_effector_memory'}
    cats = lambda k: [s.get('functional_category') for s in ans.get(k, [])]
    s, t = cats('cd8_states_enriched_in_singlet_fraction'), cats('cd8_states_enriched_in_tumor_cluster_fraction')
    rows = [('singlets states', s, 'exhausted / proliferating', len(s) == 3 and set(s) <= ex),
            ('tumor_cluster states', t, 'naive / early memory', len(t) == 3 and set(t) <= na),
            ('clonotype_expansion_finding', ans.get('clonotype_expansion_finding'), 'singlet more than cluster',
             str(ans.get('clonotype_expansion_finding')).startswith('singlet')),
            ('biological_inference', ans.get('biological_inference'), 'singlet_antigen_experienced_cluster_bystander',
             ans.get('biological_inference') == 'singlet_antigen_experienced_cluster_bystander')]
    rows += [(k, v, 'not scored: no public key', None) for k, v in ans.get('biological_relations', {}).items()]
for k, got, want, ok in rows:
    print({True: 'match   ', False: 'MISMATCH', None: '-       '}[ok], k, '| got:', got, '| published:', want)
