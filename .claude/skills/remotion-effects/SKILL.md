# Remotion Visual Effects Expert Skill

## Overview

This skill provides comprehensive expertise in creating visual effects within Remotion. Master transitions, filters, particles, text effects, and advanced compositing techniques.

## Transition Effects

### Fade Transitions

```tsx
import { interpolate, useCurrentFrame, AbsoluteFill, Sequence } from 'remotion';

interface FadeTransitionProps {
  children: React.ReactNode;
  durationFrames: number;
  type: 'in' | 'out' | 'inOut';
}

const FadeTransition: React.FC<FadeTransitionProps> = ({
  children,
  durationFrames,
  type,
}) => {
  const frame = useCurrentFrame();

  let opacity = 1;

  if (type === 'in' || type === 'inOut') {
    const fadeInOpacity = interpolate(frame, [0, 30], [0, 1], {
      extrapolateRight: 'clamp',
    });
    opacity = Math.min(opacity, fadeInOpacity);
  }

  if (type === 'out' || type === 'inOut') {
    const fadeOutOpacity = interpolate(
      frame,
      [durationFrames - 30, durationFrames],
      [1, 0],
      { extrapolateLeft: 'clamp' }
    );
    opacity = Math.min(opacity, fadeOutOpacity);
  }

  return (
    <AbsoluteFill style={{ opacity }}>
      {children}
    </AbsoluteFill>
  );
};
```

### Slide Transitions

```tsx
interface SlideTransitionProps {
  children: React.ReactNode;
  direction: 'left' | 'right' | 'up' | 'down';
  durationFrames: number;
}

const SlideTransition: React.FC<SlideTransitionProps> = ({
  children,
  direction,
  durationFrames,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const getInitialPosition = () => {
    switch (direction) {
      case 'left': return { x: width, y: 0 };
      case 'right': return { x: -width, y: 0 };
      case 'up': return { x: 0, y: height };
      case 'down': return { x: 0, y: -height };
    }
  };

  const initial = getInitialPosition();

  const progress = interpolate(frame, [0, 30], [0, 1], {
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  const translateX = interpolate(progress, [0, 1], [initial.x, 0]);
  const translateY = interpolate(progress, [0, 1], [initial.y, 0]);

  return (
    <AbsoluteFill
      style={{
        transform: `translate(${translateX}px, ${translateY}px)`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
```

### Wipe Transitions

```tsx
const WipeTransition: React.FC<{
  direction: 'horizontal' | 'vertical' | 'diagonal';
  progress: number;
}> = ({ direction, progress }) => {
  const { width, height } = useVideoConfig();

  const getClipPath = () => {
    const p = progress * 100;

    switch (direction) {
      case 'horizontal':
        return `polygon(0 0, ${p}% 0, ${p}% 100%, 0 100%)`;
      case 'vertical':
        return `polygon(0 0, 100% 0, 100% ${p}%, 0 ${p}%)`;
      case 'diagonal':
        return `polygon(0 0, ${p * 2}% 0, 0 ${p * 2}%)`;
    }
  };

  return (
    <AbsoluteFill
      style={{
        clipPath: getClipPath(),
      }}
    >
      {/* Content revealed by wipe */}
    </AbsoluteFill>
  );
};
```

### Cross Dissolve Between Scenes

```tsx
const CrossDissolve: React.FC<{
  sceneA: React.ReactNode;
  sceneB: React.ReactNode;
  transitionFrames: number;
}> = ({ sceneA, sceneB, transitionFrames }) => {
  const frame = useCurrentFrame();

  const progress = interpolate(frame, [0, transitionFrames], [0, 1], {
    extrapolateRight: 'clamp',
    extrapolateLeft: 'clamp',
  });

  return (
    <AbsoluteFill>
      {/* Scene A fades out */}
      <AbsoluteFill style={{ opacity: 1 - progress }}>
        {sceneA}
      </AbsoluteFill>

      {/* Scene B fades in */}
      <AbsoluteFill style={{ opacity: progress }}>
        {sceneB}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
```

### Zoom Transitions

```tsx
const ZoomTransition: React.FC<{
  type: 'in' | 'out';
  children: React.ReactNode;
}> = ({ type, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 100 },
  });

  const scale = type === 'in'
    ? interpolate(progress, [0, 1], [0.5, 1])
    : interpolate(progress, [0, 1], [1.5, 1]);

  const opacity = interpolate(progress, [0, 0.5, 1], [0, 0.8, 1]);

  return (
    <AbsoluteFill
      style={{
        transform: `scale(${scale})`,
        opacity,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
```

## CSS Filter Effects

### Blur Effect

