from core.events import Frame, Hand
from vision.hand_position import palm_position


class DemoPilot:
    """Scripted landmark input for an explicitly labelled presentation."""
    def __init__(self):
        self.x, self.y = .5, .5

    def frame(self, game, mapper, timestamp, dt):
        target = (.5, .5)
        if game.name == "FRUIT SLASH":
            choices = [o for o in game.items if not o["bad"] and 70 < o["y"] < 480]
            if choices:
                o = min(choices, key=lambda a: abs(a["y"]-270))
                target = (o["x"]/960, (o["y"]+o["vy"]*.08)/540)
        elif game.name == "GRAVITY LAB":
            if game.held is not None:
                target = (.93, .77)
            elif game.objects:
                o = min(game.objects, key=lambda a: a["x"])
                target = (o["x"]/960, o["y"]/540)
        blend = min(1., dt*4)
        self.x += (target[0]-self.x)*blend
        self.y += (target[1]-self.y)*blend
        if mapper.ready:
            x,y = (c + (v-.5)*2*r for c,r,v in zip(mapper.center, mapper.radius, (self.x,self.y)))
        else:
            x,y = .18+.64*self.x, .20+.52*self.y
        offsets = ((0,.04),(-.03,.02),(-.05,0),(-.07,-.02),(-.08,-.04),
                   (-.03,-.02),(-.03,-.05),(-.03,-.07),(-.03,-.09),
                   (0,-.025),(0,-.06),(0,-.09),(0,-.12),
                   (.03,-.02),(.04,-.05),(.05,-.08),(.06,-.10),
                   (.05,0),(.07,-.02),(.08,-.04),(.09,-.06))
        points = tuple((x+dx,y+dy,0.) for dx,dy in offsets)
        hand = Hand("demo", points, 1)
        px,py = palm_position(hand)
        points = tuple((a+x-px,b+y-py,c) for a,b,c in points)
        return Frame(timestamp, (Hand("demo", points, 1),))
