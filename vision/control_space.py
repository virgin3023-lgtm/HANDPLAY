def screen_point(x, y):
    """Map the comfortable central camera area to the entire play surface."""
    return max(0.0, min(1.0, (x-.18)/.64)), max(0.0, min(1.0, (y-.20)/.52))