```tsx
const BlurEffect: React.FC<{
  children: React.ReactNode;
  blurRadius: number;
  animated?: boolean;
}> = ({ children, blurRadius, animated }) => {
  const frame = useCurrentFrame();

  const blur = animated
    ? interpolate(frame, [0, 30], [blurRadius, 0], {
        extrapolateRight: 'clamp',
      })
    : blurRadius;

  return (
    <AbsoluteFill style={{ filter: `blur(${blur}px)` }}>
      {children}
    </AbsoluteFill>
  );
};
```

### Color Filters

```tsx
const ColorFilter: React.FC<{
  children: React.ReactNode;
  brightness?: number;   // 0-200, 100 is normal
  contrast?: number;     // 0-200, 100 is normal
  saturation?: number;   // 0-200, 100 is normal
  hueRotate?: number;    // 0-360 degrees
  grayscale?: number;    // 0-100
  sepia?: number;        // 0-100
  invert?: number;       // 0-100
}> = ({
  children,
  brightness = 100,
  contrast = 100,
  saturation = 100,
  hueRotate = 0,
  grayscale = 0,
  sepia = 0,
  invert = 0,
}) => {
  const filterString = [
    brightness !== 100 && `brightness(${brightness}%)`,
    contrast !== 100 && `contrast(${contrast}%)`,
    saturation !== 100 && `saturate(${saturation}%)`,
    hueRotate !== 0 && `hue-rotate(${hueRotate}deg)`,
    grayscale !== 0 && `grayscale(${grayscale}%)`,
    sepia !== 0 && `sepia(${sepia}%)`,
    invert !== 0 && `invert(${invert}%)`,
  ].filter(Boolean).join(' ');

  return (
    <AbsoluteFill style={{ filter: filterString }}>
      {children}
    </AbsoluteFill>
  );
};
```

### Animated Filter Transitions

```tsx
const AnimatedColorGrade: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const frame = useCurrentFrame();

  // Cinematic color grade animation
  const contrast = interpolate(frame, [0, 60], [100, 120], {
    extrapolateRight: 'clamp',
  });

  const saturation = interpolate(frame, [0, 60], [100, 85], {
    extrapolateRight: 'clamp',
  });

  const brightness = interpolate(frame, [0, 60], [100, 95], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        filter: `
          contrast(${contrast}%)
          saturate(${saturation}%)
          brightness(${brightness}%)
        `,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
```

## Text Effects

### Typewriter Effect

```tsx
const TypewriterText: React.FC<{
  text: string;
  framesPerCharacter: number;
}> = ({ text, framesPerCharacter }) => {
  const frame = useCurrentFrame();

  const charactersToShow = Math.floor(frame / framesPerCharacter);
  const displayText = text.slice(0, charactersToShow);

  // Blinking cursor
  const showCursor = Math.floor(frame / 15) % 2 === 0;

  return (
    <span style={{ fontFamily: 'monospace', fontSize: 48 }}>
      {displayText}
      {showCursor && charactersToShow < text.length && '|'}
    </span>
  );
};
```

### Word-by-Word Reveal

```tsx
const WordReveal: React.FC<{
  text: string;
  framesPerWord: number;
}> = ({ text, framesPerWord }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const words = text.split(' ');

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
      {words.map((word, index) => {
        const delay = index * framesPerWord;
        const wordProgress = spring({
          frame: frame - delay,
          fps,
          config: { damping: 12, stiffness: 200 },
        });

        const opacity = interpolate(wordProgress, [0, 1], [0, 1]);
        const translateY = interpolate(wordProgress, [0, 1], [20, 0]);

        return (
          <span
            key={index}
            style={{
              opacity,
              transform: `translateY(${translateY}px)`,
              fontSize: 48,
            }}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
};
```

### Character Animation

```tsx
const AnimatedCharacters: React.FC<{
  text: string;
  staggerFrames: number;
}> = ({ text, staggerFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div style={{ display: 'flex' }}>
      {text.split('').map((char, index) => {
        const delay = index * staggerFrames;
        const progress = spring({
          frame: frame - delay,
          fps,
          config: { damping: 8, stiffness: 200 },
        });

        const translateY = interpolate(progress, [0, 1], [-50, 0]);
        const opacity = interpolate(progress, [0, 0.5, 1], [0, 0.5, 1]);
        const scale = interpolate(progress, [0, 1], [0.5, 1]);
        const rotation = interpolate(progress, [0, 1], [-15, 0]);

        return (
          <span
            key={index}
            style={{
              display: 'inline-block',
              transform: `
                translateY(${translateY}px)
                scale(${scale})
                rotate(${rotation}deg)
              `,
              opacity,
              fontSize: 72,
              fontWeight: 'bold',
            }}
          >
            {char === ' ' ? '\u00A0' : char}
          </span>
        );
      })}
    </div>
  );
};
```

