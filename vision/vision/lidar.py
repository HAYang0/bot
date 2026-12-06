import serial
import struct
import math

PORT = '/dev/serial0'
BAUD = 230400
PACKET_LEN = 47

buf = bytearray()  # 라이다에서 전달하는 패킷을 모아놓을 수 있는 임시 버퍼
found = 0

with serial.Serial(PORT, baudrate=BAUD, timeout=0.5) as ser:
    while found < 5:
        chunk = ser.read(128)
        if not chunk:
            continue
        buf.extend(chunk)

        while len(buf) >= 2:
            idx = buf.find(b"\x54")
            if idx == -1:
                buf.clear()
                break
            if idx > 0:
                del buf[:idx]

            if len(buf) < 2:
                break
            if buf[1] != 0x2C:
                del buf[0]
                continue
            if len(buf) < PACKET_LEN:
                break

            pkt = bytes(buf[:PACKET_LEN])
            del buf[:PACKET_LEN]
            found += 1


            start_angle_raw = struct.unpack_from("<H", pkt, 4)[0]
            end_angle_raw = struct.unpack_from("<H", pkt, 42)[0]
            start_deg = start_angle_raw * 0.01
            end_deg = end_angle_raw * 0.01
            span_deg = (end_deg - start_deg) % 360.0


            xy_points = []
            for i in range(12):
                dist_mm, intensity = struct.unpack_from('<HB', pkt, 6+i*3)
                if dist_mm == 0:
                    continue

                dist_m = dist_mm / 1000.0
                angle_deg = (start_deg + span_deg * (i / 11)) % 360
                rad = math.radians(angle_deg)

                x = dist_m * math.cos(rad)
                y = dist_m * math.sin(rad)
                xy_points.append((round(x, 3), round(y, 3)))

            print(f'[{found}] {xy_points}')
