import cv2

CONNECTIONS = (
    (0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
    (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),
    (13,17),(0,17),(17,18),(18,19),(19,20),
)


def draw_hand(image, points):
    h, w = image.shape[:2]
    coords = [(int(x*w), int(y*h)) for x,y,_ in points]
    for a,b in CONNECTIONS:
        cv2.line(image, coords[a], coords[b], (100, 220, 180), 2, cv2.LINE_AA)
    for point in coords:
        cv2.circle(image, point, 4, (230, 245, 240), -1, cv2.LINE_AA)
