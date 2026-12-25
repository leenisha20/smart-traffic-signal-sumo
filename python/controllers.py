class FixedTime:
    """Does nothing: SUMO keeps running the fixed program from Step 2."""
    def __init__(self, traci):
        pass

    def step(self, t):
        pass


CONTROLLERS = {"fixed": FixedTime}
