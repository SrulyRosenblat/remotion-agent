# Remotion Animations Expert Skill

## Overview

This skill provides comprehensive expertise in creating animations within Remotion. Master interpolation, spring physics, keyframe animations, and advanced motion techniques.

## Core Animation Concepts

### The Frame-Based Model

Remotion animations are **frame-based**, not time-based:
- Every frame is a pure function of the frame number
- No stateful animations - everything is deterministic
- Perfect for video rendering (any frame can be rendered independently)

```tsx
import { useCurrentFrame, useVideoConfig } from 'remotion';

const MyAnimation: React.FC = () => {
  const frame = useCurrentFrame();           // Current frame number (0, 1, 2, ...)
  const { fps, durationInFrames } = useVideoConfig();

  // Progress from 0 to 1
  const progress = frame / durationInFrames;

  // Time in seconds
  const timeInSeconds = frame / fps;

  return <div>Frame: {frame}, Progress: {progress.toFixed(2)}</div>;
};
```

## Interpolation

### Basic Interpolation

The `interpolate()` function maps a value from one range to another:

```tsx
import { interpolate, useCurrentFrame } from 'remotion';

const FadeInAnimation: React.FC = () => {
  const frame = useCurrentFrame();

  // Fade from 0 to 1 over frames 0-30
  const opacity = interpolate(
    frame,           // Input value
    [0, 30],         // Input range
    [0, 1]           // Output range
  );

  return (
    <div style={{ opacity }}>
      Hello World
    </div>
  );
};
```

### Interpolation with Options

```tsx
import { interpolate, Easing } from 'remotion';

const frame = useCurrentFrame();

// With easing
const smoothOpacity = interpolate(
  frame,
  [0, 30],
  [0, 1],
  {
    easing: Easing.bezier(0.25, 0.1, 0.25, 1), // Ease out
  }
);

// Clamped output (won't exceed bounds)
const clampedValue = interpolate(
  frame,
  [0, 30],
  [0, 100],
  {
    extrapolateLeft: 'clamp',   // Don't go below 0
    extrapolateRight: 'clamp',  // Don't go above 100
  }
);

// Extended output (continues beyond bounds)
const extendedValue = interpolate(
  frame,
  [0, 30],
  [0, 100],
  {
    extrapolateLeft: 'extend',
    extrapolateRight: 'extend',
  }
);
```

### Multiple Keyframes

```tsx
// Animate through multiple values
const scale = interpolate(
  frame,
  [0, 15, 30, 45, 60],        // 5 keyframe times
  [1, 1.2, 1, 0.9, 1]         // 5 keyframe values
);

// Animate position along a path
const xPosition = interpolate(
  frame,
  [0, 30, 60, 90],
  [0, 200, 200, 0]
);

const yPosition = interpolate(
  frame,
  [0, 30, 60, 90],
  [0, 0, 150, 150]
);
```

## Easing Functions

### Built-in Easing Functions

```tsx
import { Easing } from 'remotion';

// Linear (no easing)
Easing.linear

// Quadratic
Easing.ease          // Standard ease
Easing.in(Easing.quad)
Easing.out(Easing.quad)
Easing.inOut(Easing.quad)

// Cubic
Easing.in(Easing.cubic)
Easing.out(Easing.cubic)
Easing.inOut(Easing.cubic)

// Exponential
Easing.in(Easing.exp)
Easing.out(Easing.exp)
Easing.inOut(Easing.exp)

// Circular
Easing.in(Easing.circle)
Easing.out(Easing.circle)
Easing.inOut(Easing.circle)

// Elastic
Easing.in(Easing.elastic(1))
Easing.out(Easing.elastic(1))

// Bounce
Easing.in(Easing.bounce)
Easing.out(Easing.bounce)

// Back (overshoots)
Easing.in(Easing.back(1.5))
Easing.out(Easing.back(1.5))
```

### Custom Bezier Curves

```tsx
// CSS-style bezier curves
const customEase = Easing.bezier(0.25, 0.1, 0.25, 1);    // ease
const easeIn = Easing.bezier(0.42, 0, 1, 1);             // ease-in
const easeOut = Easing.bezier(0, 0, 0.58, 1);            // ease-out
const easeInOut = Easing.bezier(0.42, 0, 0.58, 1);       // ease-in-out

// Material Design curves
const standardCurve = Easing.bezier(0.4, 0, 0.2, 1);
const accelerateCurve = Easing.bezier(0.4, 0, 1, 1);
const decelerateCurve = Easing.bezier(0, 0, 0.2, 1);
```

