# Utility: save the given asset paths. ARGS: paths.
for p in ARGS: log('%s saved %s' % (p, EAL.save_asset(p, False)))
