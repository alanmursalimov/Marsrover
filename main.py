'''
Marsrover - main.py

Controls the class Marsrover (KSK). The rover drives on its own and avoids
obstacles with 3 ultrasonic sensors. A servo turns the solar panel towards
the brighter side, measured with 2 light sensors. A button was added to start
and stop the rover withour connecting to the pi via ethernet cable.

Hardware:
    1 Raspberry Pi
    1 Grove Pi & 1 I2C-Hub
    3 Ultrasonic sensors
    2 Light sensors
    (3 infrared temperature sensors): Only needed if you want to add them for a heat seeker mode
    4 DC motors & 2 DC motor drivers
    1 Servo motor & 1 Servo motor driver

    1 3D-printed solar panel
    1 3D-printed rover chassis (with 6 wheels)
    3 batteries (1 for the Raspberry Pi and servo motor, 2 for the DC motors)



External code:
    rover.py: motor/servo library, written by Claude (AI)
    grovepi: Dexter Industries GrovePi library
    time: Python time library

Authors: Alan Mursalimov, Timo Möckli
Date:    17.12.2026
'''


##Importing the libraries##
from rover import Rover #Rover library made by Claude
from grovepi import ultrasonicRead, analogRead, digitalRead, pinMode #GrovePi library
from time import sleep, time #time library



##digital ports of the Ultrasonic sensors##
middle_USS = 2 #middle
right_USS = 4 #right
left_USS = 6 #left

##analog ports of the light sensors##
right_light_sensor = 0 #right
left_light_sensor = 2 #left

##The button for making the rover drive and stop##
start_stop_button = 7

def main():
    '''
    Sets up the rover, the solar panel servo and the button
    Then runs the main loop: the button starts and stops the rover
    '''

    ##rover with all the ports. Used for all the motors (DC and servo). From Claude's library##
    rover = Rover(
        left=[(0x0F, "J1"), (0x0F, "J5")], #the left side/driver to which the 2 left motors are connected
        right=[(0x0E, "J1"), (0x0E, "J5")], #the right side/driver to which the 2 right motors are connected
        invert_right=True,  #the right side is inverted in terms of spinning direction
    )
    ##Servo connections. Servo motors connected on channels which are on the driver## 
    #The driver is connected to the 0x7F address on the I2C-Hub. 
    #min_us/max_us is the puls length at 0 and 180 degrees
    #The command .servo is from Claude's library
    solar_panel_servo = rover.servo(channel=0, address=0x7F, min_us=2225, max_us=480)
    pinMode(start_stop_button, "INPUT")#assigning the button the INPUT pinmode

    last_press_time = 0 #the time of the last switch
    button_status = 0 # second variable for switching the "virtual" button on and off

    ##Code to make the button start and stop the autonomous driving of the rover##
    ##The hint from Claude was to use time difference##
    while True: #loop so that it runs all the time
        time_difference = time() - last_press_time #saves the time of this switch
        if digitalRead(start_stop_button) == 1: #if the button is pressed
            print("pressed")
            if time_difference >= 0.1: # and if the time difference is over 0.1s
                button_status = 1 - button_status # changes the button's status each time the button is pressed
                last_press_time = time() #sets the time_difference variable to the current time to measure the difference
        
        if button_status == 1: #if the button's status is 1 it should drive automatically
            try:
                drive(rover)
                solar_panel_turning(solar_panel_servo)
            except OSError: #a motor or sensor doesn't answer (I2C Error). Error suggested by Claude
                print("I2C error")
                button_status = 0 #rover stops
        else: #if it's something else (0) then it should stop
            rover.stop()
        sleep(0.05) #small pauses so that the pi doesn't crash

def drive(rover):
    '''
    Function for driving the rover and avoiding obstacles
    '''
    min_distance = 30

    ##distances the Ultrasonicsensors measured##
    distance_middle_USS = ultrasonicRead(middle_USS)
    sleep(0.03)
    distance_right_USS = ultrasonicRead(right_USS)
    sleep(0.03)
    distance_left_USS = ultrasonicRead(left_USS)

    if distance_middle_USS <= min_distance: #if the distance is under 30cm
        turn(rover, distance_right_USS, distance_left_USS) #run function turn
    ##another part which also makes use of the side ultrasonicsensors. Makes the rover "smarter"##
    #if the distance from the right/left side is under 30 it should turn to the opposing side
    elif distance_right_USS < min_distance:
        rover.turn_left(100, seconds=0.5) #turns left for 0.5 seconds at full speed. Function from Claude's library
    elif distance_left_USS < min_distance:
        rover.turn_right(100, seconds=0.5)
    else:
        rover.forward(50) #or drive forward at 50% of max_speed. From Claude's library
    
    print(f"right:{distance_right_USS}") #for testing
    print(f"left:{distance_left_USS}")


def turn(rover, distance_right_USS, distance_left_USS):
    '''
    Function for turning the rover to the more open side so it avoids obstacles
    '''
    rover.stop() #fuction made by Claude to make the motors stop turning
    sleep(1)
    ##part for deciding which way to turn##
    if distance_right_USS > distance_left_USS: #If the right side is more open to the rover
        rover.turn_right(100, seconds=1) #turns right at 100% speed for 1s
    else: #if the left side is more open to the rover
        rover.turn_left(100, seconds=1) #turns left at 100% speed for 1s

def solar_panel_turning(solar_panel_servo):
    '''
    Function for turning the 3D-printed solar panel by 180 degrees to whichever side is the brightest.
    Brightness is measured with light sensors.
    '''
    #Reading the values of the light sensors
    value_right_light_sensor = analogRead(right_light_sensor)
    value_left_light_sensor = analogRead(left_light_sensor)

    #determining to which side the motor should turn. The side with the higher value (lighter) is the "winner"
    if value_left_light_sensor > value_right_light_sensor:
        solar_panel_servo.angle(180) #Claude's code from the library. Controls the servo and spins it to a desired angle
    elif value_left_light_sensor < value_right_light_sensor:
        solar_panel_servo.angle(0)


main()