## Spring Animations

### Basic Spring

```tsx
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';

const SpringAnimation: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const scale = spring({
    frame,
    fps,
    config: {
      damping: 10,      // How quickly it settles (higher = faster)
      stiffness: 100,   // How bouncy (higher = bouncier)
      mass: 1,          // Weight (higher = slower)
    },
  });

  return (
    <div
      style={{
        transform: `scale(${scale})`,
      }}
    >
      Bouncy!
    </div>
  );
};
```

### Spring Configuration Presets

```tsx
// Different spring "feels"
const SPRING_CONFIGS = {
  // Gentle, slow spring
  gentle: {
    damping: 15,
    stiffness: 50,
    mass: 1,
  },
  // Bouncy, playful spring
  bouncy: {
    damping: 8,
    stiffness: 200,
    mass: 0.5,
  },
  // Stiff, quick spring
  stiff: {
    damping: 20,
    stiffness: 300,
    mass: 0.8,
  },
  // Slow, heavy spring
  heavy: {
    damping: 25,
    stiffness: 100,
    mass: 2,
  },
  // Snappy UI interaction
  snappy: {
    damping: 15,
    stiffness: 400,
    mass: 1,
  },
};

// Usage
const scale = spring({
  frame,
  fps,
  config: SPRING_CONFIGS.bouncy,
});
```

### Delayed Springs

```tsx
// Start spring at specific frame
const delayedSpring = spring({
  frame: frame - 30,  // Delay by 30 frames (1 second at 30fps)
  fps,
  config: {
    damping: 12,
    stiffness: 100,
  },
});

// Only show after delay
const opacity = frame >= 30 ? 1 : 0;
const scale = frame >= 30 ? delayedSpring : 0;
```

### Spring Duration Estimation

```tsx
import { measureSpring } from 'remotion';

// Get the duration a spring will take to settle
const springDuration = measureSpring({
  fps: 30,
  config: {
    damping: 10,
    stiffness: 100,
    mass: 1,
  },
  threshold: 0.01, // Consider settled when within 1% of target
});

console.log(`Spring takes ${springDuration} frames`);
```

## Transform Animations

### Position Animations

```tsx
const AnimatedBox: React.FC = () => {
  const frame = useCurrentFrame();

  // Move from left to right
  const translateX = interpolate(frame, [0, 60], [-200, 200]);

  // Move in arc
  const arcX = interpolate(frame, [0, 60], [0, 300]);
  const arcY = Math.sin((frame / 60) * Math.PI) * -150; // Parabolic arc

  return (
    <div
      style={{
        transform: `translate(${arcX}px, ${arcY}px)`,
      }}
    >
      Moving!
    </div>
  );
};
```

### Rotation Animations

```tsx
const RotatingElement: React.FC = () => {
  const frame = useCurrentFrame();

  // Continuous rotation
  const continuousRotation = (frame / 30) * 360; // One full rotation per second

  // Interpolated rotation
  const interpolatedRotation = interpolate(
    frame,
    [0, 60],
    [0, 360],
    {
      easing: Easing.inOut(Easing.cubic),
    }
  );

  // Spring rotation
  const springRotation = spring({
    frame,
    fps: 30,
    config: { damping: 8, stiffness: 50 },
  }) * 360;

  return (
    <div
      style={{
        transform: `rotate(${springRotation}deg)`,
        transformOrigin: 'center center',
      }}
    >
      Spinning!
    </div>
  );
};
```

### Scale Animations

```tsx
const ScaleAnimation: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Pop-in effect
  const popIn = spring({
    frame,
    fps,
    config: {
      damping: 8,
      stiffness: 200,
    },
  });

  // Pulse effect
  const pulse = 1 + Math.sin((frame / 30) * Math.PI * 2) * 0.1;

  // Scale with overshoot
  const overshootScale = interpolate(
    frame,
    [0, 15, 30],
    [0, 1.2, 1],
    {
      easing: Easing.out(Easing.cubic),
      extrapolateRight: 'clamp',
    }
  );

  return (
    <div style={{ transform: `scale(${popIn})` }}>
      Scaling!
    </div>
  );
};
```

