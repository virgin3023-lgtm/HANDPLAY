from vision.control_space import screen_point


def test_comfortable_area_reaches_all_edges():
    assert screen_point(.18,.20) == (0,0)
    x,y = screen_point(.82,.72)
    assert abs(x-1) < 1e-8 and abs(y-1) < 1e-8
    assert screen_point(.5,.46) == (.5,.5)
    assert screen_point(-1,2) == (0,1)
