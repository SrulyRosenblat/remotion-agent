# Remotion Audio Expert Skill

## Overview

This skill provides comprehensive expertise in handling audio within Remotion videos. Learn to integrate music, sound effects, voiceovers, and create audio-reactive visualizations.

## Basic Audio Integration

### Adding Audio to Compositions

```tsx
import { Audio, AbsoluteFill } from 'remotion';

const VideoWithAudio: React.FC = () => {
  return (
    <AbsoluteFill>
      {/* Background music */}
      <Audio src="/audio/background-music.mp3" />

      {/* Video content */}
      <div>My Video Content</div>
    </AbsoluteFill>
  );
};
```

### Audio Props

```tsx
import { Audio } from 'remotion';

// Full audio configuration
<Audio
  src="/audio/music.mp3"           // Audio source (required)
  volume={0.8}                      // Volume level (0 to 1)
  startFrom={30}                    // Start from frame 30 of audio
  endAt={300}                       // End at frame 300 of audio
  muted={false}                     // Mute audio
  loop={false}                      // Loop audio
  playbackRate={1}                  // Playback speed
  name="Background Music"           // Name for Remotion Studio
/>
```

### Static Audio Files

```tsx
import { staticFile, Audio } from 'remotion';

const VideoWithStaticAudio: React.FC = () => {
  return (
    <>
      {/* Load from public folder */}
      <Audio src={staticFile('audio/voiceover.mp3')} />

      {/* Or use absolute URL */}
      <Audio src="https://example.com/audio.mp3" />
    </>
  );
};
```

## Audio Timing with Sequences

### Timed Audio Clips

```tsx
import { Audio, Sequence, AbsoluteFill } from 'remotion';

const VideoWithTimedAudio: React.FC = () => {
  return (
    <AbsoluteFill>
      {/* Background music for entire video */}
      <Audio src={staticFile('music.mp3')} volume={0.3} />

      {/* Sound effect at specific time */}
      <Sequence from={30} durationInFrames={60}>
        <Audio src={staticFile('whoosh.mp3')} volume={0.8} />
      </Sequence>

      {/* Voiceover starting at 2 seconds */}
      <Sequence from={60}>
        <Audio src={staticFile('voiceover.mp3')} volume={1} />
      </Sequence>

      {/* Visual content */}
      <VideoContent />
    </AbsoluteFill>
  );
};
```

### Multiple Audio Tracks

```tsx
const MultiTrackAudio: React.FC = () => {
  return (
    <AbsoluteFill>
      {/* Track 1: Background music (quieter) */}
      <Audio
        src={staticFile('background.mp3')}
        volume={0.2}
      />

      {/* Track 2: Voiceover (louder) */}
      <Sequence from={30}>
        <Audio
          src={staticFile('voiceover.mp3')}
          volume={0.9}
        />
      </Sequence>

      {/* Track 3: Sound effects */}
      <Sequence from={60} durationInFrames={30}>
        <Audio src={staticFile('effect1.mp3')} volume={0.5} />
      </Sequence>
      <Sequence from={120} durationInFrames={30}>
        <Audio src={staticFile('effect2.mp3')} volume={0.5} />
      </Sequence>
    </AbsoluteFill>
  );
};
```

## Dynamic Volume Control

### Volume Interpolation

```tsx
import { Audio, interpolate, useCurrentFrame, Sequence } from 'remotion';

const FadeAudio: React.FC = () => {
  const frame = useCurrentFrame();

  // Fade in over first second
  const fadeIn = interpolate(frame, [0, 30], [0, 1], {
    extrapolateRight: 'clamp',
  });

  // Fade out over last second (assuming 300 frames total)
  const fadeOut = interpolate(frame, [270, 300], [1, 0], {
    extrapolateLeft: 'clamp',
  });

  // Combine fades
  const volume = Math.min(fadeIn, fadeOut);

  return (
    <Audio
      src={staticFile('music.mp3')}
      volume={volume}
    />
  );
};
```

### Ducking (Lower music during voiceover)

