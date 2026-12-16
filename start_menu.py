from rover import Rover #Rover library made by Claude
from main import drive, solar_panel_turning
from grovepi import * #GrovePi library
from time import sleep, time #time library

def start_menu():
    '''
    Small start screen for options. Made so that the rover doesn't run away while testing.
    Start menu options:
    auto: drive automatically, avoid obstacles, turn the solar panel
    wasd: drive manually with the keyboard (W/A/S/D, space = stop, Q = quit)
    test: type an angle to test the solar panel servo
    kal:  calibrate a servo (find min_us / max_us)
    '''
    rover = Rover(
        left=[(0x0F, "J1"), (0x0F, "J5")],
        right=[(0x0E, "J1"), (0x0E, "J5")],
        invert_right=True,
    )
    solar_panel_servo = rover.servo(channel=0, address=0x7F, min_us=2225, max_us=480)

    try:
        option = input("wasd/test/kal/auto: ")  
        #Programm asks what you want to do and you type the option in there
        if option == "auto": #auto drive
            while True:
                drive() #function for driving around and avoiding the obstacles
                solar_panel_turning() #turning the solar panel to the brighter side
        elif option == "stop":
            rover.stop()
   
        elif option == "test":#Test block for testing servos
            while True:
                angle = int(input("Winkel: "))#the typed angle
                solar_panel_servo.angle(angle) #command for setting the angle. The servo knows where it is. Made by Claude

        elif option == "kal": #calibration option
            solar_panel_servo.calibrate() #calibration command from Claudes library

        elif option == "wasd": #Control the rover with WASD
            rover.wasd(speed=100) #Claude's Code for driving around with WASD

    except KeyboardInterrupt:
        pass