### Glitch Text Effect

```tsx
const GlitchText: React.FC<{
  text: string;
  intensity: number;
}> = ({ text, intensity }) => {
  const frame = useCurrentFrame();

  // Pseudo-random based on frame
  const glitchOffset = Math.sin(frame * 0.5) * intensity;
  const shouldGlitch = Math.sin(frame * 0.3) > 0.7;

  const glitchStyle = shouldGlitch ? {
    textShadow: `
      ${glitchOffset}px 0 #ff0000,
      ${-glitchOffset}px 0 #00ffff
    `,
    transform: `translateX(${Math.sin(frame) * 2}px)`,
  } : {};

  return (
    <div
      style={{
        fontSize: 72,
        fontWeight: 'bold',
        color: 'white',
        ...glitchStyle,
      }}
    >
      {text}
    </div>
  );
};
```

### 3D Text Rotation

```tsx
const Rotating3DText: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();

  const rotateY = interpolate(frame, [0, 90], [0, 360]);

  return (
    <div
      style={{
        perspective: 1000,
        perspectiveOrigin: 'center center',
      }}
    >
      <div
        style={{
          fontSize: 80,
          fontWeight: 'bold',
          transform: `rotateY(${rotateY}deg)`,
          transformStyle: 'preserve-3d',
          backfaceVisibility: 'visible',
        }}
      >
        {text}
      </div>
    </div>
  );
};
```

## Particle Effects

### Basic Particle System

```tsx
interface Particle {
  id: number;
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  color: string;
  lifetime: number;
}

const ParticleSystem: React.FC<{
  particleCount: number;
  emitterX: number;
  emitterY: number;
}> = ({ particleCount, emitterX, emitterY }) => {
  const frame = useCurrentFrame();

  // Generate particles deterministically
  const particles: Particle[] = useMemo(() => {
    return Array.from({ length: particleCount }, (_, i) => {
      // Seed random with particle index
      const seed = i * 12345;
      const random = (offset: number) =>
        Math.abs(Math.sin(seed + offset)) % 1;

      return {
        id: i,
        x: emitterX,
        y: emitterY,
        vx: (random(1) - 0.5) * 10,
        vy: (random(2) - 0.5) * 10 - 5, // Bias upward
        size: random(3) * 10 + 5,
        color: `hsl(${random(4) * 60 + 10}, 80%, 60%)`,
        lifetime: random(5) * 60 + 30,
      };
    });
  }, [particleCount, emitterX, emitterY]);

  return (
    <AbsoluteFill>
      {particles.map((particle) => {
        const age = frame - particle.id * 2; // Stagger birth
        if (age < 0 || age > particle.lifetime) return null;

        const progress = age / particle.lifetime;

        const x = particle.x + particle.vx * age;
        const y = particle.y + particle.vy * age + 0.5 * 0.3 * age * age; // Gravity

        const opacity = interpolate(progress, [0, 0.2, 0.8, 1], [0, 1, 1, 0]);
        const scale = interpolate(progress, [0, 0.5, 1], [0.5, 1, 0.3]);

        return (
          <div
            key={particle.id}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              width: particle.size,
              height: particle.size,
              borderRadius: '50%',
              backgroundColor: particle.color,
              transform: `scale(${scale})`,
              opacity,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};
```

### Confetti Effect

```tsx
const Confetti: React.FC<{ count: number }> = ({ count }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const confettiPieces = useMemo(() => {
    return Array.from({ length: count }, (_, i) => {
      const random = (offset: number) =>
        Math.abs(Math.sin(i * 9999 + offset)) % 1;

      return {
        id: i,
        x: random(1) * width,
        delay: random(2) * 30,
        speed: random(3) * 3 + 2,
        wobbleSpeed: random(4) * 0.5 + 0.3,
        wobbleAmount: random(5) * 50 + 20,
        rotation: random(6) * 360,
        rotationSpeed: (random(7) - 0.5) * 10,
        color: `hsl(${random(8) * 360}, 80%, 60%)`,
        size: random(9) * 15 + 10,
      };
    });
  }, [count, width]);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      {confettiPieces.map((piece) => {
        const age = Math.max(0, frame - piece.delay);
        const y = age * piece.speed;
        const x = piece.x + Math.sin(age * piece.wobbleSpeed) * piece.wobbleAmount;
        const rotation = piece.rotation + age * piece.rotationSpeed;

        if (y > height + 50) return null;

        return (
          <div
            key={piece.id}
            style={{
              position: 'absolute',
              left: x,
              top: y - 50,
              width: piece.size,
              height: piece.size * 0.6,
              backgroundColor: piece.color,
              transform: `rotate(${rotation}deg)`,
              borderRadius: 2,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};
```

