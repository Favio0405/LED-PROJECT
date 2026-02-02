import * as React from 'react';
import { styled } from '@mui/material/styles';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Slider from '@mui/material/Slider';
import MuiInput from '@mui/material/Input';

const Input = styled(MuiInput)`
  width: 42px;
`;

interface InputSliderProps {
  value: number;
  onChange: (newValue: number) => void;
}

export default function InputSlider({ value, onChange }: InputSliderProps) {
  const handleSliderChange = (
    _event: Event | React.SyntheticEvent,
    newValue: number | number[]
  ) => {
    if (typeof newValue === "number") onChange(newValue);
  };

  const handleInputChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const newVal = event.target.value === "" ? 0 : Number(event.target.value);
    onChange(newVal);
  };

  const handleBlur = () => {
    if (value < 0) onChange(0);
    else if (value > 100) onChange(100);
  };

  return (
    <Box sx={{ width: 250 }}>
      <Typography id="input-slider" gutterBottom>
        Brightness
      </Typography>

      {/* flex container replacing Grid */}
      <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
        <Box sx={{ flex: 1 }}>
          <Slider
            value={typeof value === "number" ? value : 0}
            onChange={handleSliderChange}
            aria-labelledby="input-slider"
          />
        </Box>

        <Box>
          <Input
            value={value}
            size="small"
            onChange={handleInputChange}
            onBlur={handleBlur}
            inputProps={{
              step: 10,
              min: 0,
              max: 100,
              type: "number",
              "aria-labelledby": "input-slider",
            }}
          />
        </Box>
      </Box>
    </Box>
  );
}