### Combined Transforms

```tsx
const ComplexAnimation: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 100 },
  });

  const translateY = interpolate(progress, [0, 1], [100, 0]);
  const scale = interpolate(progress, [0, 1], [0.5, 1]);
  const rotation = interpolate(progress, [0, 1], [-45, 0]);
  const opacity = interpolate(progress, [0, 0.5, 1], [0, 0.5, 1]);

  return (
    <div
      style={{
        transform: `
          translateY(${translateY}px)
          scale(${scale})
          rotate(${rotation}deg)
        `,
        opacity,
      }}
    >
      Complex!
    </div>
  );
};
```

## Color Animations

### Interpolating Colors

```tsx
import { interpolateColors, useCurrentFrame } from 'remotion';

const ColorAnimation: React.FC = () => {
  const frame = useCurrentFrame();

  // Transition between two colors
  const backgroundColor = interpolateColors(
    frame,
    [0, 60],
    ['#ff0000', '#0000ff']
  );

  // Multiple color stops
  const gradientColor = interpolateColors(
    frame,
    [0, 30, 60, 90],
    ['#ff0000', '#00ff00', '#0000ff', '#ff0000']
  );

  return (
    <div style={{ backgroundColor, padding: 40 }}>
      Color changing!
    </div>
  );
};
```

## Path Animations

### SVG Path Animation

```tsx
import { interpolate, useCurrentFrame } from 'remotion';

const PathAnimation: React.FC = () => {
  const frame = useCurrentFrame();

  // Animate stroke drawing
  const strokeProgress = interpolate(frame, [0, 60], [0, 1], {
    extrapolateRight: 'clamp',
  });

  const pathLength = 1000; // Get this from path.getTotalLength()

  return (
    <svg width={400} height={400}>
      <path
        d="M 50 200 Q 200 50 350 200 Q 200 350 50 200"
        fill="none"
        stroke="blue"
        strokeWidth={4}
        strokeDasharray={pathLength}
        strokeDashoffset={pathLength * (1 - strokeProgress)}
      />
    </svg>
  );
};
```

### Morphing Shapes

```tsx
import { evolvePath } from '@remotion/paths';

const MorphingShape: React.FC = () => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [0, 60], [0, 1]);

  const circlePath = "M 50 0 A 50 50 0 1 1 50 100 A 50 50 0 1 1 50 0";
  const squarePath = "M 0 0 L 100 0 L 100 100 L 0 100 Z";

  const morphedPath = evolvePath(progress, circlePath, squarePath);

  return (
    <svg width={200} height={200}>
      <path d={morphedPath} fill="blue" />
    </svg>
  );
};
```

## Staggered Animations

### Staggering Multiple Elements

```tsx
const StaggeredList: React.FC<{ items: string[] }> = ({ items }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const STAGGER_DELAY = 5; // 5 frames between each item

  return (
    <div>
      {items.map((item, index) => {
        const delay = index * STAGGER_DELAY;

        const progress = spring({
          frame: frame - delay,
          fps,
          config: { damping: 12, stiffness: 100 },
        });

        const translateX = interpolate(progress, [0, 1], [-50, 0]);
        const opacity = interpolate(progress, [0, 1], [0, 1]);

        return (
          <div
            key={index}
            style={{
              transform: `translateX(${translateX}px)`,
              opacity,
            }}
          >
            {item}
          </div>
        );
      })}
    </div>
  );
};
```

### Grid Stagger Animation

```tsx
const StaggeredGrid: React.FC<{ columns: number; rows: number }> = ({
  columns,
  rows,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const items = [];

  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < columns; col++) {
      // Diagonal stagger: items on same diagonal appear together
      const diagonalIndex = row + col;
      const delay = diagonalIndex * 3;

      const scale = spring({
        frame: frame - delay,
        fps,
        config: { damping: 10, stiffness: 200 },
      });

      items.push(
        <div
          key={`${row}-${col}`}
          style={{
            width: 50,
            height: 50,
            backgroundColor: `hsl(${diagonalIndex * 30}, 70%, 50%)`,
            transform: `scale(${scale})`,
            gridRow: row + 1,
            gridColumn: col + 1,
          }}
        />
      );
    }
  }

  return (
    <div style={{ display: 'grid', gridTemplateColumns: `repeat(${columns}, 50px)`, gap: 10 }}>
      {items}
    </div>
  );
};
```

