import React from "react";
import { hexToHsva } from "@uiw/color-convert";

type PresetColor = {
  name: string;
  hex: string;
};

type PresetColorPickerProps = {
  onChange: (hsva: { h: number; s: number; v: number; a: number }) => void;
};

// 40 common colors
const COLORS: PresetColor[] = [
  { name: "White", hex: "#FFFFFF" },
  { name: "Black", hex: "#000000" },
  { name: "Red", hex: "#FF0000" },
  { name: "Green", hex: "#00FF00" },
  { name: "Blue", hex: "#0000FF" },
  { name: "Yellow", hex: "#FFFF00" },
  { name: "Cyan", hex: "#00FFFF" },
  { name: "Magenta", hex: "#FF00FF" },
  { name: "Gray", hex: "#808080" },
  { name: "Maroon", hex: "#800000" },
  { name: "Olive", hex: "#808000" },
  { name: "Purple", hex: "#800080" },
  { name: "Teal", hex: "#008080" },
  { name: "Navy", hex: "#000080" },
  { name: "Orange", hex: "#FFA500" },
  { name: "Pink", hex: "#FFC0CB" },
  { name: "Brown", hex: "#A52A2A" },
  { name: "Gold", hex: "#FFD700" },
  { name: "Silver", hex: "#C0C0C0" },
  { name: "Lime", hex: "#00FF00" },
  { name: "Indigo", hex: "#4B0082" },
  { name: "Violet", hex: "#EE82EE" },
  { name: "Turquoise", hex: "#40E0D0" },
  { name: "Salmon", hex: "#FA8072" },
  { name: "Coral", hex: "#FF7F50" },
  { name: "Chocolate", hex: "#D2691E" },
  { name: "Crimson", hex: "#DC143C" },
  { name: "DarkGreen", hex: "#006400" },
  { name: "DarkBlue", hex: "#00008B" },
  { name: "DarkRed", hex: "#8B0000" },
  { name: "DarkOrange", hex: "#FF8C00" },
  { name: "DarkCyan", hex: "#008B8B" },
  { name: "DarkMagenta", hex: "#8B008B" },
  { name: "LightGray", hex: "#D3D3D3" },
  { name: "LightBlue", hex: "#ADD8E6" },
  { name: "LightGreen", hex: "#90EE90" },
  { name: "LightPink", hex: "#FFB6C1" },
  { name: "LightYellow", hex: "#FFFFE0" },
  { name: "Beige", hex: "#F5F5DC" },
];

export default function PresetColorPicker({ onChange }: PresetColorPickerProps) {
  const handleSelect = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const hex = e.target.value;
   
    onChange(hexToHsva(hex)); 
  };

  return (
    <div className="preset-color-picker">
      <label>
        Preset Colors:{" "}
        <select onChange={handleSelect}>
          {COLORS.map((c) => (
            <option key={c.hex} value={c.hex}>
              {c.name}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}

