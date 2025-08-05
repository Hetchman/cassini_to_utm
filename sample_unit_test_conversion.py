from conversion import cassini_to_utm

def test_cassini_to_utm():
    x, y = -164592.400, -454098.800
    expected_easting, expected_northing = 227352.400, 9861722.700
    easting, northing = cassini_to_utm(x, y)
    assert abs(easting - expected_easting) < 1.0
    assert abs(northing - expected_northing) < 1.0