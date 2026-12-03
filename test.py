from grovepi import * #GrovePi library

USS = 8

while True:
    distance = ultrasonicRead(USS)

    print(distance)