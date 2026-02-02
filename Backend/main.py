import machine, neopixel, time, secrets, network, socket, ujson as json, random, _thread, math, sys
from collections import namedtuple

ssid = secrets.network["ssid"]
password = secrets.network["password"]

NUM_LEDS = 150
PIN = 0
leds = neopixel.NeoPixel(machine.Pin(PIN), NUM_LEDS)

stateLock = _thread.allocate_lock()
stateToken = 0

def randomRGB():
    r = random.randint(0, 255)
    g = random.randint(0, 255)
    b = random.randint(0, 255)
    
    return (r, g, b)

#Produces random colors but biases vivid colors avoiding whites and greys
def randomVividRGB():
    h = random.random()  # 0.0–1.0
    s = 1.0
    v = 1.0

    i = int(h * 6)
    f = (h * 6) - i
    p = 0
    q = 1 - f
    t = f

    i = i % 6
    if i == 0:
        r, g, b = 1, t, 0
    elif i == 1:
        r, g, b = q, 1, 0
    elif i == 2:
        r, g, b = 0, 1, t
    elif i == 3:
        r, g, b = 0, q, 1
    elif i == 4:
        r, g, b = t, 0, 1
    else:
        r, g, b = 1, 0, q

    return (int(r * 255), int(g * 255), int(b * 255))

def fillRange(start, end, color):
    for i in range(start, end):
        leds[i] = color
def isOff(start, end):
    for i in range(start, end):
        if leds[i] != (0, 0, 0):
            return False
    return True

def fadeColorAll(target, startToken):
    global  stateToken
    current = list(leds[0])          # Get current color as a list
    target = list(target)           # Ensure target is a list
    step = 5                        # Amount to change each iteration

    done = [False, False, False]

    while not all(done):
        if startToken != stateToken: return
        
        newColor = [0, 0, 0]
        for i in range(3):
            if current[i] < target[i]:
                newColor[i] = min(current[i] + step, target[i])
            elif current[i] > target[i]:
                newColor[i] = max(current[i] - step, target[i])
            else:
                newColor[i] = current[i]
                done[i] = True

            current[i] = newColor[i]

        leds.fill(tuple(newColor)) 
        leds.write()
        time.sleep(0.05)
        

def fadeColorSingle(targetList, startToken):
    global stateToken
    step = 5
    done = False
    
    while not done:
        if startToken != stateToken: return
        
        done = True 
        for i in range(NUM_LEDS):
            current = leds[i]
            target = targetList[i]
            newColor = [0, 0, 0]
            for j in range(3):
                if current[j] < target[j]:
                    newColor[j] = min(current[j] + step, target[j])
                    done = False 
                elif current[j] > target[j]:
                    newColor[j] = max(current[j] - step, target[j])
                    done = False 
                else:
                    newColor[j] = current[j]
                    
            leds[i] = tuple(newColor)
        leds.write()
        time.sleep(0.05)

def adjustBrightness(rgb, brightness):
    factor = max(0, min(100, brightness)) / 100.0
    r = int(rgb[0] * factor)
    g = int(rgb[1] * factor)
    b = int(rgb[2] * factor)
    return (r, g, b)

class SolidColorState:
    def __init__(self, hexColor, brightness):
        hexColor = hexColor.lstrip("#")
        r = int(hexColor[0:2], 16)
        g = int(hexColor[2:4], 16)
        b = int(hexColor[4:6], 16)
        self.rgb = adjustBrightness((r, g, b), brightness)
    
    def run(self, token):
        global stateToken
        # fade to the target solid color once
        fadeColorAll(self.rgb, token)

        # after reaching the color, just sleep and re-check for state change
        # (keeps the thread cooperative)
        while True:
            if token != stateToken:
                break
            time.sleep(0.2)

class RandomColorState:
    def __init__(self, brightness):
        self.brightness = brightness
    
    def run(self, token):
        global stateToken
        while True:
            if token != stateToken:
                break
            colors = [adjustBrightness(randomRGB(), self.brightness) for _ in range(NUM_LEDS)]
            fadeColorSingle(colors, token)
            # short pause between randomizations
            if token != stateToken:
                break
            time.sleep(0.2)

class RandomSolidState:
    def __init__(self, brightness):
        self.brightness = brightness
    
    def run(self, token):
        global stateToken
        while True:
            if token != stateToken:
                break
            target = adjustBrightness(randomRGB(), self.brightness)
            fadeColorAll(target, token)
            if token != stateToken:
                break
            time.sleep(0.2)
            


