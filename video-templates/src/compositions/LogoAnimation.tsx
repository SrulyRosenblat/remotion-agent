/**
 * Logo Animation Composition
 *
 * Animated logo reveal with multiple animation styles.
 * Perfect for brand intros, outros, and watermarks.
 */

import React from 'react';
import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
  Sequence,
} from 'remotion';
import { z } from 'zod';
import { zColor } from '@remotion/zod-types';

// Props schema
export const logoAnimationSchema = z.object({
  logoText: z.string().min(1).max(20),
  tagline: z.string().max(50).optional(),
  backgroundColor: zColor(),
  logoColor: zColor(),
  accentColor: zColor(),
  animationStyle: z.enum(['scale', 'slide', 'rotate', 'glitch', 'particles']).default('scale'),
});

export type LogoAnimationProps = z.infer<typeof logoAnimationSchema>;

// Scale animation
const ScaleAnimation: React.FC<{
  logoText: string;
  logoColor: string;
  accentColor: string;
}> = ({ logoText, logoColor, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const scale = spring({
    frame,
    fps,
    config: { damping: 8, stiffness: 100 },
  });

  const opacity = interpolate(scale, [0, 1], [0, 1]);

  return (
    <div
      style={{
        transform: `scale(${scale})`,
        opacity,
      }}
    >
      <h1
        style={{
          fontSize: 120,
          fontWeight: 900,
          fontFamily: 'Arial Black, Arial, sans-serif',
          color: logoColor,
          margin: 0,
          letterSpacing: 10,
          textShadow: `0 0 60px ${accentColor}`,
        }}
      >
        {logoText}
      </h1>
    </div>
  );
};

// Slide animation
const SlideAnimation: React.FC<{
  logoText: string;
  logoColor: string;
  accentColor: string;
}> = ({ logoText, logoColor, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();

  const progress = spring({
    frame,
    fps,
    config: { damping: 15, stiffness: 100 },
  });

  const translateX = interpolate(progress, [0, 1], [-width / 2, 0]);
  const opacity = interpolate(progress, [0, 0.5, 1], [0, 0.5, 1]);

  return (
    <div
      style={{
        transform: `translateX(${translateX}px)`,
        opacity,
      }}
    >
      <h1
        style={{
          fontSize: 120,
          fontWeight: 900,
          fontFamily: 'Arial Black, Arial, sans-serif',
          color: logoColor,
          margin: 0,
          letterSpacing: 10,
        }}
      >
        {logoText}
      </h1>
    </div>
  );
};

// Rotate animation
const RotateAnimation: React.FC<{
  logoText: string;
  logoColor: string;
  accentColor: string;
}> = ({ logoText, logoColor, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame,
    fps,
    config: { damping: 10, stiffness: 80 },
  });

  const rotation = interpolate(progress, [0, 1], [-180, 0]);
  const scale = interpolate(progress, [0, 1], [0.3, 1]);
  const opacity = interpolate(progress, [0, 0.3, 1], [0, 0.5, 1]);

  return (
    <div
      style={{
        transform: `rotate(${rotation}deg) scale(${scale})`,
        opacity,
        perspective: 1000,
      }}
    >
      <h1
        style={{
          fontSize: 120,
          fontWeight: 900,
          fontFamily: 'Arial Black, Arial, sans-serif',
          color: logoColor,
          margin: 0,
          letterSpacing: 10,
          textShadow: `0 0 40px ${accentColor}`,
        }}
      >
        {logoText}
      </h1>
    </div>
  );
};

// Glitch animation
const GlitchAnimation: React.FC<{
  logoText: string;
  logoColor: string;
  accentColor: string;
}> = ({ logoText, logoColor, accentColor }) => {
  const frame = useCurrentFrame();

  // Glitch timing
  const glitchPhases = [15, 25, 35, 50, 65];
  const isGlitching = glitchPhases.some(
    (phase) => Math.abs(frame - phase) < 3
  );

  const glitchOffset = isGlitching ? (Math.random() - 0.5) * 20 : 0;
  const colorSplit = isGlitching ? 3 : 0;

  const opacity = interpolate(frame, [0, 20], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return (
    <div style={{ position: 'relative', opacity }}>
      {/* Red channel */}
      <h1
        style={{
          fontSize: 120,
          fontWeight: 900,
          fontFamily: 'Arial Black, Arial, sans-serif',
          color: 'rgba(255,0,0,0.5)',
          margin: 0,
          letterSpacing: 10,
          position: 'absolute',
          transform: `translate(${-colorSplit}px, 0)`,
          mixBlendMode: 'screen',
        }}
      >
        {logoText}
      </h1>

      {/* Cyan channel */}
      <h1
        style={{
          fontSize: 120,
          fontWeight: 900,
          fontFamily: 'Arial Black, Arial, sans-serif',
          color: 'rgba(0,255,255,0.5)',
          margin: 0,
          letterSpacing: 10,
          position: 'absolute',
          transform: `translate(${colorSplit}px, 0)`,
          mixBlendMode: 'screen',
        }}
      >
        {logoText}
      </h1>

      {/* Main text */}
      <h1
        style={{
          fontSize: 120,
          fontWeight: 900,
          fontFamily: 'Arial Black, Arial, sans-serif',
          color: logoColor,
          margin: 0,
          letterSpacing: 10,
          transform: `translate(${glitchOffset}px, 0)`,
        }}
      >
        {logoText}
      </h1>
    </div>
  );
};

// Particles animation
const ParticlesAnimation: React.FC<{
  logoText: string;
  logoColor: string;
  accentColor: string;
}> = ({ logoText, logoColor, accentColor }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 80 },
  });

  // Generate particles
  const particles = Array.from({ length: 20 }, (_, i) => {
    const angle = (i / 20) * Math.PI * 2;
    const distance = 200 * (1 - progress);
    const x = Math.cos(angle) * distance;
    const y = Math.sin(angle) * distance;
    const size = 4 + Math.random() * 6;

    return { x, y, size, angle };
  });

  return (
    <div style={{ position: 'relative' }}>
      {/* Particles */}
      {particles.map((particle, i) => (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: '50%',
            top: '50%',
            width: particle.size,
            height: particle.size,
            borderRadius: '50%',
            backgroundColor: accentColor,
            transform: `translate(${particle.x}px, ${particle.y}px)`,
            opacity: 1 - progress,
          }}
        />
      ))}

      {/* Logo */}
      <h1
        style={{
          fontSize: 120,
          fontWeight: 900,
          fontFamily: 'Arial Black, Arial, sans-serif',
          color: logoColor,
          margin: 0,
          letterSpacing: 10,
          opacity: progress,
          transform: `scale(${progress})`,
        }}
      >
        {logoText}
      </h1>
    </div>
  );
};

