P2 = [
 (100.68, 101.45, 's:normal ga|b:videos'),
 (101.45, 102.34, 'k:Food Videos'),
 (102.61, 103.84, 's:and|k:Exploring|s:videos'),
 (104.18, 105.03, 's:past lo|b:chesanu'),
 (105.34, 107.04, 's:but ippudaithe|b:inkoddiga'),
 (107.39, 108.70, 'k:Kothaga|s:meetho'),
 (108.96, 110.40, 's:na|k:Journey|s:start cheyalani'),
 (111.48, 113.40, 's:anna, mari|k:Moto Vlogging|s:loki diguthunnaru'),
 (113.60, 115.26, 's:{N} Vlogs ni|k:em chesthunnaru?'),
 (115.67, 116.95, 's:moto vlogging|k:Kaadu bro'),
 (120.98, 122.98, 's:so manamu deeniki|k:Dedicated ga'),
 (128.07, 130.57, 's:so mee|k:Support|s:undali'),
 (131.26, 132.27, 's:munduku velladam ani|b:korukuntu'),
 (132.58, 134.21, 'k:Munduku|s:velthunnanu'),
 (135.87, 137.03, 'k:Definitely|s:anna, definitely!'),
]
ENDSUB = 'Bikes  •  Reviews  •  Rides'
PUNCH = [35.9, 58.9, 85.4, 103.0, 129.0, 135.9]
def VIS2(vis, PL):
    vis('card', 107.39, 110.50, [('39912', 1.0, dict(z=[1.0, 1.12], f=[.62, .5]))])
    vis('trio', 116.95, 120.55, [('41931', 12.0, dict(t='Moto Reviews', o=T(116.98), f=[.6, .5])), ('41944', 3.4, dict(t='Bike Content', o=T(117.75), f=[.42, .5])), ('4136', .2, dict(t='Moto Vlogging', o=T(118.55), f=[.5, .6]))])
    vis('rename', 123.18, 127.90, [('src', 184.4, dict(z=[1.1, 1.2]))], name=NAME, old=OLD, neww=NEW, strike=T(124.45), new=T(125.92), new2=T(126.38))