class BounceState:
    def __init__(self, hexColor, brightness):
        hexColor = hexColor.lstrip("#")
        r = int(hexColor[0:2], 16)
        g = int(hexColor[2:4], 16)
        b = int(hexColor[4:6], 16)
        self.rgb = adjustBrightness((r, g, b), brightness)
        self.length = NUM_LEDS // 10
        
    def run(self, token):
        global stateToken
        
        leds.fill((0, 0, 0))
        
        fillRange(0, self.length, self.rgb)
        leds.write()
        
        tail = 0
        head = self.length - 1
        
        #True foward, false backward
        direction = True
        
        while True:
            if(token != stateToken):
                break
            
            if direction:
                head += 1
                tail += 1
                leds[head] = self.rgb
                leds[tail] = (0, 0, 0)
                if head >= NUM_LEDS - 1:
                    leds[head] = (0, 0, 0)
                    direction = False
            else:
                head -= 1
                tail -= 1
                leds[tail] = self.rgb
                leds[head] = (0, 0 ,0)
                if tail <= 0:
                    leds[tail] = (0, 0, 0)
                    direction = True
            leds.write()
            if token != stateToken:
                break
             


class FlashState():
    def __init__(self, hexColor, brightness):
        hexColor = hexColor.lstrip("#")
        r = int(hexColor[0:2], 16)
        g = int(hexColor[2:4], 16)
        b = int(hexColor[4:6], 16)
        self.rgb = adjustBrightness((r, g, b), brightness)
    
    def run(self, token):
        global stateToken
        
        while True:
            if(token != stateToken):
                break
            leds.fill(self.rgb)
            leds.write()
            time.sleep(0.5)
            if(token != stateToken):
                break
            leds.fill((0, 0, 0))
            leds.write()
            time.sleep(0.5)
            if(token != stateToken):
                break

class FadeState():
    def __init__(self, hexColor, brightness):
        hexColor = hexColor.lstrip("#")
        r = int(hexColor[0:2], 16)
        g = int(hexColor[2:4], 16)
        b = int(hexColor[4:6], 16)
        self.rgb = (r, g, b)
        self.maxBrightness = brightness
        
    def run(self, token):
        global stateToken
        brightness = self.maxBrightness
        #True - increasing brightness False - decreasing brightness
        direction = False 
        step = 5
        leds.fill(adjustBrightness(self.rgb, brightness))
        leds.write()
        
        while True:
            if(token != stateToken):
                break
            
            if direction:
                brightness = min(self.maxBrightness, brightness + step)
                if(brightness >= self.maxBrightness):
                    direction = False
            else:
                brightness = max(0, brightness - step)
                if(brightness <= 0):
                    direction = True
                
            leds.fill(adjustBrightness(self.rgb, brightness))
            leds.write()
            time.sleep(0.05)
            if(token != stateToken):
                break
            

class ChaseState():
    
    class Strip():
        def __init__(self, length, rgb, brightness):
            self.length = length
            self.rgb = adjustBrightness(rgb, brightness)
            self.head = 0
            self.tail = 0
            self.done = False
            
        
        def update(self):
            if self.length > self.head:
                leds[self.head] = self.rgb
                self.head += 1
            elif self.head >= NUM_LEDS - 1:
                leds[self.tail] = (0, 0, 0)
                self.tail += 1
                if self.tail == self.head:
                    self.done = True
            else:
                leds[self.head] = self.rgb
                leds[self.tail] = (0, 0, 0)
                self.head += 1
                self.tail += 1
                
    class TrailingStrip():
        def __init__(self, length, rgb, maxBrightness):
            self.length = length
            self.head = 0
            self.tail = 0
            self.done = False
            self.maxBrightness = maxBrightness
            self.colorList = []
            step = maxBrightness / length
            for i in range(length):
                self.colorList.append(adjustBrightness(rgb, maxBrightness - (step * i)))
                        
                    
        def trail(self):
            for i in range (0, min(self.head, self.length)):
                pos = self.tail + i
                if pos < NUM_LEDS:
                    leds[pos] = self.colorList[self.length - 1 - i]
            off_pos = self.tail - 1
            if off_pos >= 0:
                leds[off_pos] = (0, 0, 0)
        def update(self):
            if self.length > self.head:
                self.head += 1
            elif self.head >= NUM_LEDS - 1:
                self.tail += 1
                if self.tail == self.head:
                    self.trail()
                    self.done = True
                    return
            else:
                self.head += 1
                self.tail += 1
            self.trail()
                        
    def __init__(self, hexColor, brightness, random, trail):
        hexColor = hexColor.lstrip("#")
        r = int(hexColor[0:2], 16)
        g = int(hexColor[2:4], 16)
        b = int(hexColor[4:6], 16)
        self.random = random
        self.trail = trail
        self.brightness = brightness
        self.rgb = (r, g, b) if not random else None
    
    def run(self, token):
        global stateToken
        
        leds.fill((0, 0, 0))
        leds.write()
        
        length = NUM_LEDS // 10 if not self.trail else NUM_LEDS // 3
        stripList = []
        
        while True:
            if token != stateToken:
                break
            
            rgb = self.rgb if not self.random else randomVividRGB()
            
            if isOff(0, length * 2):
                if not self.trail:
                    stripList.append(self.Strip(length, rgb, self.brightness))
                else:
                    stripList.append(self.TrailingStrip(length, rgb, self.brightness))
            remove = []
            
            for strip in stripList:
                strip.update()
                leds.write()
                if(strip.done):
                    remove.append(strip)
            
            for strip in remove:
                stripList.remove(strip)
                
            if token != stateToken:
                break
            