```tsx
const DuckingAudio: React.FC = () => {
  const frame = useCurrentFrame();

  // Voiceover is from frame 60 to 180
  const voiceoverStart = 60;
  const voiceoverEnd = 180;

  // Duck music during voiceover
  const musicVolume = interpolate(
    frame,
    [
      voiceoverStart - 15,    // Start ducking 0.5s before
      voiceoverStart,         // Fully ducked when voiceover starts
      voiceoverEnd,           // Stay ducked until voiceover ends
      voiceoverEnd + 15,      // Fade back up 0.5s after
    ],
    [0.8, 0.2, 0.2, 0.8],
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    }
  );

  return (
    <>
      <Audio src={staticFile('music.mp3')} volume={musicVolume} />

      <Sequence from={voiceoverStart} durationInFrames={voiceoverEnd - voiceoverStart}>
        <Audio src={staticFile('voiceover.mp3')} volume={1} />
      </Sequence>
    </>
  );
};
```

## Audio Visualization

### Using useAudioData Hook

```tsx
import {
  Audio,
  useAudioData,
  visualizeAudio,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

const AudioWaveform: React.FC<{ audioSrc: string }> = ({ audioSrc }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Load audio data
  const audioData = useAudioData(audioSrc);

  if (!audioData) {
    return null; // Loading
  }

  // Get visualization data for current frame
  const visualization = visualizeAudio({
    fps,
    frame,
    audioData,
    numberOfSamples: 64, // Number of frequency bars
  });

  return (
    <div style={{ display: 'flex', alignItems: 'flex-end', height: 200 }}>
      {visualization.map((amplitude, index) => (
        <div
          key={index}
          style={{
            width: 10,
            height: amplitude * 200,
            backgroundColor: `hsl(${index * 5}, 70%, 50%)`,
            margin: 2,
          }}
        />
      ))}
    </div>
  );
};
```

### Audio-Reactive Circle

```tsx
const AudioReactiveCircle: React.FC<{ audioSrc: string }> = ({ audioSrc }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const audioData = useAudioData(audioSrc);

  if (!audioData) return null;

  const visualization = visualizeAudio({
    fps,
    frame,
    audioData,
    numberOfSamples: 16,
  });

  // Get average amplitude for overall scale
  const averageAmplitude = visualization.reduce((a, b) => a + b, 0) / visualization.length;

  // Get bass frequencies for "punch" effect
  const bassAmplitude = visualization.slice(0, 4).reduce((a, b) => a + b, 0) / 4;

  const scale = 1 + bassAmplitude * 0.5;

  return (
    <div
      style={{
        width: 200,
        height: 200,
        borderRadius: '50%',
        backgroundColor: `hsl(${averageAmplitude * 360}, 70%, 50%)`,
        transform: `scale(${scale})`,
      }}
    />
  );
};
```

### Circular Audio Visualizer

```tsx
const CircularVisualizer: React.FC<{ audioSrc: string }> = ({ audioSrc }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();

  const audioData = useAudioData(audioSrc);

  if (!audioData) return null;

  const visualization = visualizeAudio({
    fps,
    frame,
    audioData,
    numberOfSamples: 64,
  });

  const centerX = width / 2;
  const centerY = height / 2;
  const innerRadius = 100;
  const maxBarHeight = 150;

  return (
    <svg width={width} height={height}>
      {visualization.map((amplitude, index) => {
        const angle = (index / visualization.length) * Math.PI * 2 - Math.PI / 2;
        const barHeight = amplitude * maxBarHeight;

        const x1 = centerX + Math.cos(angle) * innerRadius;
        const y1 = centerY + Math.sin(angle) * innerRadius;
        const x2 = centerX + Math.cos(angle) * (innerRadius + barHeight);
        const y2 = centerY + Math.sin(angle) * (innerRadius + barHeight);

        return (
          <line
            key={index}
            x1={x1}
            y1={y1}
            x2={x2}
            y2={y2}
            stroke={`hsl(${(index / visualization.length) * 360}, 70%, 50%)`}
            strokeWidth={4}
            strokeLinecap="round"
          />
        );
      })}
    </svg>
  );
};
```

## Async Audio Loading

### Using delayRender for Audio

```tsx
import { delayRender, continueRender, Audio, useEffect, useState } from 'remotion';

const AsyncAudioComponent: React.FC<{ audioUrl: string }> = ({ audioUrl }) => {
  const [audioLoaded, setAudioLoaded] = useState(false);
  const [handle] = useState(() => delayRender('Loading audio'));

  useEffect(() => {
    // Preload audio
    const audio = new window.Audio();
    audio.src = audioUrl;

    audio.oncanplaythrough = () => {
      setAudioLoaded(true);
      continueRender(handle);
    };

    audio.onerror = () => {
      console.error('Audio failed to load');
      continueRender(handle);
    };

    return () => {
      audio.src = '';
    };
  }, [audioUrl, handle]);

  if (!audioLoaded) {
    return null;
  }

  return <Audio src={audioUrl} />;
};
```

