# Removes the scratch ABP_Hero_Probe (a copy of ABP_Hero made while probing anim nodes for the torch work) if nothing references it.
P = '/Game/Characters/Hero/ABP_Hero_Probe'
if EAL.does_asset_exist(P):
    refs = EAL.find_package_referencers_for_asset(P, False)
    log('referencers: %s' % list(refs))
    if not refs: log('deleted: %s' % EAL.delete_asset(P))
else: log('not there')
