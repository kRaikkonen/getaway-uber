# The one place for the size of the map (metres, +x east, -z north, 0/0 = 40.7642 N 111.87 W) and for where the bake reads and writes.
# The map with the whole campus and 600 South; CITY_EAST=0 bakes the smaller one of before (its files in .cache). The slow intermediate results lie in .cache_east.
import os
ROOT = 'D:/rally/Getaway'; EAST = os.environ.get('CITY_EAST', '1') == '1'
B = dict(x0=-2064., z0=-892., x1=4236. if EAST else 2186., z1=924. if EAST else 686.)      # where one can drive
F = dict(x0=-2120., z0=-930., x1=4300. if EAST else 2230., z1=950. if EAST else 760.)      # the baked fields: some margin more; whole multiples of 2 m
CACHE = ROOT + ('/tools/city/.cache_east/' if EAST else '/tools/city/.cache/')
PUB = ROOT + '/public/city/'                                             # what others made: landmarks, dressing
TREE = 10 if EAST else 14                                                # steps a metre of the trees' x (16 bits)
OUT = os.environ.get('CITY_OUT', PUB)
