def palm_position(hand):
    points = hand.points
    return tuple(sum(points[i][axis] for i in (0, 5, 9, 13, 17))/5 for axis in (0, 1))
