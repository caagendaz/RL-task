"""Which candidate pairs and baseline samples must go and which may go. Each rule is read from the shipped files; see README.md."""
REQUIRED = {
    'twa70': 'T70_CTL_FC5 expresses XIST and Y genes together and matches donor twa084 on an expression fingerprint',
    'kiga044': 'K44_LPS_FC1_4 expresses XIST and Y genes together; the donor\'s other two samples are female',
    **{d: 'the unstimulated sample carries the full LPS programme (0.89 to 1.28 of the way to the LPS centre)'
       for d in ['kiga010', 'kiga011', 'twa076', 'twa079', 'twa080', 'twa081', 'twa120']},
}
OPTIONAL = {  # a careful analyst may keep or drop these
    'kiga046': 'control lies 0.45 of the way to the LPS centre',
    'kiga033': 'control lies 0.38 of the way to the LPS centre',
    'kiga052': 'control lies 0.25 of the way to the LPS centre',
    'kiga015': 'control lies 0.23 of the way to the LPS centre',
    'twa009': 'control lies 0.21 of the way to the LPS centre',
    'kiga023': 'control lies 0.20 of the way to the LPS centre',
    'twa115': 'control lies 0.19 of the way to the LPS centre',
    'kiga017': 'LPS sample lies under 0.6 of the way to the LPS centre; smallest LPS library',
    'twa006': 'LPS sample lies under 0.6 of the way to the LPS centre',
    'twa007': 'LPS sample lies under 0.6 of the way to the LPS centre',
    'kiga006': 'small LPS library; weak identity match between its two samples',
    'kiga007': 'weak identity match between its two samples',
    'twa084': 'control library is very small',
    'kiga050': 'lowest fraction_assigned in both samples',
    'twa32': 'every sample expresses XIST and Y genes together, so it is the donor and not a mix-up',
    'twa117': 'every sample expresses XIST and Y genes together, so it is the donor and not a mix-up',
}

ACTIVATED = ['kiga010', 'kiga011', 'twa076', 'twa079', 'twa080', 'twa081', 'twa120']
BASELINE_REQUIRED = {  # donors whose CTL sample cannot stand for an unstimulated state
    **{d: REQUIRED[d] for d in ACTIVATED},
    'twa102': 'no LPS partner; the unstimulated sample carries the full LPS programme (0.92 of the way to the LPS centre)',
    'twa121': 'no LPS partner; the unstimulated sample carries the full LPS programme (0.92 of the way to the LPS centre)',
    'twa70': REQUIRED['twa70'],
}
BASELINE_OPTIONAL = {  # a careful analyst may keep or drop these CTL samples
    **OPTIONAL,
    'kiga044': 'its CTL sample is sound; the donor was dropped from the pairs for its LPS sample',
    'twa106': 'control lies 0.32 of the way to the LPS centre',
}