// Tagline component
const Tagline: React.FC<{ tagline: string; accentColor: string }> = ({
  tagline,
  accentColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame: frame - 30,
    fps,
    config: { damping: 15, stiffness: 100 },
  });

  const opacity = interpolate(progress, [0, 1], [0, 1]);
  const translateY = interpolate(progress, [0, 1], [20, 0]);

  return (
    <p
      style={{
        fontSize: 28,
        fontFamily: 'Arial, sans-serif',
        color: accentColor,
        margin: 0,
        marginTop: 20,
        letterSpacing: 4,
        textTransform: 'uppercase',
        opacity,
        transform: `translateY(${translateY}px)`,
      }}
    >
      {tagline}
    </p>
  );
};

// Main composition
export const LogoAnimation: React.FC<LogoAnimationProps> = ({
  logoText,
  tagline,
  backgroundColor,
  logoColor,
  accentColor,
  animationStyle,
}) => {
  const AnimationComponent = {
    scale: ScaleAnimation,
    slide: SlideAnimation,
    rotate: RotateAnimation,
    glitch: GlitchAnimation,
    particles: ParticlesAnimation,
  }[animationStyle];

  return (
    <AbsoluteFill
      style={{
        backgroundColor,
        justifyContent: 'center',
        alignItems: 'center',
      }}
    >
      <div style={{ textAlign: 'center' }}>
        <Sequence from={0}>
          <AnimationComponent
            logoText={logoText}
            logoColor={logoColor}
            accentColor={accentColor}
          />
        </Sequence>

        {tagline && (
          <Sequence from={30}>
            <Tagline tagline={tagline} accentColor={accentColor} />
          </Sequence>
        )}
      </div>
    </AbsoluteFill>
  );
};
