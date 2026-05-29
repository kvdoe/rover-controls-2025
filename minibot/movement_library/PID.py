class PID:
    """
    ### PID class - create PID controller

    This class is used to simplify creation of PID controllers.

    #### Arguments:
        kP: The proportional constant (how reactive the PID controller is)
        kI: The integral constant (how impactful the PID controllelr is for small movements)
        kD: The derivative constant (how much to dampen the PID controller)
        outputRange: Upper and lower limit for PID output
        accumLimit: Limit for integral accumlation from errors

    #### Returns:
        A new PID controller object

    #### Examples:
        pid1 = PID(1)\\
        pid2 = PID(1, 0.5)\\
        pid3 = PID(1, 0.5, 0.25)
        pid4 = PID(1, 0.5, 0.25, [-1.0,1.0])
        pid5 = PID(1, outputRange=[0, 1.0])

        pid.calculate(target=90.0, current=0.0) # 90 degrees
    """

    def __init__(self,
                 kP=0.0,
                 kI=0.0,
                 kD=0.0,
                 outputRange=[-1.0, 1.0],
                 accumLimit=1000.0,
                 signChangeReset=False):
        self.kP = kP
        self.kI = kI
        self.kD = kD
        self.outputRange = outputRange
        self.accumLimit = accumLimit
        self.signChangeReset = signChangeReset

        self.prevError = 0.0
        self.integral = 0.0
        self.prevDir = 0.0 # Tracks current direction (i.e. which sign error is +/-)

    def getIntegralAccum(self):
        return self.integral

    def _getSign(self, val):
        return val/abs(val)

    def calculate(self, target, current) -> float:
        """
        ### Calculate method - calculate PID output

        This method is used to calculate a new output based on the previous output

        #### Arguments:
            target: Desired value
            current: Current value to compare to

        #### Returns:
            The control value as a float
        """
        # Calculate error
        error = target - current
        self.prevDir = self._getSign(error)

        # Accumlate error
        self.integral += error

        # Update derivative value
        derivative = error - self.prevError

        # Limit integral accumlation
        if self.kI != 0.0 and self.signChangeReset and self._getSign(error) != self._getSign(self.prevError): self.integral = 0.0
        if self.integral > self.accumLimit: self.integral = self.accumLimit
        if self.integral < -self.accumLimit: self.integral = -self.accumLimit

        # Keep track of previous error
        self.prevError = error

        # Calculate PID output
        controlValue = (self.kP * error) + (self.kI * self.integral) + (self.kD * derivative)

        # Limit PID output
        if controlValue > self.outputRange[1]: controlValue = self.outputRange[1]
        if controlValue < self.outputRange[0]: controlValue = self.outputRange[0]

        return controlValue

if __name__ == "__main__":
    import matplotlib.pyplot as plt
    import time
    
    plt.ion()
    try:
        fig, ax = plt.subplots(figsize=(20, 8))
        line, = ax.plot([], [], 'o')
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Current Value")
        ax.set_title("PID Controller Response (Real-time)")
        ax.grid(True)
    except:
        pass

    # Simulation configs
    pid = PID(kP=0.005, kI=0.0, kD=0.0, outputRange=[-1.0, 1.0])
    translationMultiplier = 25 # watts
    target = [90, 45, 180, 0]
    # target = [90, 0]
    errorMargin = 0.05
    current = 0
    currentTarget = 0
    history = []
    timestamps = []
    start_time = time.time()
    running = True
    
    while running:
        if abs(current - target[currentTarget]) < errorMargin:
            currentTarget += 1
            print(f"Target {currentTarget} reached: {target[currentTarget - 1]}")
            if currentTarget >= len(target):
                break
            time.sleep(2)
        current += translationMultiplier * pid.calculate(target[currentTarget], current)
        print(f"{time.time() - start_time:.2f}: {current:.2f}")
        history.append(current)
        timestamps.append(time.time() - start_time)

        try:
            line.set_xdata(timestamps)
            line.set_ydata(history)
            ax.relim()
            ax.autoscale_view()
            fig.canvas.draw()
            fig.canvas.flush_events()
        except NameError as e:
            time.sleep(0.05)
        except Exception as e:
            # print(f"Error during plotting: {e}")
            print(e)
            running = False  # Stop the simulation if plotting fails
            break

        time.sleep(0.01)

    print("Simulation finished.")
    plt.ioff()
    plt.show()
