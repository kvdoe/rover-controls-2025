import serial
import time

# Configure the serial port
ser = serial.Serial(
    port='/dev/ttyTHS1',  # Use the correct serial port for UART1_TXD on Jetson TX2
    baudrate=9600,        # Set the baud rate to match the motor controller's settings
    bytesize=serial.EIGHTBITS,
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    timeout=1
)

# Send the byte
byte_to_send = b'\x67'  # 01100111 in binary is 0x67 in hex
ser.write(byte_to_send)

# Wait a moment for data to be sent
time.sleep(0.1)

# Close the serial port
ser.close()
