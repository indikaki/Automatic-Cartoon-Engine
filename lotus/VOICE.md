# Sinhala voice direction

Each dialogue line uses the matching actor's speaker name. The two installed Piper models are Ashoka and Dilu. A profile controls pitch, speaking speed and tone. These are synthetic character variations, not separate recorded actors.

Use a top-level voice_cast object to keep a voice consistent across scenes. Individual dialogue lines can override those defaults. For example,

```json
{
  "title": "පොඩි රහසක්",
  "voice_cast": {
    "නිලා": {"style": "bright", "rate": 1.04},
    "අමල්": {"style": "warm", "pitch": 0.97}
  },
  "scenes": [{
    "background": "park", "duration": 6, "lead": 0.5,
    "actors": [
      {"type": "human", "speaker": "නිලා", "x": 470, "y": 600},
      {"type": "human", "speaker": "අමල්", "x": 730, "y": 600, "face": -1}
    ],
    "dialogue": [
      {"speaker": "නිලා", "text": "ඒයි, රහසක් කියන්නද?", "mood": "curious"},
      {"speaker": "අමල්", "text": "කියන්නකෝ!", "mood": "happy"}
    ]
  }]
}
```

- Style options include bright, warm, soft, quick, deep, narrator, rabbit, bear, parrot, lion and deer.
- Optional voice values are ashoka and dilu. Pitch ranges from 0.8 to 1.4 and rate from 0.8 to 1.3.
- Optional moods are normal, curious, gentle, happy, excited and worried.
- For your own audio, put a mono or stereo PCM WAV under lotus/recordings and set "recording": "nila-01.wav" on a dialogue line. Keep the matching Sinhala transcript in text. The engine uses the WAV instead of Piper and keeps its original pitch and timing. Only use recordings you have permission to include in the repository.
- Sinhala mouth shapes are approximate. They use speech energy and an estimate of vowel order. A flying bird or jumping fish must be in view during its dialogue. Scenery and cars do not have facial rigs.
- Use short conversational lines. Custom text stays as written. New character artwork and gestures still require a supported drawing and action.