## Audio Processing

### Pre-processing Audio Files

Before using audio in Remotion, consider:

```bash
# Convert to consistent format
ffmpeg -i input.wav -acodec libmp3lame -b:a 192k output.mp3

# Normalize audio levels
ffmpeg -i input.mp3 -af "loudnorm=I=-16:TP=-1.5:LRA=11" output_normalized.mp3

# Trim silence from start/end
ffmpeg -i input.mp3 -af "silenceremove=start_periods=1:start_silence=0.1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_silence=0.1:start_threshold=-50dB,areverse" output_trimmed.mp3

# Adjust tempo without changing pitch
ffmpeg -i input.mp3 -af "atempo=1.25" output_faster.mp3
```

### Audio Trimming in Code

```tsx
const TrimmedAudio: React.FC = () => {
  const { fps } = useVideoConfig();

  // Audio file is 60 seconds, but we only want 10-40 seconds
  const audioStartTime = 10; // Start at 10 seconds
  const audioDuration = 30;  // Use 30 seconds

  return (
    <Audio
      src={staticFile('long-audio.mp3')}
      startFrom={audioStartTime * fps}  // Convert seconds to frames
      endAt={(audioStartTime + audioDuration) * fps}
    />
  );
};
```

## Working with TTS (Text-to-Speech)

### Using @remotion/google-tts

```tsx
import { GoogleTTS } from '@remotion/google-tts';

const TextToSpeechVideo: React.FC<{ text: string }> = ({ text }) => {
  return (
    <AbsoluteFill>
      <GoogleTTS
        text={text}
        voiceName="en-US-Wavenet-D"
        languageCode="en-US"
        speakingRate={1.0}
        pitch={0}
      />

      {/* Display the text being spoken */}
      <div style={{ fontSize: 48, textAlign: 'center' }}>
        {text}
      </div>
    </AbsoluteFill>
  );
};
```

### Dynamic TTS with Multiple Segments

```tsx
interface TTSSegment {
  text: string;
  startFrame: number;
  durationFrames: number;
}

const MultiSegmentTTS: React.FC<{ segments: TTSSegment[] }> = ({ segments }) => {
  return (
    <AbsoluteFill>
      {segments.map((segment, index) => (
        <Sequence
          key={index}
          from={segment.startFrame}
          durationInFrames={segment.durationFrames}
        >
          <GoogleTTS
            text={segment.text}
            voiceName="en-US-Wavenet-D"
          />
          <TextDisplay text={segment.text} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
```

## Audio-Synced Animations

### Syncing to Audio Cues

```tsx
interface AudioCue {
  frameNumber: number;
  type: 'beat' | 'drop' | 'verse' | 'chorus';
}

const AudioSyncedAnimation: React.FC<{ cues: AudioCue[] }> = ({ cues }) => {
  const frame = useCurrentFrame();

  // Find current section
  const currentCue = cues.reduce((prev, cue) => {
    if (cue.frameNumber <= frame) return cue;
    return prev;
  }, cues[0]);

  // Different animations for different sections
  const getBackgroundColor = () => {
    switch (currentCue.type) {
      case 'verse': return '#1a1a2e';
      case 'chorus': return '#16213e';
      case 'drop': return '#0f3460';
      default: return '#000000';
    }
  };

  // Beat pulse effect
  const nearestBeat = cues
    .filter(c => c.type === 'beat')
    .reduce((prev, cue) => {
      if (Math.abs(cue.frameNumber - frame) < Math.abs(prev.frameNumber - frame)) {
        return cue;
      }
      return prev;
    }, cues[0]);

  const distanceFromBeat = Math.abs(frame - nearestBeat.frameNumber);
  const beatPulse = Math.max(0, 1 - distanceFromBeat / 10);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: getBackgroundColor(),
        transform: `scale(${1 + beatPulse * 0.02})`,
      }}
    >
      <div
        style={{
          width: 100,
          height: 100,
          borderRadius: '50%',
          backgroundColor: 'white',
          transform: `scale(${1 + beatPulse * 0.3})`,
          opacity: 0.3 + beatPulse * 0.7,
        }}
      />
    </AbsoluteFill>
  );
};
```

### Beat Detection and Animation

