import Jetson.GPIO as GPIO
import time
# the ground is on 20 and the live is on 18
class LEDStatus:
    def __init__(self, pin):
        self.led_pin = pin  # Assign the GPIO pin
        GPIO.setmode(GPIO.BOARD)  # Use BOARD pin numbering
        GPIO.setup(self.led_pin, GPIO.OUT)  # Set the LED pin as an output

    def led_on(self):
        GPIO.output(self.led_pin, GPIO.HIGH)  # Turn on the LED
        print("LED is ON")

    def led_off(self):
        GPIO.output(self.led_pin, GPIO.LOW)  # Turn off the LED
        print("LED is OFF")

    def led_blink(self, duration, interval):
        """Blink the LED for a specified duration and interval."""
        end_time = time.time() + duration
        while time.time() < end_time:
            self.led_on()  # Turn the LED on
            time.sleep(interval)  # Keep it on for the interval
            self.led_off()  # Turn the LED off
            time.sleep(interval)  # Keep it off for the interval

    def cleanup(self):
        GPIO.cleanup()  # Clean up all the GPIO pins used


def main():
    led_status = LEDStatus(18)  # Create an LEDStatus instance with pin 18

    try:
        while True:
            # Ask the user to input a command
            user_input = input("Enter 'on' to turn the LED on, 'off' to turn it off, 'blink' to blink the LED, or 'exit' to quit: ").strip().lower()

            if user_input == 'on':
                led_status.led_on()
            elif user_input == 'off':
                led_status.led_off()
            elif user_input == 'blink':
                duration = float(input("Enter blink duration in seconds: "))
                interval = float(input("Enter blink interval in seconds: "))
                led_status.led_blink(duration, interval)
            elif user_input == 'exit':
                print("Exiting program...")
                break
            else:
                print("Invalid input. Please enter 'on', 'off', 'blink', or 'exit'.")

    except KeyboardInterrupt:
        print("Exiting program")

    finally:
        led_status.cleanup()  # Clean up GPIO when done


if __name__ == "__main__":
    main()
