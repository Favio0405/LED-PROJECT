USAGE:
Controls any neopixel led strip. User can change the color, brightness, turn the strip on and off, and select from different led effects by using a locally hosted web interface. 

SETUP:

Physical: 

NOTE: In my case both the led strip and the microcontroller required 5 volts. If they require different voltages you will need different power supplies for each.

1. To set this up you will need a 5V power supply, a neopixel addressable led strip, a microcontroller, and a logic level shifter if the microcontroller outputs a 3v signal and the strip expects 5v (Most common case)
2. Supply power to the microcontroller by connecting the positive voltage terminal of power supply to the VSYS pad on the microcontroller.
3. Supply power to the led strip.
4. All components must have a shared ground. Connect the microcontroller, strip and shifter to the ground terminals of the power supply.

NOTE: Depending on the microcontroller and logic level shifter that you use next steps might be different.

5. Connect 3v out pad on the microcontroller the VA pad on the shifter.
6. Connnect the gpio pad that will drive the data line to a any pad on A side of the shifter.
7. Connect the led strip data line to the corresponding pad on the B side of the shifter. Example: if you connected controller to A1, connect data line to B1, A2 - B2, A3 - B3 etc.
8. Connect the VB pad on the shifter to a positive voltage terminal on the power supply.
9. Connect any gpio pad on the controller to the OE (enable) pad on the shifter.
10. Plug in the power supply after flashing the firmware and code onto the microcontoller.  


Frontend:

NOTE: DO NOT deploy this to the public internet, this is meant to work on local network as it has no auth, no security, and offers direct hardware control. 

1. Change the IP address on app.tsx to the IP address of your microcontroller.
2. To deploy the application you have several options:

   a. Use the provided dockerfile file to build an image and execute it. Map whichever port on your machine you want to expose to port 80 on the container.

   b. Use the deploy.sh bash script I provided. This was originally written to deploy the app to raspberry pi 5 using a headless setup. It constructs the image, sends it to the device, then ssh into the device and
      runs it. It builds the image for ARM64 architecture, so only works when deploying to ARM64 device.

   c. Use another deployment method of your choice.

Backend:

NOTE: Most microcontrollers cant reliably connect to WPA3 networks, needs to connect to WPA2 network. Also cannot connect to 5G wifi, needs to connect to 2G band.  

1. Flash micropython firmware onto microcontroller. Code is originally written for raspberry pi pico 2w, other controllers might have different network APIs and might need some minor code modifications.
2. Copy boot.py and main.py into the microcontroller.
3. Depending on how you wired the components, you might need to edit the GPIO pin variables in the code.

   | On boot.py turn on the gpio pin thats connected to the enable pin of the logic level shifter.

   | On main.py instantiate the neopixel object with the pin that drives the data line.

5. Create a secrets.py file and add variables for your ssid and wifi password (recommended), or add the variables directly into main.py.
6. To ensure the frontend can always reach the backend, set a static ip address for the microcontroller. 
    
