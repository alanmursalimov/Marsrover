from grovepi import ultrasonicRead
from time import sleep



while True:
    print("D2:", ultrasonicRead(2), " D6:", ultrasonicRead(6), " D8:", ultrasonicRead(4), flush=True)
    sleep(0.2)