```tsx
const BeatSyncedVisual: React.FC<{ audioSrc: string; bpm: number }> = ({
  audioSrc,
  bpm,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Calculate frames per beat
  const framesPerBeat = (fps * 60) / bpm;

  // Get beat progress (0 to 1, resets each beat)
  const beatProgress = (frame % framesPerBeat) / framesPerBeat;

  // Create pulse that peaks at beat start
  const pulse = Math.exp(-beatProgress * 5);

  // Calculate which beat we're on
  const beatNumber = Math.floor(frame / framesPerBeat);

  return (
    <>
      <Audio src={audioSrc} />

      <AbsoluteFill
        style={{
          backgroundColor: `rgba(255, 255, 255, ${pulse * 0.2})`,
        }}
      >
        <div
          style={{
            width: 200 + pulse * 50,
            height: 200 + pulse * 50,
            borderRadius: '50%',
            backgroundColor: `hsl(${beatNumber * 30}, 70%, 50%)`,
            boxShadow: `0 0 ${pulse * 50}px ${pulse * 25}px rgba(255,255,255,0.5)`,
          }}
        />
      </AbsoluteFill>
    </>
  );
};
```

## Best Practices

### 1. Audio File Formats

```
Recommended formats:
- MP3: Good compression, wide support
- AAC: Better quality at same bitrate
- WAV: Uncompressed, best for editing

Avoid:
- OGG: Limited browser support
- FLAC: Large files, unnecessary for video
```

### 2. Volume Levels

```tsx
// Standard volume levels
const VOLUME_LEVELS = {
  music_background: 0.2,        // Quiet background
  music_primary: 0.5,           // Main music
  voiceover: 0.9,               // Voice should be prominent
  sound_effect: 0.6,            // Noticeable but not jarring
  ambient: 0.15,                // Barely audible atmosphere
};
```

### 3. Handle Missing Audio Gracefully

```tsx
const SafeAudio: React.FC<{ src: string }> = ({ src }) => {
  const [error, setError] = useState(false);

  if (error) {
    console.warn(`Audio failed to load: ${src}`);
    return null;
  }

  return (
    <Audio
      src={src}
      onError={() => setError(true)}
    />
  );
};
```

### 4. Preload Audio for Smooth Playback

```tsx
const PreloadedAudio: React.FC<{ audioFiles: string[] }> = ({ audioFiles }) => {
  const [loaded, setLoaded] = useState(false);
  const [handle] = useState(() => delayRender('Preloading audio'));

  useEffect(() => {
    Promise.all(
      audioFiles.map(src => {
        return new Promise<void>((resolve) => {
          const audio = new window.Audio();
          audio.src = src;
          audio.oncanplaythrough = () => resolve();
          audio.onerror = () => resolve(); // Continue even on error
        });
      })
    ).then(() => {
      setLoaded(true);
      continueRender(handle);
    });
  }, [audioFiles, handle]);

  if (!loaded) return null;

  return (
    <>
      {audioFiles.map((src, index) => (
        <Audio key={index} src={src} />
      ))}
    </>
  );
};
```

## Common Issues and Solutions

### Issue: Audio not playing in preview
```tsx
// Solution: Ensure audio is properly imported
import { staticFile } from 'remotion';

// Use staticFile for public folder assets
<Audio src={staticFile('audio/music.mp3')} />

// Or use absolute paths
<Audio src="/audio/music.mp3" />
```

### Issue: Audio out of sync
```tsx
// Solution: Use precise frame-based timing
const AUDIO_OFFSET = 2; // If audio is 2 frames early

<Audio
  src={staticFile('music.mp3')}
  startFrom={AUDIO_OFFSET}
/>
```

### Issue: Audio visualization choppy
```tsx
// Solution: Use appropriate sample size
const visualization = visualizeAudio({
  fps,
  frame,
  audioData,
  numberOfSamples: 32,    // Lower = smoother but less detail
  smoothing: true,        // Enable smoothing
});
```

## Summary

Key audio techniques in Remotion:
1. Use `<Audio>` component for basic audio playback
2. Control timing with `<Sequence>` wrappers
3. Animate volume with `interpolate()` for fades and ducking
4. Use `useAudioData()` and `visualizeAudio()` for visualizations
5. Sync animations to beats using BPM calculations
6. Preprocess audio files for consistent quality
7. Handle async audio loading with `delayRender()`/`continueRender()`
