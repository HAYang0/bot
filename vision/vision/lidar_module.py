import math
import struct
import serial
import numpy as np

class LD19Parser:
    PACKET_LEN = 47
    HEADER = b"\x54\x2c"

    def __init__(
        self,
        port: str = "/dev/serial0",
        baudrate: int = 230400,
        timeout: float = 0.5,
    ):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.buf = bytearray()
        self.ser: serial.Serial | None = None

    def open(self):
        if self.ser is None or not self.ser.is_open:
            self.ser = serial.Serial(self.port, baudrate=self.baudrate, timeout=self.timeout)

    def close(self):
        if self.ser is not None and self.ser.is_open:
            self.ser.close()

    def read_packet(self) -> bytes | None:
        if self.ser is None or not self.ser.is_open:
            raise RuntimeError("Serial port is not open.")

        while True:
            while len(self.buf) >= 2:
                idx = self.buf.find(self.HEADER[0])
                if idx == -1:
                    self.buf.clear()
                    break
                if idx > 0:
                    del self.buf[:idx]

                if len(self.buf) < 2:
                    break
                if self.buf[1] != self.HEADER[1]:
                    del self.buf[0]
                    continue
                if len(self.buf) < self.PACKET_LEN:
                    break

                pkt = bytes(self.buf[: self.PACKET_LEN])
                del self.buf[: self.PACKET_LEN]
                return pkt

            chunk = self.ser.read(128)
            if not chunk:
                return None
            self.buf.extend(chunk)

    def parse_xy(self, pkt: bytes, ndigits: int = 3) -> list[tuple[float, float]]:
        start_angle_001deg = struct.unpack_from("<H", pkt, 4)[0]
        end_angle_001deg = struct.unpack_from("<H", pkt, 42)[0]
        start_deg = start_angle_001deg * 0.01
        end_deg = end_angle_001deg * 0.01
        span_deg = (end_deg - start_deg) % 360.0

        xy_points = []
        for i in range(12):
            dist_mm, _intensity = struct.unpack_from("<HB", pkt, 6 + i * 3)
            if dist_mm == 0:
                continue

            dist_m = dist_mm / 1000.0
            angle_deg = (start_deg + span_deg * (i / 11)) % 360.0
            rad = math.radians(angle_deg)

            x = dist_m * math.cos(rad)
            y = -dist_m * math.sin(rad)
            xy_points.append((round(x, ndigits), round(y, ndigits)))

        return xy_points

    def read_scan(self, max_empty=3):
        points, accumulated, prev_start_deg, empty = [], 0.0, None, 0
        while accumulated < 360.0:
            pkt = self.read_packet()
            if pkt is None:
                empty += 1
                if empty >= max_empty:
                    break
                continue
            empty = 0
            start_deg = struct.unpack_from("<H", pkt, 4)[0] * 0.01
            if prev_start_deg is not None:
                accumulated += (start_deg - prev_start_deg) % 360.0
            prev_start_deg = start_deg
            points.extend(self.parse_xy(pkt))
        return np.array(points, dtype=float).reshape(-1, 2)

    @staticmethod
    def front_half(points_xy):
        'x >= 0인 점만 남김 (-90 ~ +90도)'
        return points_xy[points_xy[:, 0] >= 0.0]


if __name__ == "__main__":
    parser = LD19Parser()
    parser.open()
    try:
        points = parser.front_half(parser.read_scan())
        print(f"앞쪽 점 {len(points)}개")
        print(points)
        np.set_printoptions(threshold=np.inf)
        np.savetxt("points.txt", points, fmt="%.3f")
    finally:
        parser.close()