## Animation Utilities

### Reusable Animation Hook

```tsx
import { useCurrentFrame, useVideoConfig, spring, interpolate } from 'remotion';

interface AnimationConfig {
  delay?: number;
  duration?: number;
  springConfig?: {
    damping: number;
    stiffness: number;
    mass?: number;
  };
}

export const useAnimation = (config: AnimationConfig = {}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const {
    delay = 0,
    duration = 30,
    springConfig,
  } = config;

  const adjustedFrame = Math.max(0, frame - delay);

  // Spring-based progress
  const springProgress = springConfig
    ? spring({
        frame: adjustedFrame,
        fps,
        config: springConfig,
      })
    : null;

  // Linear progress
  const linearProgress = interpolate(
    adjustedFrame,
    [0, duration],
    [0, 1],
    { extrapolateRight: 'clamp' }
  );

  return {
    frame: adjustedFrame,
    progress: springProgress ?? linearProgress,
    isStarted: frame >= delay,
    isComplete: adjustedFrame >= duration,
  };
};

// Usage
const MyComponent: React.FC = () => {
  const { progress, isStarted } = useAnimation({
    delay: 15,
    springConfig: { damping: 10, stiffness: 100 },
  });

  if (!isStarted) return null;

  return (
    <div style={{ opacity: progress, transform: `scale(${progress})` }}>
      Animated!
    </div>
  );
};
```

### Animation Sequence Builder

```tsx
interface KeyframeAnimation {
  property: string;
  keyframes: Array<{
    frame: number;
    value: number | string;
    easing?: (t: number) => number;
  }>;
}

const useKeyframeAnimation = (animations: KeyframeAnimation[]) => {
  const frame = useCurrentFrame();

  const styles: Record<string, number | string> = {};

  for (const animation of animations) {
    const { property, keyframes } = animation;

    // Find surrounding keyframes
    let prevKeyframe = keyframes[0];
    let nextKeyframe = keyframes[keyframes.length - 1];

    for (let i = 0; i < keyframes.length - 1; i++) {
      if (frame >= keyframes[i].frame && frame <= keyframes[i + 1].frame) {
        prevKeyframe = keyframes[i];
        nextKeyframe = keyframes[i + 1];
        break;
      }
    }

    const progress = interpolate(
      frame,
      [prevKeyframe.frame, nextKeyframe.frame],
      [0, 1],
      {
        easing: nextKeyframe.easing || Easing.linear,
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      }
    );

    if (typeof prevKeyframe.value === 'number' && typeof nextKeyframe.value === 'number') {
      styles[property] = interpolate(progress, [0, 1], [prevKeyframe.value, nextKeyframe.value]);
    }
  }

  return styles;
};
```

## Performance Tips

### Optimize Heavy Animations

```tsx
// Bad: Recalculating on every frame
const HeavyAnimation: React.FC = () => {
  const frame = useCurrentFrame();

  // This runs every frame!
  const expensiveValue = someExpensiveCalculation(frame);

  return <div>{expensiveValue}</div>;
};

// Good: Memoize expensive calculations
const OptimizedAnimation: React.FC = () => {
  const frame = useCurrentFrame();

  // Only recalculates when frame changes significantly
  const keyFrame = Math.floor(frame / 10) * 10;

  const expensiveValue = useMemo(
    () => someExpensiveCalculation(keyFrame),
    [keyFrame]
  );

  return <div>{expensiveValue}</div>;
};
```

### Use CSS Transforms Over Layout Properties

```tsx
// Good: GPU-accelerated
<div style={{ transform: `translateX(${x}px)` }} />

// Bad: Triggers layout
<div style={{ left: `${x}px` }} />

// Good: GPU-accelerated
<div style={{ opacity }} />

// Okay but slower: Layout-triggering
<div style={{ width: `${width}px` }} />
```

## Summary

Key animation techniques in Remotion:
1. Use `interpolate()` for smooth value transitions
2. Use `spring()` for natural, physics-based motion
3. Apply appropriate easing for different animation feels
4. Stagger animations for visual interest
5. Combine transforms for complex effects
6. Use `interpolateColors()` for color transitions
7. Create reusable animation hooks for consistency
8. Optimize performance with memoization and GPU-accelerated properties
