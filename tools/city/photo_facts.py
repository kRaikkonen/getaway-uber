# What the photographs in D:/rally/geodata/slc/photos show of buildings that are not modelled by hand: read by eye, keyed by OSM name.
# col: wall albedo (linear), as in open shade; w, h: the window's share of bay and storey.
BY_NAME = {
    'Zions Bank Building': dict(type='office', col=(.46, .455, .43), lay='concrete', bay=3.1, w=.80, h=.62, sill=.2, pan=2, tr=0, mir=.24, tint=(.42, .58, .80), rev=.3, frame=.1),        # city_creek/4, main_street/4
    'Key Bank Tower': dict(type='tower', col=(.13, .098, .08), lay='concrete', bay=1.7, w=.62, h=.66, sill=.16, mir=.2, tint=(.50, .40, .32), rev=.2, frame=.05),                            # state_street/3
    'Wallace F. Bennett Federal Building': dict(type='office', col=(.40, .385, .35), lay='concrete', bay=1.6, w=.5, h=.62, sill=.2, mir=.16, tint=(.5, .55, .58), rev=.45, frame=.08),       # state_street/3 (left)
    'Eagle Gate Apartments': dict(type='apartments', col=(.30, .235, .17), lay='brick', tile=2.1, bay=2.9, w=.42, h=.58, tr=1, frame=.6, rev=.2),                                          # state_street/2
    'Dinwoodey Furniture Building': dict(type='oldbrick', col=(.36, .31, .24), lay='plaster', bay=3.4, w=.62, h=.6, tr=1, frame=.2),
    'Commercial Club': dict(type='civic', col=(.42, .38, .30), bay=3.2, w=.52, h=.6),
}