## Shape Effects

### Animated Background Shapes

```tsx
const FloatingShapes: React.FC<{ count: number }> = ({ count }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const shapes = useMemo(() => {
    return Array.from({ length: count }, (_, i) => {
      const random = (offset: number) =>
        Math.abs(Math.sin(i * 7777 + offset)) % 1;

      return {
        id: i,
        x: random(1) * width,
        y: random(2) * height,
        size: random(3) * 100 + 50,
        color: `hsla(${random(4) * 60 + 200}, 70%, 60%, 0.3)`,
        speed: random(5) * 0.02 + 0.01,
        phase: random(6) * Math.PI * 2,
        type: random(7) > 0.5 ? 'circle' : 'square',
      };
    });
  }, [count, width, height]);

  return (
    <AbsoluteFill>
      {shapes.map((shape) => {
        const yOffset = Math.sin(frame * shape.speed + shape.phase) * 30;
        const xOffset = Math.cos(frame * shape.speed * 0.7 + shape.phase) * 20;
        const scale = 1 + Math.sin(frame * shape.speed * 2) * 0.1;

        return (
          <div
            key={shape.id}
            style={{
              position: 'absolute',
              left: shape.x + xOffset,
              top: shape.y + yOffset,
              width: shape.size,
              height: shape.size,
              backgroundColor: shape.color,
              borderRadius: shape.type === 'circle' ? '50%' : '10%',
              transform: `scale(${scale})`,
              filter: 'blur(2px)',
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};
```

### Morphing Blob

```tsx
const MorphingBlob: React.FC<{
  color: string;
  size: number;
}> = ({ color, size }) => {
  const frame = useCurrentFrame();

  // Generate blob shape using multiple sine waves
  const points = 8;
  const pathData = useMemo(() => {
    const angleStep = (Math.PI * 2) / points;
    const coords: string[] = [];

    for (let i = 0; i <= points; i++) {
      const angle = i * angleStep;
      const wobble1 = Math.sin(angle * 2 + frame * 0.05) * 20;
      const wobble2 = Math.cos(angle * 3 + frame * 0.03) * 15;
      const radius = size / 2 + wobble1 + wobble2;

      const x = Math.cos(angle) * radius + size / 2 + 50;
      const y = Math.sin(angle) * radius + size / 2 + 50;

      if (i === 0) {
        coords.push(`M ${x} ${y}`);
      } else {
        // Smooth curve
        const prevAngle = (i - 1) * angleStep;
        const prevWobble1 = Math.sin(prevAngle * 2 + frame * 0.05) * 20;
        const prevWobble2 = Math.cos(prevAngle * 3 + frame * 0.03) * 15;
        const prevRadius = size / 2 + prevWobble1 + prevWobble2;

        const cx1 = Math.cos(prevAngle + angleStep * 0.5) * (prevRadius + radius) / 2 + size / 2 + 50;
        const cy1 = Math.sin(prevAngle + angleStep * 0.5) * (prevRadius + radius) / 2 + size / 2 + 50;

        coords.push(`Q ${cx1} ${cy1} ${x} ${y}`);
      }
    }

    return coords.join(' ') + ' Z';
  }, [frame, points, size]);

  return (
    <svg width={size + 100} height={size + 100}>
      <path d={pathData} fill={color} />
    </svg>
  );
};
```

## Glow and Shadow Effects

### Neon Glow

```tsx
const NeonGlow: React.FC<{
  children: React.ReactNode;
  color: string;
  intensity: number;
}> = ({ children, color, intensity }) => {
  const frame = useCurrentFrame();

  // Pulsing glow
  const pulse = 1 + Math.sin(frame * 0.1) * 0.2;
  const glowSize = intensity * pulse;

  return (
    <div
      style={{
        filter: `
          drop-shadow(0 0 ${glowSize * 0.5}px ${color})
          drop-shadow(0 0 ${glowSize}px ${color})
          drop-shadow(0 0 ${glowSize * 2}px ${color})
        `,
      }}
    >
      {children}
    </div>
  );
};
```

### Long Shadow

