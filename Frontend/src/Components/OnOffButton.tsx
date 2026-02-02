import * as React from 'react';
import Button from '@mui/material/Button';

interface OnOffButtonProps {
  endpoint: string;                   // full URL, e.g. "http://10.0.0.28:80/power"
  isOn: boolean;                      // current state (controlled from parent)
  onToggle?: (next: boolean) => void; // optional callback to tell parent the new state
}

export default function OnOffButton({ endpoint, isOn, onToggle }: OnOffButtonProps) {
  const [loading, setLoading] = React.useState(false);

  const handleClick = async () => {
    setLoading(true);
    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ power: !isOn }),
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      onToggle?.(!isOn);
    } catch (err) {
      console.error('Failed to toggle power on Pico:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Button
      variant={isOn ? 'contained' : 'outlined'}
      color={isOn ? 'success' : 'error'}
      onClick={handleClick}
      disabled={loading}
    >
      {loading ? 'Sending...' : isOn ? 'Turn Off' : 'Turn On'}
    </Button>
  );
}