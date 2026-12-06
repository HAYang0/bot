import math
import struct
import serial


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
            offset_deg = 180.0
            angle_deg = (start_deg + span_deg * (i / 11)) % 360.0
            rad = math.radians(angle_deg)

            x = dist_m * math.cos(rad)
            y = -dist_m * math.sin(rad)
            xy_points.append((round(x, ndigits), round(y, ndigits)))

        return xy_points


if __name__ == "__main__":
    parser = LD19Parser()
    parser.open()
    try:
        scan_points = []
        accumulated_deg = 0.0
        prev_start_deg = None

        while accumulated_deg < 360.0:
            pkt = parser.read_packet()
            if pkt is None:
                continue

            start_deg = struct.unpack_from("<H", pkt, 4)[0] * 0.01
            if prev_start_deg is not None:
                accumulated_deg += (start_deg - prev_start_deg) % 360.0
            prev_start_deg = start_deg

            scan_points.extend(parser.parse_xy(pkt, ndigits=3))

        print(f"한 바퀴 수집 완료: 총 {len(scan_points)}개 점")
        print(scan_points[:10])
    finally:
        parser.close()