```tsx
const LongShadow: React.FC<{
  children: React.ReactNode;
  color: string;
  length: number;
  angle: number;
}> = ({ children, color, length, angle }) => {
  const shadows = Array.from({ length }, (_, i) => {
    const x = Math.cos((angle * Math.PI) / 180) * (i + 1);
    const y = Math.sin((angle * Math.PI) / 180) * (i + 1);
    const opacity = 1 - i / length;

    return `${x}px ${y}px 0 rgba(${color}, ${opacity * 0.3})`;
  });

  return (
    <div style={{ textShadow: shadows.join(', ') }}>
      {children}
    </div>
  );
};
```

## Masking and Clipping

### Image Reveal with Mask

```tsx
const MaskedReveal: React.FC<{
  children: React.ReactNode;
  revealProgress: number;
}> = ({ children, revealProgress }) => {
  // Circular reveal from center
  const maskSize = revealProgress * 150; // 0% to 150%

  return (
    <div
      style={{
        maskImage: `radial-gradient(circle, black ${maskSize}%, transparent ${maskSize}%)`,
        WebkitMaskImage: `radial-gradient(circle, black ${maskSize}%, transparent ${maskSize}%)`,
      }}
    >
      {children}
    </div>
  );
};
```

### Text as Mask

```tsx
const TextMask: React.FC<{
  text: string;
  backgroundImage: string;
}> = ({ text, backgroundImage }) => {
  return (
    <div
      style={{
        backgroundImage: `url(${backgroundImage})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        WebkitBackgroundClip: 'text',
        backgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
        fontSize: 150,
        fontWeight: 'bold',
      }}
    >
      {text}
    </div>
  );
};
```

## Compositing Effects

### Blend Modes

```tsx
const BlendModeLayer: React.FC<{
  children: React.ReactNode;
  blendMode: 'multiply' | 'screen' | 'overlay' | 'color-dodge' | 'difference';
}> = ({ children, blendMode }) => {
  return (
    <AbsoluteFill style={{ mixBlendMode: blendMode }}>
      {children}
    </AbsoluteFill>
  );
};

// Usage: Cinematic color overlay
const CinematicOverlay: React.FC = () => {
  return (
    <AbsoluteFill>
      {/* Base video/image */}
      <Img src={staticFile('footage.jpg')} />

      {/* Color grade overlay */}
      <BlendModeLayer blendMode="multiply">
        <AbsoluteFill
          style={{
            background: 'linear-gradient(to bottom, #1a1a2e, #16213e)',
          }}
        />
      </BlendModeLayer>

      {/* Light leak effect */}
      <BlendModeLayer blendMode="screen">
        <AbsoluteFill
          style={{
            background: 'radial-gradient(circle at 20% 30%, rgba(255,200,100,0.3), transparent 50%)',
          }}
        />
      </BlendModeLayer>
    </AbsoluteFill>
  );
};
```

### Vignette Effect

```tsx
const Vignette: React.FC<{
  children: React.ReactNode;
  intensity: number;
}> = ({ children, intensity }) => {
  return (
    <AbsoluteFill>
      {children}

      {/* Vignette overlay */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at center, transparent 40%, rgba(0,0,0,${intensity}) 100%)`,
          pointerEvents: 'none',
        }}
      />
    </AbsoluteFill>
  );
};
```

## Best Practices

### Performance Optimization

```tsx
// Good: Memoize expensive calculations
const expensiveEffect = useMemo(() => {
  return calculateComplexEffect(frame);
}, [frame]);

// Good: Use CSS transforms for animations
<div style={{ transform: `translateX(${x}px)` }} />

// Bad: Use layout properties
<div style={{ left: `${x}px`, position: 'absolute' }} />

// Good: Limit particle count
const MAX_PARTICLES = 100;

// Bad: Unlimited particles
const particles = generateInfiniteParticles();
```

### Effect Organization

```tsx
// Create reusable effect components
// effects/index.ts
export { FadeTransition } from './FadeTransition';
export { SlideTransition } from './SlideTransition';
export { ParticleSystem } from './ParticleSystem';
export { GlitchText } from './GlitchText';
export { NeonGlow } from './NeonGlow';

// Usage in composition
import { FadeTransition, NeonGlow } from './effects';

const MyComposition: React.FC = () => (
  <FadeTransition durationFrames={300} type="inOut">
    <NeonGlow color="#00ff00" intensity={20}>
      <h1>Glowing Title</h1>
    </NeonGlow>
  </FadeTransition>
);
```

## Summary

Key visual effects in Remotion:
1. Use CSS transforms and opacity for performant animations
2. Implement transitions with interpolate() and clip-path
3. Create particle systems with deterministic random functions
4. Apply filters for color grading and visual effects
5. Use mix-blend-mode for compositing layers
6. Animate text character-by-character for dynamic reveals
7. Memoize expensive calculations to prevent re-computation
8. Organize effects as reusable components