class TheaterChaseState():
    def __init__(self, hexColor, brightness, random):
        hexColor = hexColor.lstrip("#")
        r = int(hexColor[0:2], 16)
        g = int(hexColor[2:4], 16)
        b = int(hexColor[4:6], 16)
        self.random = random
        self.maxBrightness = brightness
        self.rgb = (r, g, b) if not random else None
        
    def run(self, token):
        global stateToken
        
        leds.fill((0, 0, 0))
        leds.write()
        
        direction = True
        counter = 0
        
        maxBrightness = max(min(100, self.maxBrightness), 20)
        minBrightness = max(10, int(self.maxBrightness * 0.3))
        
        while True:
            color = self.rgb if not self.random else randomVividRGB()
            if counter >= 25:
                direction = False if direction else True
                counter = 0
            for i in range(3):
                offset = i if direction else i * -1
                for j in range(NUM_LEDS):
                    if (j + offset) % 3 == 0:
                        leds[j] = adjustBrightness(color, random.randint(minBrightness, maxBrightness))
                    else:
                        r, g, b = leds[j]
                        leds[j] = (int(r * 0.1), int(g * 0.1), int(b * 0.1))
                leds.write()
                if(token != stateToken):
                    return 
                time.sleep(0.05)
            counter += 1


class WaveState():
    def __init__(self, hexColor, brightness):
        hexColor = hexColor.lstrip("#")
        r = int(hexColor[0:2], 16)
        g = int(hexColor[2:4], 16)
        b = int(hexColor[4:6], 16)
        self.rgb = (r, g, b)
        self.brightness = brightness
        step = math.pi / (NUM_LEDS - 1)
        self.sine = [(math.sin(i * step) + 1) / 2.0 for i in range(NUM_LEDS)]
    
    def run(self, token):
        global stateToken
        
        while True:
            offset = 0
            
            if(token != stateToken):
                break
            
            for i in range(NUM_LEDS):
                idx = (i + offset) % NUM_LEDS
                leds[idx] = adjustBrightness(self.rgb, self.brightness * self.sine[i])
            
            leds.write()
            
            if(token != stateToken):
                break
            
            offset = (offset + 1) % NUM_LEDS
            
            time.sleep(0.05)

def ledWorker():
    global currentState, stateToken
    while True:
        # snapshot state under lock
        stateLock.acquire()
        state = currentState
        token = stateToken
        stateLock.release()
        
        if state is None:
            # nothing to do yet
            leds.fill((0,0,0))
            leds.write()
            time.sleep(0.1)
            continue

        try:
            state.run(token)

        except Exception as e:
            print("LED worker error:", e)
            time.sleep(0.5)




def connect():
    wlan.connect(ssid, password)
    while wlan.isconnected() == False :
        print("connecting, please wait...")
        time.sleep(1)
    print("connected: IP= ", wlan.ifconfig()[0])

def sendHeaders(conn):
    conn.send(
        b"HTTP/1.1 200 OK\r\n"
        b"Content-Type: application/json\r\n"
        b"Access-Control-Allow-Origin: *\r\n\r\n"
    )

