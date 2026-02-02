import React from "react";

const MODES: string[] = [
    "Solid Color",
    "Random",
    "Random Solid",
    "Bounce",
    "Flash",
    "Fade",
    "Chase",
    "Random Chase",
    "Trailing Chase",
    "Trailing Chase Random",
    "Theater Chase",
    "Theater Chase Random",
    "Wave"
]

type ModePickerProps = {
     onChange: (mode: string) => void
};

export default function ModePicker({ onChange }: ModePickerProps) {
  const handleSelect = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const mode = e.target.value;
   
    onChange(mode); 
  };

  return (
    <div className="mode-picker">
      <label>
        Modes:{" "}
        <select onChange={handleSelect}>
          {MODES.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}