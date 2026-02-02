import React, { useState, useRef, useEffect} from 'react';
import Wheel from '@uiw/react-color-wheel';
import { hsvaToHex } from '@uiw/color-convert';
import InputSlider from './Components/InputSlider';
import OnOffButton from './Components/OnOffButton';
import PresetColorPicker from './Components/PresetColorPicker';
import ModePicker from './Components/ModePicker';


function App() {
  const [mode, setMode] = useState("Solid Color")
  const [hsva, setHsva] = useState({ h: 214, s: 43, v: 90, a: 1 });
  const [displayedColor, setDisplayedColor] = useState({ h: 214, s: 43, v: 90, a: 1 });
  const [brightness, setBrightness] = useState(100);
  const [isOn, setIsOn] = React.useState(false);

  const colorTimeoutRef = useRef<number | null>(null);
  const brightnessTimeoutRef = useRef<number | null>(null);
  
  const sendState = async (mode: string, colorHex: string, brightnessValue: number) => {
    try {
      const response = await fetch("http://10.0.0.28:80/state", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mode: mode, color: colorHex, brightness: brightnessValue}),
      });
      
      const data = await response.json();
      console.log("Pico W response:", data);
    } 
    catch (err) {
      console.error("Error sending color:", err);
    }
  };

  const handleModeChange = (newMode: string) => {
      setMode(newMode)
      console.log("New mode:", newMode)
      sendState(newMode, hsvaToHex(hsva), brightness)
  }

  const handleColorChange = (newHsva: typeof hsva) => {
     setHsva(newHsva);

    // Clear previous timeout
    if (colorTimeoutRef.current !== null) {
      clearTimeout(colorTimeoutRef.current);
    }

    // Set new timeout (debounce)
    colorTimeoutRef.current = window.setTimeout(() => {
      setDisplayedColor(newHsva);
      if(isOn) sendState(mode, hsvaToHex(newHsva), brightness);
    }, 150);
  };

  const handleBrightnessChange = (newValue: number) => {
    setBrightness(newValue);

    // Clear old timeout
    if (brightnessTimeoutRef.current !== null)
      clearTimeout(brightnessTimeoutRef.current);

    // Debounce sending brightness
    brightnessTimeoutRef.current = window.setTimeout(() => {
      if(isOn) sendState(mode, hsvaToHex(hsva), newValue);
    }, 200);
  };

  useEffect(() => {
    return () => {
      if (colorTimeoutRef.current !== null) clearTimeout(colorTimeoutRef.current);
      if (brightnessTimeoutRef.current !== null) clearTimeout(brightnessTimeoutRef.current);
    };
  }, []);

   const handleToggle = (nextIsOn: boolean) => {
    setIsOn(nextIsOn);

    if (nextIsOn) {
      sendState(mode, hsvaToHex(hsva), brightness);
    }
  };

  return (
    <div className="flex flex-col items-center">
      <ModePicker
        onChange={handleModeChange}
      />
      <Wheel
        color={hsva}
        onChange={(color) => handleColorChange(color.hsva)}
      />
      <p>Selected color: {hsvaToHex(displayedColor)}</p>
      <PresetColorPicker
        onChange={handleColorChange}
      />
      <InputSlider
        value={brightness}
        onChange={handleBrightnessChange}
      />
      <OnOffButton 
        endpoint={'http://10.0.0.28:80/power'} 
        isOn={isOn}
        onToggle={handleToggle}
      />
    </div>
  );
}
export default App;