def handleStatePost(data):
    global currentState, stateToken
    response = None
    
    try:
        mode = data.get("mode")
        ok = False 
        state = None
        if mode == "Solid Color":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = SolidColorState(hexColor=color, brightness=brightness)
            ok = True
        elif mode == "Random":
            brightness = data.get("brightness")
            state = RandomColorState(brightness=brightness) 
            ok = True 
        elif mode == "Random Solid":
            brightness = data.get("brightness")
            state = RandomSolidState(brightness=brightness)
            ok = True
        elif mode == "Bounce":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = BounceState(hexColor=color, brightness=brightness)
            ok = True
        elif mode == "Flash":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = FlashState(hexColor=color, brightness=brightness)
            ok = True
        elif mode == "Fade":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = FadeState(hexColor=color, brightness=brightness)
            ok = True
        elif mode == "Chase":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = ChaseState(hexColor=color, brightness=brightness, random=False, trail=False)
            ok = True
        elif mode == "Random Chase":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = ChaseState(hexColor=color, brightness=brightness, random=True, trail=False)
            ok = True
        elif mode == "Trailing Chase":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = ChaseState(hexColor=color, brightness=brightness, random=False, trail=True)
            ok = True
        elif mode == "Trailing Chase Random":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = ChaseState(hexColor=color, brightness=brightness, random=True, trail=True)
            ok = True
        elif mode == "Theater Chase":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = TheaterChaseState(hexColor=color, brightness=brightness, random=False)
            ok = True
        elif mode == "Theater Chase Random":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = TheaterChaseState(hexColor=color, brightness=brightness, random=True)
            ok = True
        elif mode == "Wave":
            color = data.get("color", "#000000")
            brightness = data.get("brightness")
            state = WaveState(hexColor=color, brightness=brightness)
            ok = True
        if ok == True:
            stateLock.acquire()
            currentState = state
            stateToken += 1
            stateLock.release()
            response = '{"status": "ok"}'
        else: response = '{"status": "error"}' 
    except Exception as e:
        print("Error:", e)
        print("response:", response)
        response = '{"status": "error"}'
    print("response:", response)
    return response

def handlePowerPost(data):
    global currentState, stateToken
    try:
        power = data.get("power")
        print("power: ", power)
        if not power:
            stateLock.acquire()
            currentState = None
            stateToken += 1
            stateLock.release()
        response = '{"status": "ok"}'
    except Exception as e:
        print("Error:", e)
        response = '{"status": "error"}'
    print("response: ", response)
    return response

def readRequest(conn):
    # Read until we get the header-body separator
    requestData = b""
    while b"\r\n\r\n" not in requestData:
        chunk = conn.recv(512)
        if not chunk:
            break
        requestData += chunk

    # Split headers and body
    parts = requestData.split(b"\r\n\r\n", 1)
    headers = parts[0].decode()
    body = parts[1] if len(parts) > 1 else b""

    # Find Content-Length
    contentLength = 0
    for line in headers.split("\r\n"):
        if line.lower().startswith("content-length:"):
            try:
                contentLength = int(line.split(":")[1].strip())
            except ValueError:
                pass
            break

    # Read the remaining body bytes if any
    while len(body) < contentLength:
        chunk = conn.recv(512)
        if not chunk:
            break
        body += chunk

    return headers, body.decode()

def listenRequests():
    
    addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(5)
    print("Listening on ", addr)

    while True:
        conn, addr = s.accept()
        print("Connection from ", addr)
        try:
            headers, body = readRequest(conn)
            print("Raw request: ", headers, body, "\nEnd of raw request")

            if headers.startswith("OPTIONS"):
                # Respond to CORS preflight
                conn.send(
                    b"HTTP/1.1 200 OK\r\n"
                    b"Access-Control-Allow-Origin: *\r\n"
                    b"Access-Control-Allow-Methods: POST, GET, OPTIONS\r\n"
                    b"Access-Control-Allow-Headers: Content-Type\r\n\r\n"
                )
 
            elif "POST" in headers:
                data = json.loads(body)
                
                print("data:", data)
                
                if "/state" in headers:
                    response = handleStatePost(data)
                elif "/power" in headers:
                    response = handlePowerPost(data)
                else:
                    conn.send(b"HTTP/1.1 404 Not Found\r\n\r\n")
                    
                sendHeaders(conn)
                conn.send(response.encode())
            else:
                # Other requests
                conn.send(b"HTTP/1.1 404 Not Found\r\n\r\n")
        except Exception as e:
            print("Error handling connection:", e)
        finally:
            conn.close()  # guaranteed to run last


currentState = SolidColorState('#FF0000', 80)
_thread.start_new_thread(ledWorker, ())

connect()
listenRequests()