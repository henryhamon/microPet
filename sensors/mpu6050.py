import machine
import time
import struct

class MPU6050:
    def __init__(self, i2c, addr=0x68):
        self.i2c = i2c
        self.addr = addr
        try:
            self.i2c.writeto_mem(self.addr, 0x6B, b'\x00') # Wake up
            print("MPU6050 init success")
        except:
            print("MPU6050 init failed")

    def read_accel(self):
        try:
            # Read 6 bytes starting from 0x3B (Accel X, Y, Z)
            data = self.i2c.readfrom_mem(self.addr, 0x3B, 6)
            # Unpack as signed short (big-endian)
            ax, ay, az = struct.unpack('>hhh', data)
            # Convert to G roughly (16384 LSB/g)
            return (ax/16384.0, ay/16384.0, az/16384.0)
        except:
            return (0,0,1)

    def detect_gesture(self):
        """Returns: 'NONE', 'SHAKE', 'TILT_L', 'TILT_R', 'TILT_F', 'TILT_B'"""
        ax, ay, az = self.read_accel()
        
        # Shake Detection (Total acceleration vector change)
        total_accel = abs(ax) + abs(ay) + abs(az)
        if total_accel > 2.5: # Threshold for shake
            return "SHAKE"
            
        # Tilt Detection (Static)
        if ax > 0.6: return "TILT_L"
        if ax < -0.6: return "TILT_R"
        if ay > 0.6: return "TILT_B"
        if ay < -0.6: return "TILT_F"
        
        return "NONE"