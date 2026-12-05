import RPi.GPIO as gpio
import time

class MotorController:
    def __init__(self):
        # 핀 설정
        self.right_pwm_pin = 12
        self.left_pwm_pin = 13
        self.pwm_frequency = 1000

        # 라즈베리파이 gpio 설정
        gpio.setmode(gpio.BCM)  # gpio 핀으로 셋업

        gpio.setup(self.right_pwm_pin, gpio.OUT)
        gpio.setup(self.left_pwm_pin, gpio.OUT)

        self.pwm_right = gpio.PWM(self.right_pwm_pin, self.pwm_frequency)
        self.pwm_left = gpio.PWM(self.left_pwm_pin, self.pwm_frequency)
        self.pwm_right.start(0)
        self.pwm_left.start(0)

    def drive_wheels(self, right_pwm_cmd, left_pwm_cmd):
        # gpio로 하드웨어 제어

        self.pwm_right.ChangeDutyCycle(right_pwm_cmd)
        self.pwm_left.ChangeDutyCycle(left_pwm_cmd)

    def stop(self):
        self.pwm_right.ChangeDutyCycle(0)
        self.pwm_left.ChangeDutyCycle(0)

    def close(self):
        self.stop()
        self.pwm_right.stop()
        self.pwm_left.stop()
        gpio.cleanup()


if __name__ == '__main__':
        motor = MotorController()
        motor.drive_wheels(40, 80)
        time.sleep(4)
        motor.stop()
